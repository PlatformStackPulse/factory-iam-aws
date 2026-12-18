# factory-iam-aws

This factory provisions AWS IAM roles and groups from YAML. A team declares the access it needs in `inputs/` and assigns that input to accounts in `accounts.yml`. GitHub Actions runs the same Terraform cell once per account and input, each with its own state. IAM is account-wide, so each account appears once in the inventory.

[C4 architecture diagrams](docs/architecture.md) · [Deployment guide](docs/deployment.md) · [Contributing](CONTRIBUTING.md)

## Try the sample locally

From the repository root, use Python 3.10+ to see which accounts receive the sample Lambda metrics-reader role. Discovery reads local files and needs no AWS credentials.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r scripts/requirements.txt
python scripts/discover.py --instance telemetry
```

The result contains two entries, `111111111111-global` and `222222222222-global`, both for `telemetry`. Run `make discover` to see all ten account/input pairs in the sample inventory. [Telemetry input](inputs/telemetry.yml) · [Account assignments](accounts.yml)

Run `make check` with GNU Make, Terraform 1.11.3, terraform-docs and tfsec to check the catalog, formatting, generated reference, security and mock plans. First-time initialization needs read access to the pinned modules and the AWS provider package. [Local development commands](CONTRIBUTING.md#local-checks) · [Terraform cell reference](terraform/README.md)

## Choose an input

| YAML section | What it provisions | Sample inputs |
| --- | --- | --- |
| `service_roles` | A role for Lambda, EC2 or ECS tasks, a managed policy and its attachment. EC2 also gets an instance profile. | [EC2 config reader](inputs/service-ec2-config.yml) · [ECS report writer](inputs/service-ecs-reports.yml) |
| `service_linked_roles` | The named AWS service's default role. AWS defines its name, trust and permissions. | [ECS](inputs/linked-ecs.yml) · [Elastic Load Balancing](inputs/linked-elb.yml) |
| `federated_roles` | A role and permissions policy for an existing OIDC or SAML provider in the target account. | [GitHub OIDC](inputs/federated-github.yml) · [Workforce SAML](inputs/federated-workforce.yml) |
| `cross_account_roles` | A role with assume-role trust for explicit AWS accounts, IAM roles or users, plus its workload permissions. | [Audit role with external ID](inputs/delegated-audit.yml) · [Support user](inputs/delegated-support.yml) |
| `groups` | An IAM group with authoritative membership for existing users and attachments to existing managed policies. | [Optional group in telemetry](inputs/telemetry.yml) |

Start with a sample, save it as `inputs/<instance>.yml`, set its owner and add the filename stem to each intended account. Omitted sections create zero instances. Each entry defaults to enabled. Setting `enabled: false` on a previously applied entry plans its removal. Outputs expose `role_arns` and `group_arns` by entry key. [Combined example](examples/all-role-types.yml) · [Input schema](schemas/intent.json) · [Outputs](terraform/outputs.tf)

## How the cell runs

The cell decodes one input and calls three pinned molecules. Service, federated and cross-account roles share the service-role molecule. Service-linked roles and group membership each have their own molecule. The molecules call the atoms that own individual AWS resources. [Cell entry point](terraform/main.tf) · [Cell context and feature selection](terraform/locals.tf)

Pull requests validate the catalog and test the cell. A manual run from the default branch plans the selected targets in parallel. If apply was requested, the account's apply environment gates each changed target using its configured reviewer rules. The job then applies the saved plan. [Workflow](.github/workflows/factory-iam-aws.yml) · [Deployment guide](docs/deployment.md) · [Security reporting](SECURITY.md)
