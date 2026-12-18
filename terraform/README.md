# IAM cell reference

The workflow supplies the target account and selects one YAML input. Module sources below identify the molecule revisions that implement the cell. Regenerate this reference with `make docs` from the repository root. [Input examples](../README.md#choose-an-input)

<!-- BEGIN_TF_DOCS -->
## Requirements

| Name | Version |
| ---- | ------- |
| terraform | = 1.11.3 |
| aws | = 6.75.0 |

## Modules

| Name | Source | Version |
| ---- | ------ | ------- |
| group | git::https://github.com/PlatformStackPulse/tf-molecule-iam-group-membership-aws.git | c4a4967ded90c1fb3000e2cfdb0b7423afeca162 |
| role | git::https://github.com/PlatformStackPulse/tf-molecule-iam-service-role-aws.git | 246cb8cd42dff9556906fca40e7deeea50303862 |
| service\_linked | git::https://github.com/PlatformStackPulse/tf-molecule-iam-service-linked-roles-aws.git | c2bab0aa781dae5f641d315d52ad7a36e391e4a3 |

## Inputs

| Name | Description | Type | Default | Required |
| ---- | ----------- | ---- | ------- | :------: |
| account\_id | 12-digit AWS account ID selected from `accounts.yml`. | `string` | n/a | yes |
| environment | Inventory environment included in the shared naming context. | `string` | n/a | yes |
| home\_region | Region used for provider requests to the target account. | `string` | n/a | yes |
| input\_file | Optional YAML path for local checks. The factory reads `inputs/<instance>.yml` by default. | `string` | `null` | no |
| instance | Input filename stem used to select the YAML definition and name its resources. | `string` | n/a | yes |

## Outputs

| Name | Description |
| ---- | ----------- |
| group\_arns | IAM group ARNs by input key. |
| role\_arns | ARNs for all enabled roles by input key. |
<!-- END_TF_DOCS -->
