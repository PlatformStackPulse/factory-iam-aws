module "role" {
  source   = "git::https://github.com/PlatformStackPulse/tf-molecule-iam-service-role-aws.git?ref=246cb8cd42dff9556906fca40e7deeea50303862"
  for_each = { for key, role in local.roles : key => role if try(role.enabled, true) }

  context               = local.context
  attributes            = [each.key]
  definition            = each.value
  federation_account_id = var.account_id
}

module "group" {
  source   = "git::https://github.com/PlatformStackPulse/tf-molecule-iam-group-membership-aws.git?ref=c4a4967ded90c1fb3000e2cfdb0b7423afeca162"
  for_each = { for key, group in try(local.intent.groups, {}) : key => group if try(group.enabled, true) }

  context     = local.context
  attributes  = [each.key]
  user_names  = each.value.users
  policy_arns = try(each.value.policy_arns, [])
}

module "service_linked" {
  source = "git::https://github.com/PlatformStackPulse/tf-molecule-iam-service-linked-roles-aws.git?ref=c2bab0aa781dae5f641d315d52ad7a36e391e4a3"
  count  = length(local.linked_roles) > 0 ? 1 : 0

  context = local.context
  roles   = local.linked_roles
}
