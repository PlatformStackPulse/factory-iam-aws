# Plan tests for the cell: mocked AWS provider, no credentials.
# Paths are relative to terraform/, where `make test-terraform` runs.

mock_provider "aws" {}

variables {
  account_id  = "111111111111"
  environment = "dev"
  home_region = "eu-west-1"
  instance    = "sample"
}

run "create_every_role_type" {
  command = plan
  variables { input_file = "../examples/all-role-types.yml" }

  assert {
    condition     = toset(keys(module.role)) == toset(["collector", "pipeline-reader", "workforce-reader", "audit-reader"])
    error_message = "Service, federated and cross-account entries must each create one role molecule."
  }
  assert {
    condition     = length(module.service_linked) == 1 && length(module.group) == 0
    error_message = "Linked roles share one molecule, and an omitted groups section creates none."
  }
  assert {
    condition     = toset(keys(module.service_linked[0].arns)) == toset(["autoscaling"])
    error_message = "Linked roles must keep their YAML keys."
  }
  assert {
    condition     = module.role["collector"].role_name == "psp-dev-sample-collector"
    error_message = "Role names must combine namespace, environment, input name and YAML key."
  }
}

run "skip_disabled_yaml_entries" {
  command = plan
  variables { input_file = "tests/fixtures/flags.yml" }

  assert {
    condition     = length(module.role) == 0 && length(module.service_linked) == 0 && toset(keys(output.group_arns)) == toset(["readers"])
    error_message = "Disabled entries must create no module instance, while enabled siblings retain their keys."
  }
}

run "read_the_input_named_by_instance" {
  command = plan
  variables { instance = "federated-github" }

  assert {
    condition     = module.role["release-reader"].role_name == "psp-dev-federated-github-release-reader"
    error_message = "Without input_file, the cell must read inputs/<instance>.yml."
  }
}

run "reject_an_invalid_account" {
  command = plan
  variables {
    account_id = "123"
    input_file = "tests/fixtures/flags.yml"
  }

  expect_failures = [var.account_id]
}
