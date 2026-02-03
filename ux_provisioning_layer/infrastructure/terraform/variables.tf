# infrastructure/terraform/variables.tf

variable "airtable_api_key" {
  description = "Personal Access Token with Metadata scopes (schema.bases:read, schema.bases:write)"
  type        = string
  sensitive   = true
}

variable "airtable_base_id" {
  description = "The ID of the Base where the UX layer is being built"
  type        = string
}

variable "campaign_statuses" {
  description = "Options for Campaign Status"
  type        = list(string)
  default     = ["Planning", "Active", "Completed", "Paused"]
}

variable "content_statuses" {
  description = "Options for Kanban Columns in Command Center"
  type        = list(string)
  default     = ["Draft", "Needs Review", "Approved"]
}