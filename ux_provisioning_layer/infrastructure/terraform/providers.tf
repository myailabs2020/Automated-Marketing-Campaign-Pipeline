# Airtable Provider definition
# infrastructure/terraform/providers.tf

terraform {
  required_providers {
    airtable = {
      source  = "community/airtable" # Hypothetical standard registry source
      version = "~> 0.1.0"
    }
  }
}

provider "airtable" {
  api_key = var.airtable_api_key
  base_id = var.airtable_base_id
}