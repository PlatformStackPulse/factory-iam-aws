# Repository Guidelines

## Project structure

Treat this repository as a deployable IAM cell. Consumer requests live in `inputs/*.yml` and account assignments live in `accounts.yml`. The JSON schemas in `schemas/` define both contracts. Use `examples/all-role-types.yml` to exercise the four role types together. The C4 diagrams show how the factory reaches the underlying atoms. [Architecture](docs/architecture.md)

## Terraform and YAML changes

Keep `terraform/main.tf` focused on composing independently versioned molecules. Put shared context and feature selection in `terraform/locals.tf`. Implement resource behavior in the molecule or atom that owns it, then update the factory's molecule release tag (`?ref=vX.Y.Z`). Use a full commit hash only when the module has no release tag. Preserve the instance keys used by `for_each` when editing existing inputs. Every role key must be unique across the four role sections of an input.

Use two spaces for HCL and YAML, four for Python, and tabs for Make recipes. Keep input filenames lowercase and hyphenated. Match a schema change with an example and a test for the affected behavior.

## Validation and review

Run `make check` from the repository root. Catalog and pipeline tests use Python `unittest` in `tests/test_*.py`. Terraform plan tests live in `terraform/tests/*.tftest.hcl` and use the mocked AWS provider. Use `make test-python` while editing discovery or receipt handling. Use `make test-terraform` when changing composition or feature flags. Run `make docs` after changing a module pin, variable or output.

Follow the existing imperative commit style, for example `feat: add a service role input`. Identify the affected accounts, IAM trust or grants, and state impact in the pull request. [Contributor workflow](CONTRIBUTING.md)
