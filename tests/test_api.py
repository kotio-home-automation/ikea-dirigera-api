import pytest
from unittest.mock import patch, MagicMock
from fastapi.testclient import TestClient
from dirigera_http_api import app

@pytest.fixture
def client():
    return TestClient(app)

def test_get_lights(client):
    with patch('dirigera_http_api.dirigera_hub') as mock_hub:
        mock_light = MagicMock()
        mock_light.attributes.custom_name = "Mock Light"
        mock_light.attributes.light_level = 50
        mock_light.attributes.is_on = True
        mock_light.last_seen = None
        mock_light.id = "123"
        mock_hub.get_lights.return_value = [mock_light]

        response = client.get("/lights")

        assert response.status_code == 200
        assert response.json()[0]["name"] == "Mock Light"
        mock_hub.get_lights.assert_called_once()

def test_set_brightness(client):
    with patch('dirigera_http_api.dirigera_hub') as mock_hub:
        mock_light = MagicMock()
        mock_light.attributes.custom_name = "Mock Light"
        mock_light.attributes.is_on = True
        mock_hub.get_light_by_id.return_value = mock_light
        
        response = client.post("/lights/brightness", json={"id": "123", "level": 75})
        
        assert response.status_code == 200
        mock_light.set_light_level.assert_called_with(75)
        assert response.json()["success"] is True
