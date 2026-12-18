output "role_arns" {
  description = "ARNs for all enabled roles by input key."
  value       = merge({ for key, role in module.role : key => role.role_arn }, try(module.service_linked[0].arns, {}))
  precondition {
    condition     = length(distinct(local.role_keys)) == length(local.role_keys)
    error_message = "Each role key must be unique across the four YAML role sections."
  }
}

output "group_arns" {
  description = "IAM group ARNs by input key."
  value       = { for key, group in module.group : key => group.group_arn }
}
