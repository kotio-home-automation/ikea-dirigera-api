import pytest
from fastapi.testclient import TestClient
from dirigera_http_api import app

@pytest.fixture
def client():
    return TestClient(app)
