import os
import sys
from pathlib import Path

def create_file(path, content=""):
    """Creates a file with optional content."""
    with open(path, "w") as f:
        f.write(content)
    print(f"Created file: {path}")

def create_structure(base_path):
    """Generates the project structure for Phase 4."""
    
    # Define the project tree
    structure = {
        "infrastructure": {
            "terraform": {
                "main.tf": "# Terraform configuration for Airtable Schema\n",
                "variables.tf": "# Input variables for API Keys and Base IDs\n",
                "outputs.tf": "# Outputs (Table IDs, View IDs)\n",
                "providers.tf": "# Airtable Provider definition\n"
            }
        },
        "src": {
            "__init__.py": "",
            "config": {
                "__init__.py": "",
                "briefing_room_config.json": '{"module": "Briefing Room", "required_fields": ["Goal", "Date", "Offer"]}',
                "command_center_config.json": '{"module": "Command Center", "view_type": "kanban", "stages": ["Draft", "Needs Review", "Approved"]}',
                "calendar_config.json": '{"module": "Calendar", "color_coding": {"LinkedIn": "Blue", "IG": "Pink"}}',
                "influencer_config.json": '{"module": "Influencer Dashboard", "sort_by": "Outreach Status"}'
            },
            "core": {
                "__init__.py": "",
                "airtable_client.py": "# Wrapper for Airtable API interaction\nclass AirtableClient:\n    pass\n",
                "view_manager.py": "# Logic to create/update Data Views via API\nclass ViewManager:\n    pass\n",
                "schema_validator.py": "# Logic to ensure tables match UI requirements\nclass SchemaValidator:\n    pass\n"
            },
            "modules": {
                "__init__.py": "",
                "briefing_room.py": "# Logic specific to Campaign Form requirements\n",
                "command_center.py": "# Logic specific to Kanban Content Assets\n",
                "calendar_view.py": "# Logic specific to Calendar Assets\n",
                "influencer_dash.py": "# Logic specific to Influencer lists\n"
            },
            "utils": {
                "__init__.py": "",
                "logger.py": "# Standard logging setup\n"
            },
            "main.py": "# Entry point for the UX Provisioning Script\n"
        },
        "tests": {
            "__init__.py": "",
            "conftest.py": "# Pytest fixtures\n",
            "test_schema_validator.py": "",
            "test_view_manager.py": "",
            "test_modules.py": ""
        },
        "scripts": {
            "deploy_ux.sh": "#!/bin/bash\n# Shell script to run Terraform and Python config\n"
        },
        ".gitignore": "__pycache__/\n*.pyc\n.env\n.terraform/\n",
        "requirements.txt": "requests==2.31.0\npytest==7.4.0\npython-dotenv==1.0.0\n",
        "README.md": "# Phase 4: UX Layer Provisioning\n\nAutomated setup for Airtable Interfaces backing data."
    }

    base_path = Path(base_path)

    # Recursive function to build the tree
    def build_tree(current_path, structure_dict):
        if not current_path.exists():
            os.makedirs(current_path)
            print(f"Created directory: {current_path}")

        for name, content in structure_dict.items():
            path = current_path / name
            if isinstance(content, dict):
                build_tree(path, content)
            else:
                create_file(path, content)

    build_tree(base_path, structure)
    print(f"\n✅ Project scaffolding generated successfully at: {base_path.absolute()}")

if __name__ == "__main__":
    # Defaults to creating a folder named 'ux_provisioning_layer' in current dir
    target_dir = "ux_provisioning_layer"
    if len(sys.argv) > 1:
        target_dir = sys.argv[1]
    
    create_structure(target_dir)