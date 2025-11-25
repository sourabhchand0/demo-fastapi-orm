"""Integration tests for FastAPI application startup."""

import pytest
from httpx import AsyncClient
from fastapi.testclient import TestClient

from app import app


class TestAppStartup:
    """Test FastAPI application startup and basic endpoints."""

    def test_app_creation(self):
        """Test that FastAPI app can be created."""
        assert app is not None
        assert app.title == "WI ORM MS"
        assert app.version == "0.1.0"

    def test_openapi_schema(self):
        """Test that OpenAPI schema is generated correctly."""
        schema = app.openapi()
        assert schema["info"]["title"] == "WI ORM MS"
        assert schema["info"]["version"] == "0.1.0"
        assert "/health" in schema["paths"]
        assert "/" in schema["paths"]

    def test_root_endpoint(self):
        """Test root endpoint returns correct response."""
        client = TestClient(app)
        response = client.get("/")

        assert response.status_code == 200
        data = response.json()
        assert data["service"] == "WI ORM MS"
        assert data["version"] == "0.1.0"
        assert "docs" in data
        assert "health" in data

    def test_health_endpoint(self):
        """Test health check endpoint returns correct response."""
        client = TestClient(app)
        response = client.get("/health")

        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert data["service"] == "demo-fastapi-orm"
        assert data["version"] == "0.1.0"
        assert "databases" in data

    @pytest.mark.asyncio
    async def test_async_endpoints(self):
        """Test async endpoints work correctly."""
        async with AsyncClient(app=app, base_url="http://testserver") as client:
            # Test root endpoint
            response = await client.get("/")
            assert response.status_code == 200

            # Test health endpoint
            response = await client.get("/health")
            assert response.status_code == 200


class TestMiddleware:
    """Test application middleware."""

    def test_cors_middleware(self):
        """Test CORS middleware is configured."""
        # Check if CORS middleware is in the app middleware stack
        cors_middleware = None
        for middleware in app.user_middleware:
            if hasattr(middleware, "cls") and "CORSMiddleware" in str(middleware.cls):
                cors_middleware = middleware
                break

        assert cors_middleware is not None, "CORS middleware should be configured"

    def test_trusted_host_middleware_in_production(self):
        """Test trusted host middleware is added in production mode."""
        # This would require mocking settings.debug = False
        # For now, just check that the middleware can be added
        pass  # TODO: Implement when production config is tested


class TestExceptionHandlers:
    """Test custom exception handlers."""

    def test_wiorm_exception_handler(self):
        """Test WIORMException handler."""
        from core.exceptions import WIORMException

        # Test with TestClient - exceptions in endpoints would need to be triggered
        # This is a placeholder for when actual endpoints that can raise exceptions are added
        pass  # TODO: Implement when endpoints are added

    def test_general_exception_handler(self):
        """Test general exception handler."""
        # This would require an endpoint that raises an unhandled exception
        pass  # TODO: Implement when endpoints are added


if __name__ == "__main__":
    pytest.main([__file__])
