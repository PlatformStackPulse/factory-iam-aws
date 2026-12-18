.DEFAULT_GOAL := help

PYTHON ?= python3
TERRAFORM ?= terraform
TERRAFORM_DOCS ?= terraform-docs
TFSEC ?= tfsec

.PHONY: help discover fmt fmt-check docs docs-check init validate security test-python test-terraform test check

help: ## List the local development commands
	@awk 'BEGIN { FS = ":.*## " } /^[a-z][a-z-]*:.*## / { printf "  %-16s %s\n", $$1, $$2 }' $(MAKEFILE_LIST)

discover: ## Validate the inventory and print its GitHub Actions matrix as JSON
	@$(PYTHON) scripts/discover.py

fmt: ## Format the Terraform source and tests
	$(TERRAFORM) fmt -recursive

fmt-check: ## Show Terraform formatting differences
	$(TERRAFORM) fmt -check -diff -recursive

docs: ## Regenerate the Terraform cell reference
	$(TERRAFORM_DOCS) terraform

docs-check: ## Fail if the checked-in cell reference is stale
	$(TERRAFORM_DOCS) --output-check terraform

init: ## Install pinned modules and providers with the backend disabled
	$(TERRAFORM) -chdir=terraform init -backend=false -input=false -lockfile=readonly

validate: init ## Validate the Terraform cell
	$(TERRAFORM) -chdir=terraform validate

security: validate ## Scan the initialized cell with each selected account and input
	TFSEC="$(TFSEC)" $(PYTHON) -m scripts.scan

test-python: ## Run the catalog, security scan and plan-receipt unit tests
	$(PYTHON) -m unittest discover -s tests

test-terraform: init ## Run the cell's plan tests with a mocked AWS provider
	$(TERRAFORM) -chdir=terraform test

test: test-python test-terraform ## Run both test suites

check: discover fmt-check docs-check test-python security test-terraform ## Check the catalog, docs, security and both test suites
