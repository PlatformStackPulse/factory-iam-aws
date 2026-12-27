from pathlib import Path
import subprocess
import unittest
from unittest.mock import patch

from scripts.discover import ROOT, discover
from scripts.scan import scan


class SecurityScanTests(unittest.TestCase):
    def test_every_target_is_scanned_with_its_own_input(self):
        entries = discover(ROOT)
        seen = []

        def record(command, cwd, check):
            var_file = Path(command[command.index("--var-file") + 1])
            seen.append(var_file.read_text())
            self.assertEqual(command[0], "tfsec-under-test")
            self.assertEqual(cwd, ROOT / "terraform")
            self.assertTrue(check)

        with patch("scripts.scan.subprocess.run", side_effect=record):
            scan(entries, "tfsec-under-test")

        self.assertEqual(len(seen), len(entries))
        for entry, variables in zip(entries, seen):
            self.assertIn(f'account_id = "{entry["account"]}"', variables)
            self.assertIn(f'input_file = "../inputs/{entry["instance"]}.yml"', variables)

    def test_a_finding_stops_the_scan(self):
        failure = subprocess.CalledProcessError(1, "tfsec")
        with patch("scripts.scan.subprocess.run", side_effect=failure):
            with self.assertRaises(subprocess.CalledProcessError):
                scan(discover(ROOT), "tfsec")

    def test_an_empty_selection_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "at least one deployment target"):
            scan([], "tfsec")
