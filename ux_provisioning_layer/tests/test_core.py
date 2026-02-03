# tests/test_core.py
import pytest
from unittest.mock import MagicMock, patch
from src.core.airtable_client import AirtableClient
from src.core.view_manager import ViewManager

@pytest.fixture
def mock_client():
    client = AirtableClient("key_fake", "app_fake")
    client._request = MagicMock()
    return client

def test_ensure_view_exists_creates_new(mock_client):
    """Test that ViewManager creates a view if it doesn't exist."""
    manager = ViewManager(mock_client)
    
    # Mock list_views to return empty
    mock_client._request.side_effect = [
        {"views": []},              # Response for list_views
        {"id": "viwNew123"}         # Response for create_view
    ]
    
    view_id = manager.ensure_view_exists("tbl123", "Command Center Source", "grid")
    
    assert view_id == "viwNew123"
    # Verify create_view was called with correct payload
    assert mock_client._request.call_args_list[1][0][2]['name'] == "Command Center Source"

def test_ensure_view_exists_returns_existing(mock_client):
    """Test that ViewManager returns ID if view already exists."""
    manager = ViewManager(mock_client)
    
    # Mock list_views to return existing view
    mock_client._request.return_value = {
        "views": [{"id": "viwExisting", "name": "Command Center Source"}]
    }
    
    view_id = manager.ensure_view_exists("tbl123", "Command Center Source", "grid")
    
    assert view_id == "viwExisting"
    # Verify create_view was NOT called
    assert mock_client._request.call_count == 1