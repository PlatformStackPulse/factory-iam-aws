"""Run tfsec with the same account and YAML input that the factory would plan."""

import json
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from scripts.discover import ROOT, discover


def scan(entries, executable):
    if not entries:
        raise ValueError("The security scan requires at least one deployment target.")
    with TemporaryDirectory() as directory:
        var_file = Path(directory) / "target.tfvars"
        for entry in entries:
            instance = entry["instance"]
            variables = {
                "account_id": entry["account"],
                "environment": entry["environment"],
                "home_region": entry["region"],
                "instance": instance,
                "input_file": f"../inputs/{instance}.yml",
            }
            var_file.write_text(
                "".join(f"{key} = {json.dumps(value)}\n" for key, value in variables.items())
            )
            print(f"Scanning {entry['workspace']} / {instance}", flush=True)
            subprocess.run(
                [executable, "--minimum-severity", "HIGH", "--no-color", "--var-file", str(var_file), "."],
                cwd=ROOT / "terraform",
                check=True,
            )


if __name__ == "__main__":
    matrix = os.environ.get("SECURITY_MATRIX")
    try:
        entries = json.loads(matrix)["include"] if matrix else discover(ROOT)
        scan(entries, os.environ.get("TFSEC", "tfsec"))
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        raise SystemExit(str(error)) from error
