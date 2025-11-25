"""Tests for health check endpoint."""

import pytest
from fastapi.testclient import TestClient

from app import app
from core.config import settings


class TestHealthCheck:
    """Test health check endpoint functionality."""

    def test_health_check_response(self):
        """Test health check returns expected structure."""
        client = TestClient(app)
        response = client.get("/health")

        assert response.status_code == 200
        data = response.json()

        # Check required fields
        assert "status" in data
        assert "service" in data
        assert "version" in data
        assert "databases" in data

        # Check values
        assert data["status"] == "healthy"
        assert data["service"] == "demo-fastapi-orm"
        assert data["version"] == "0.1.0"

    def test_health_check_databases_field(self):
        """Test databases field contains enabled databases."""
        client = TestClient(app)
        response = client.get("/health")

        assert response.status_code == 200
        data = response.json()

        # The databases field should be a list
        assert isinstance(data["databases"], list)

        # It should match what settings.enabled_databases returns
        assert data["databases"] == settings.enabled_databases

    def test_health_check_content_type(self):
        """Test health check returns JSON content type."""
        client = TestClient(app)
        response = client.get("/health")

        assert response.status_code == 200
        assert response.headers["content-type"] == "application/json"

    @pytest.mark.parametrize("endpoint", ["/health", "/health/"])
    def test_health_check_variations(self, endpoint):
        """Test health check works with and without trailing slash."""
        client = TestClient(app)
        response = client.get(endpoint)

        # Note: FastAPI handles trailing slashes automatically
        assert response.status_code in [200, 307]  # 307 for redirect if configured

    def test_health_check_method_not_allowed(self):
        """Test health check rejects non-GET methods."""
        client = TestClient(app)

        # Test POST
        response = client.post("/health")
        assert response.status_code == 405

        # Test PUT
        response = client.put("/health")
        assert response.status_code == 405

        # Test DELETE
        response = client.delete("/health")
        assert response.status_code == 405


if __name__ == "__main__":
    pytest.main([__file__])
