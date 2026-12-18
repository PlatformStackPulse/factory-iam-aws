locals {
  intent = yamldecode(file(coalesce(var.input_file, "${path.root}/../inputs/${var.instance}.yml")))
  context = {
    namespace   = "psp"
    environment = var.environment
    name        = var.instance
    tags        = { Owner = local.intent.owner, Factory = "factory-iam-aws" }
  }

  role_sections = [
    try(local.intent.service_roles, {}),
    try(local.intent.federated_roles, {}),
    try(local.intent.cross_account_roles, {})
  ]
  roles        = merge(local.role_sections...)
  role_keys    = concat(flatten([for section in local.role_sections : keys(section)]), keys(try(local.intent.service_linked_roles, {})))
  linked_roles = { for key, role in try(local.intent.service_linked_roles, {}) : key => role if try(role.enabled, true) }
}
