terraform {
  required_version = "= 1.11.3"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "= 6.75.0"
    }
  }
  backend "s3" {}
}

provider "aws" {
  region              = var.home_region
  allowed_account_ids = [var.account_id]
}
