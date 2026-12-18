variable "account_id" {
  description = "12-digit AWS account ID selected from `accounts.yml`."
  type        = string
  validation {
    condition     = can(regex("^[0-9]{12}$", var.account_id))
    error_message = "Supply a 12-digit AWS account ID from accounts.yml."
  }
}

variable "home_region" {
  description = "Region used for provider requests to the target account."
  type        = string
}

variable "environment" {
  description = "Inventory environment included in the shared naming context."
  type        = string
}

variable "instance" {
  description = "Input filename stem used to select the YAML definition and name its resources."
  type        = string
  validation {
    condition     = can(regex("^[a-z][a-z0-9-]{0,23}$", var.instance))
    error_message = "Use an input filename stem of 1–24 lowercase letters, digits or hyphens beginning with a letter."
  }
}

variable "input_file" {
  description = "Optional YAML path for local checks. The factory reads `inputs/<instance>.yml` by default."
  type        = string
  default     = null
}
