# Deploy the IAM factory

GitHub Actions runs one Terraform cell per selected account and input. Pull requests run discovery and mock plans. An operator starts an AWS plan or apply by dispatching the workflow from the default branch. [Workflow](../.github/workflows/factory-iam-aws.yml) · [C4 diagrams](architecture.md)

## Make module sources available

Publish this directory as the repository root so GitHub can find `.github/workflows/`. On a fresh runner, Terraform must be able to read all three molecule release tags pinned in the cell, the atom release tags those molecules select, and the shared `tf-label` tag `v1.0.0`. For a first publication, make the atoms available first, then the molecules, then the factory. This includes the service-linked role atom and the service-role molecule release that accepts YAML-derived role definitions. For private modules, the runner needs Git read access to those repositories. [Cell module sources](../terraform/main.tf)

The checked-in provider lock file includes the Linux AMD64 runner checksum. To add Apple Silicon, for example, run `terraform -chdir=terraform providers lock -platform=linux_amd64 -platform=darwin_arm64` from the repository root and review the lock-file change. [Provider requirements](../terraform/providers.tf) · [Provider lock file](../terraform/.terraform.lock.hcl)

## Bootstrap GitHub and AWS

1. Replace the sample account IDs, state bucket and ownership values. Bootstrap a private, versioned, encrypted S3 bucket. Grant the target roles cross-account bucket access if the bucket lives in a tooling account. Set a short lifecycle for `factory-plans/`, including noncurrent versions. Retain state separately. [Sample inventory](../accounts.yml)
2. For each account, create the GitHub environments `iam-plan-<account_id>` and `iam-apply-<account_id>`. Set the environment variable `IAM_ROLE_ARN` in each. Restrict both environments to the protected default branch. Configure required reviewers and prevent self-review on the apply environment. These settings enforce the approval gate.
3. Bootstrap separate AWS OIDC roles for plan and apply. Scope each trust policy to the repository's environment subject and the STS audience. Grant the plan role IAM read access and the apply role the IAM operations needed for managed resources. Keep the deployment roles and their policies outside the factory's modification permissions. [GitHub OIDC for AWS](https://docs.github.com/en/actions/how-tos/secure-your-work/security-harden-deployments/oidc-in-aws)
4. Scope S3 access to the corresponding state, locks and plan paths. Both roles need backend listing, state reads and lock-object operations. First-time workspace creation may write initial state. Pre-create workspaces if the plan role has read-only state access. Apply needs state writes. Plan writes review text and binary plans, reviewers read the review files, and apply reads the saved binaries. Include the corresponding KMS permissions when applicable. [Backend setup](../.github/actions/prepare/action.yml) · [Terraform S3 backend permissions](https://developer.hashicorp.com/terraform/language/backend/s3)

## Review trust and ownership

- **Federated roles.** For OIDC, use the registered issuer hostname and path, audience and exact subject claims. For GitHub Actions, match the subject issued for the repository and branch or environment. For SAML, supply the IAM provider name and AWS sign-in audience configured at your IdP. Configure the IdP to issue role assertions to authorized users. The cell targets registered IAM providers in the commercial AWS partition. [OIDC example](../inputs/federated-github.yml) · [SAML example](../inputs/federated-workforce.yml)
- **Delegated access.** Use a named caller role when that is the intended trust boundary. Trusting an entire account delegates principal selection to its administrators. A cross-account caller also needs permission in its own account to assume the target role. [Delegated audit example](../inputs/delegated-audit.yml) · [AWS principal reference](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_elements_principal.html)
- **Service-linked roles.** Assign each default service-linked role to one input per account. If the service already created it, check ownership before importing its ARN into the intended workspace and input state. The Auto Scaling example uses `module.service_linked[0].module.roles["autoscaling"].aws_iam_service_linked_role.this[0]`. The service may require dependent resources to be removed before deletion. Scope creation and deletion permissions to the intended services. [Example](../examples/all-role-types.yml) · [AWS lifecycle](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles_create-service-linked-role.html) · [Terraform import syntax](https://registry.terraform.io/providers/hashicorp/aws/6.75.0/docs/resources/iam_service_linked_role)

## Dispatch and review a run

1. Open **Actions → factory-iam-aws → Run workflow** on the default branch. Select an environment, account or input, or leave each filter at `all`. The default is plan-only. Select **apply** at dispatch to send changed targets for approval. Up to four plans run concurrently.
2. Read the run summary for changed, unchanged and failed targets. For each changed target, retrieve the private `review.txt` from the S3 path shown, compare its SHA-256 with the summary and review the IAM changes. GitHub artifacts contain the receipts. The binary plan lives alongside its review text in S3.
3. Approve the appropriate apply environment. The job selects the same target, verifies the binary's SHA-256 against its receipt and applies that saved plan. A failed plan blocks the apply matrix. Unchanged targets skip apply.

If a plan is stale or an apply partially fails, start a fresh run and review the new plans. When replanning, use a new dispatch or rerun all jobs so every selected target produces a receipt for the same attempt.

## Rename or retire an input

The sample dev state object for `telemetry` is `member-accounts/111111111111-global/factory-iam-aws/telemetry/terraform.tfstate`. The account identifies the global workspace and the input stem identifies the state key within it. Treat changes to the bucket, state group, account or input filename as state migrations.

To retire a deployed input, keep it assigned in the inventory, empty its role and group maps, and apply the reviewed deletion plan against the original state. Then remove the assignment and remove the file once its last target has been retired.
