# infrastructure/terraform/main.tf

# ---------------------------------------------------------
# MODULE 1: THE BRIEFING ROOM (Campaigns Table)
# Purpose: Backend for the Interface Form "Create Campaign"
# ---------------------------------------------------------

resource "airtable_table" "campaigns" {
  name        = "Campaigns"
  description = "Master table for Marketing Campaigns. Source for 'Briefing Room' UI."
  
  # Field: Primary Name
  field {
    name = "Campaign Name"
    type = "singleLineText"
  }

  # Field: Goal (Briefing Room Requirement)
  field {
    name = "Goal"
    type = "multilineText"
    description = "What are we trying to achieve?"
  }

  # Field: Launch Date (Briefing Room Requirement)
  field {
    name = "Launch Date"
    type = "date"
    options = {
      date_format = "YYYY-MM-DD"
    }
  }

  # Field: Offer (Briefing Room Requirement)
  field {
    name = "Offer"
    type = "singleSelect"
    options = {
      choices = ["Discount", "Webinar", "E-book", "Consultation", "Product Launch"]
    }
  }
  
  # Field: Status (System Field)
  field {
    name = "Status"
    type = "singleSelect"
    options = {
      choices = var.campaign_statuses
    }
  }
}

# ---------------------------------------------------------
# MODULE 2: THE COMMAND CENTER (Content Assets Table)
# Purpose: Backend for the Kanban Board
# ---------------------------------------------------------

resource "airtable_table" "content_assets" {
  name        = "Content_Assets"
  description = "Individual content pieces. Source for 'Command Center' Kanban."

  # Field: Headline (Card Title)
  field {
    name = "Headline"
    type = "singleLineText"
  }

  # Field: Copy (Editable on Card)
  field {
    name = "Copy"
    type = "richText"
    description = "The actual body content of the post."
  }

  # Field: Status (The Kanban Columns)
  field {
    name = "Status"
    type = "singleSelect"
    options = {
      choices = var.content_statuses
    }
  }

  # Field: Platform (For Color Coding in Calendar later)
  field {
    name = "Platform"
    type = "singleSelect"
    options = {
      choices = ["LinkedIn", "Instagram", "Twitter", "Email"]
    }
  }

  # Field: Link to Campaign (Relational Integrity)
  field {
    name = "Related Campaign"
    type = "multipleRecordLinks"
    options = {
      linked_table_id = airtable_table.campaigns.id
    }
  }
}


# OPTIMIZATION: Export Field IDs to decouple logic from Display Names
resource "local_file" "app_infrastructure_config" {
  filename = "${path.module}/../../src/config/generated_infrastructure.json"
  content  = jsonencode({
    environment = var.environment
    tables = {
      campaigns = {
        id = airtable_table.campaigns.id
        fields = {
          # dynamically lookup field IDs based on the resource definition
          goal        = [for f in airtable_table.campaigns.field : f.id if f.name == "Goal"][0]
          launch_date = [for f in airtable_table.campaigns.field : f.id if f.name == "Launch Date"][0]
          offer       = [for f in airtable_table.campaigns.field : f.id if f.name == "Offer"][0]
          status      = [for f in airtable_table.campaigns.field : f.id if f.name == "Status"][0]
        }
      }
      content_assets = {
        id = airtable_table.content_assets.id
        fields = {
          status   = [for f in airtable_table.content_assets.field : f.id if f.name == "Status"][0]
          platform = [for f in airtable_table.content_assets.field : f.id if f.name == "Platform"][0]
          headline = [for f in airtable_table.content_assets.field : f.id if f.name == "Headline"][0]
          copy     = [for f in airtable_table.content_assets.field : f.id if f.name == "Copy"][0]
        }
      }
    }
  })
}