module "role" {
  source   = "git::https://github.com/PlatformStackPulse/tf-molecule-iam-service-role-aws.git?ref=3c9582712df84799a877861277c39e30a31a70e8"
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
  source = "git::https://github.com/PlatformStackPulse/tf-molecule-iam-service-linked-roles-aws.git?ref=4c99fd020732abf73f2fb91ed17b168d85ba0a34"
  count  = length(local.linked_roles) > 0 ? 1 : 0

  context = local.context
  roles   = local.linked_roles
}
