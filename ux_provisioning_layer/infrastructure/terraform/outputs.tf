# infrastructure/terraform/outputs.tf

output "campaigns_table_id" {
  value       = airtable_table.campaigns.id
  description = "The internal ID of the Campaigns table"
}

output "content_assets_table_id" {
  value       = airtable_table.content_assets.id
  description = "The internal ID of the Content Assets table"
}

output "kanban_status_field_id" {
  # We need this ID to programmatically configure the Kanban view grouping later
  value = [for f in airtable_table.content_assets.field : f.id if f.name == "Status"][0]
}