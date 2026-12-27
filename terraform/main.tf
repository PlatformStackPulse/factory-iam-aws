module "role" {
  source   = "git::https://github.com/PlatformStackPulse/tf-molecule-iam-service-role-aws.git?ref=v1.2.1"
  for_each = { for key, role in local.roles : key => role if try(role.enabled, true) }

  context               = local.context
  attributes            = [each.key]
  definition            = each.value
  federation_account_id = var.account_id
}

module "group" {
  source   = "git::https://github.com/PlatformStackPulse/tf-molecule-iam-group-membership-aws.git?ref=v1.1.1"
  for_each = { for key, group in try(local.intent.groups, {}) : key => group if try(group.enabled, true) }

  context     = local.context
  attributes  = [each.key]
  user_names  = each.value.users
  policy_arns = try(each.value.policy_arns, [])
}

module "service_linked" {
  source = "git::https://github.com/PlatformStackPulse/tf-molecule-iam-service-linked-roles-aws.git?ref=v1.0.2"
  count  = length(local.linked_roles) > 0 ? 1 : 0

  context = local.context
  roles   = local.linked_roles
}
