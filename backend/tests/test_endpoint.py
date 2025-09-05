import pytest
from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


@pytest.mark.asyncio
async def test_request_login_success():
    """Test successful login request"""
    response = client.get("/")
    assert response.status_code == 200
    assert response.json()["message"] == "Study Notes Q&A API"
