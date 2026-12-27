"""Join receipts to the original matrix. Missing receipts represent failed plans."""

import json
import os
from pathlib import Path


def summarize(entries, directory):
    rows, changed = [], []
    failed = False
    for entry in entries:
        name = f"{entry['workspace']}-{entry['instance']}"
        path = directory / f"{name}.json"
        receipt = json.loads(path.read_text()) if path.exists() else {}
        status = receipt.get("status", "failed")
        review = ""
        if status == "changed":
            changed.append(dict(entry, prefix=receipt["prefix"], sha256=receipt["sha256"]))
            review = (f"`{receipt['prefix']}/review.txt`<br>Text: `{receipt['review_sha256']}`"
                      f"<br>Plan: `{receipt['sha256']}`")
        elif status != "unchanged":
            failed = True
        rows.append(f"| {entry['workspace']} | {entry['instance']} | {status} | {review} |")
    return rows, changed, failed


if __name__ == "__main__":
    entries = json.loads(os.environ["PLANNED_MATRIX"])["include"]
    rows, changed, failed = summarize(entries, Path("receipts"))
    with open(os.environ["GITHUB_STEP_SUMMARY"], "a") as summary:
        print("| Target | Input | Plan | Private review and SHA-256 checksums |", file=summary)
        print("|---|---|---|---|", *rows, sep="\n", file=summary)
    with open(os.environ["GITHUB_OUTPUT"], "a") as output:
        print(f"changed={json.dumps({'include': changed})}", file=output)
        print(f"count={len(changed)}", file=output)
    if failed:
        raise SystemExit("At least one target failed to produce a plan receipt.")
