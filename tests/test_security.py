import json
from pathlib import Path
import shutil
import tempfile
import unittest

import yaml

from scripts.discover import ROOT, discover
from scripts.summarize import summarize


class InventoryTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        shutil.copytree(ROOT / "schemas", self.root / "schemas")
        (self.root / "inputs").mkdir()
        (self.root / "inputs/telemetry.yml").write_text("owner: demo\n")
        self.accounts = self.root / "accounts.yml"
        self.accounts.write_text(
            "state: {bucket: sample-state, region: eu-west-1, group: platform}\n"
            "accounts:\n"
            "  - {id: '111111111111', environment: dev, home_region: eu-west-1, inputs: [telemetry]}\n"
            "  - {id: '222222222222', environment: staging, home_region: us-east-1, inputs: [telemetry]}\n"
        )

    def test_target_and_instance_state_boundaries(self):
        # A second consumer in the same account gets its own state key.
        shutil.copy(self.root / "inputs/telemetry.yml", self.root / "inputs/demo.yml")
        self.accounts.write_text(self.accounts.read_text().replace("[telemetry]", "[telemetry, demo]", 1))
        entries = discover(self.root)
        self.assertEqual(len({(e["workspace"], e["instance"]) for e in entries}), 3)
        selected = discover(self.root, "dev", "111111111111", "demo")
        self.assertEqual([e["workspace"] for e in selected], ["111111111111-global"])

    def test_unknown_input_field_is_rejected(self):
        (self.root / "inputs/telemetry.yml").write_text("owner: demo\nservice_role: {}\n")
        with self.assertRaisesRegex(ValueError, "service_role"):
            discover(self.root)

    def test_duplicate_and_missing_targets_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "selection has 0"):
            discover(self.root, account_id="999999999999")
        self.accounts.write_text(self.accounts.read_text().replace("222222222222", "111111111111"))
        with self.assertRaisesRegex(ValueError, "duplicate global IAM target"):
            discover(self.root)

    def test_duplicate_yaml_keys_are_rejected(self):
        (self.root / "inputs/telemetry.yml").write_text("owner: telemetry\nowner: billing\n")
        with self.assertRaisesRegex(ValueError, "duplicate YAML key"):
            discover(self.root)

    def test_all_role_types_fan_out_with_one_input(self):
        shutil.copy(ROOT / "examples/all-role-types.yml", self.root / "inputs/telemetry.yml")
        self.assertEqual(len(discover(self.root)), 2)

    def test_service_linked_role_has_one_owner_in_each_account(self):
        sample = ROOT / "examples/all-role-types.yml"
        for name in ("telemetry", "another"):
            shutil.copy(sample, self.root / f"inputs/{name}.yml")
        self.accounts.write_text(self.accounts.read_text().replace("[telemetry]", "[telemetry, another]", 1))
        with self.assertRaisesRegex(ValueError, "autoscaling.amazonaws.com already owned"):
            discover(self.root)

    def test_roles_cannot_share_a_key_across_categories(self):
        sample = yaml.safe_load((ROOT / "examples/all-role-types.yml").read_text())
        sample["cross_account_roles"]["collector"] = sample["cross_account_roles"].pop("audit-reader")
        (self.root / "inputs/telemetry.yml").write_text(yaml.safe_dump(sample))
        with self.assertRaisesRegex(ValueError, "duplicate role key"):
            discover(self.root)

    def test_invalid_trust_inputs_fail_before_plan(self):
        for field, value in [
            ("service_linked_roles", {"scaling": {"service_name": "autoscaling.amazonaws.com", "grants": []}}),
            ("cross_account_roles", {"audit": {"principals": ["*"], "grants": [{"actions": ["s3:GetObject"], "resources": ["*"]}]}}),
            ("federated_roles", {"login": {
                "saml": {"provider": "Corp", "audience": "https://signin.aws.amazon.com/saml"},
                "oidc": {"issuer": "login.example.com", "subjects": ["alice"], "audience": "sts.amazonaws.com"},
                "grants": [{"actions": ["s3:GetObject"], "resources": ["*"]}],
            }}),
        ]:
            with self.subTest(field=field):
                (self.root / "inputs/telemetry.yml").write_text(yaml.safe_dump({"owner": "demo", field: value}))
                with self.assertRaisesRegex(ValueError, field):
                    discover(self.root)

    def test_review_requires_a_receipt_for_every_target(self):
        first, second = discover(self.root)
        receipt = self.root / f"{first['workspace']}-{first['instance']}.json"
        receipt.write_text(json.dumps(dict(status="changed", prefix="s3://example/plan", sha256="digest", review_sha256="review")))
        rows, changed, failed = summarize([first, second], self.root)
        self.assertTrue(failed)
        self.assertIn("failed", rows[1])
        self.assertEqual([entry["workspace"] for entry in changed], [first["workspace"]])
        receipt.write_text('{"status":"unchanged"}')
        _, changed, failed = summarize([first], self.root)
        self.assertFalse(failed)
        self.assertEqual(changed, [])
