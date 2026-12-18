# Contributing to factory-iam-aws

## Change an IAM input

1. Choose a sample with the trust relationship you need. Give the input a lowercase, hyphenated name such as `inputs/federated-github.yml`. Set its `owner` and use a unique key for each role in the file. [Input examples](README.md#choose-an-input) · [Input schema](schemas/intent.json)
2. Add the filename stem to each intended account in `accounts.yml`. Account IDs are quoted 12-digit strings. Check the selected accounts and workspaces with `python3 scripts/discover.py --instance federated-github`. [Inventory schema](schemas/accounts.json)
3. Review trust, allowed actions and resource scope together. Explain any removal, rename or change to group membership in the pull request. The input stem identifies a state key. [State ownership](docs/deployment.md#rename-or-retire-an-input)

## Local checks

Use the Python environment from the README, GNU Make and the Terraform version in `.terraform-version`. CI uses terraform-docs 0.24.0 and tfsec 1.28.14. The cell tests use a mocked AWS provider. A fresh checkout needs Git access to the pinned modules and access to the locked provider package. [Python setup](README.md#try-the-sample-locally) · [Module prerequisites](docs/deployment.md#make-module-sources-available)

| Command | When to use it |
| --- | --- |
| `make discover` | Validate the inventory and inputs, then print the target matrix as JSON. |
| `make fmt` / `make fmt-check` | Format Terraform or show formatting differences. |
| `make docs` / `make docs-check` | Regenerate the Terraform reference or check whether it matches the cell. |
| `make test-python` | Run catalog, security scan and plan-receipt unit tests. |
| `make validate` / `make test-terraform` | Initialize with the backend disabled, then validate the cell or run its mock plans. |
| `make security` | Initialize and validate the cell, then run tfsec with each selected account's YAML input. High and critical findings fail the check. |
| `make check` | Run discovery, formatting, documentation checks, security scanning and both test suites. |

Optional pre-commit hooks check the catalog, Python tests, formatting and generated reference. With `pre-commit` installed, run `pre-commit run --all-files` once or `pre-commit install` to enable them for this checkout.

## Submit a change

Use a short imperative commit subject such as `feat: add a delegated audit input` or `chore: refresh a molecule pin`. Describe the affected targets, expected IAM changes and checks run. Link the issue when one exists. Use sanitized examples in public discussions and keep saved plans and state in their private storage. [Pull request template](.github/pull_request_template.md) · [Security reporting](SECURITY.md)
