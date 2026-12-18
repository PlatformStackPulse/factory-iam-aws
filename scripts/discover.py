"""Validate the factory catalog and emit GitHub Actions matrix entries."""

import argparse
import json
from pathlib import Path

import yaml
from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1]


class CatalogLoader(yaml.SafeLoader):
    def construct_mapping(self, node, deep=False):
        mapping = super().construct_mapping(node, deep)
        if len(mapping) != len(node.value):
            raise ValueError(f"duplicate YAML key at line {node.start_mark.line + 1}")
        return mapping


def read_config(root, path, schema_name):
    data = yaml.load(path.read_text(), Loader=CatalogLoader)
    schema = json.loads((root / "schemas" / f"{schema_name}.json").read_text())
    for error in Draft202012Validator(schema).iter_errors(data):
        raise ValueError(f"{path} {error.json_path}: {error.message}")
    return data


def discover(root, environment="all", account_id="all", instance="all"):
    catalog = read_config(root, root / "accounts.yml", "accounts")
    intents = {
        p.stem: read_config(root, p, "intent")
        for p in sorted((root / "inputs").glob("*.yml"))
    }
    result = []
    accounts = set()
    used = set()
    for account in catalog["accounts"]:
        number = account["id"]
        if number in accounts:
            raise ValueError(f"duplicate global IAM target {number}")
        accounts.add(number)
        identities = {}
        linked_services = {}
        for name in account["inputs"]:
            if name not in intents:
                raise ValueError(f"{number} references missing inputs/{name}.yml")
            used.add(name)
            role_keys = set()
            for kind in ("service_roles", "federated_roles", "cross_account_roles", "service_linked_roles", "groups"):
                for key, config in intents[name].get(kind, {}).items():
                    if kind != "groups":
                        if key in role_keys:
                            raise ValueError(f"{name}: duplicate role key {key} across categories")
                        role_keys.add(key)
                    if kind == "service_linked_roles":
                        service = config["service_name"]
                        if service in linked_services:
                            raise ValueError(f"{number}: {service} already owned by {linked_services[service]}")
                        linked_services[service] = f"{name}/{key}"
                        continue
                    label = f"psp-{account['environment']}-{name}-{key}"
                    identity = ("group" if kind == "groups" else "role", label)
                    if identity in identities:
                        raise ValueError(f"{number}: {label} collides with input {identities[identity]}")
                    if kind != "groups" and len(label) > 64:
                        raise ValueError(f"{number}: role name {label} exceeds 64 characters")
                    identities[identity] = name
            if environment not in ("all", account["environment"]):
                continue
            if account_id not in ("all", number) or instance not in ("all", name):
                continue
            result.append({
                "account": number, "workspace": f"{number}-global", "instance": name,
                "environment": account["environment"], "region": account["home_region"],
                "bucket": catalog["state"]["bucket"], "state_region": catalog["state"]["region"],
                "state_group": catalog["state"]["group"],
            })
    if orphaned := intents.keys() - used:
        raise ValueError(f"inputs missing a target: {', '.join(sorted(orphaned))}")
    if not 1 <= len(result) <= 256:
        raise ValueError(f"selection has {len(result)} deployments; select 1–256")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for selector in ("environment", "account", "instance"):
        parser.add_argument(f"--{selector}", default="all")
    args = parser.parse_args()
    try:
        print(json.dumps({"include": discover(ROOT, args.environment, args.account, args.instance)}))
    except (ValueError, yaml.YAMLError, OSError) as exc:
        parser.exit(1, f"Catalog error: {exc}\n")
