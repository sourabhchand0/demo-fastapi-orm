"""Black Box Tests for User API Endpoints.

These tests focus on API behavior from an external perspective,
without knowledge of internal implementation details.
"""

import pytest
from fastapi.testclient import TestClient

from app import app


class TestUserAPICreation:
    """Black box tests for user creation endpoint."""

    @pytest.fixture
    def client(self):
        """Create test client."""
        return TestClient(app)

    def test_create_user_success(self, client):
        """Test successful user creation from API perspective."""
        # Given: Valid user data
        user_data = {
            "name": "John Doe",
            "email": "john.doe@example.com",
            "age": 30,
            "is_active": True,
        }

        # When: POST request to create user
        response = client.post("/api/v1/postgres/users/", json=user_data)

        # Then: User is created successfully
        assert response.status_code == 201
        data = response.json()
        assert data["name"] == user_data["name"]
        assert data["email"] == user_data["email"]
        assert data["age"] == user_data["age"]
        assert data["is_active"] == user_data["is_active"]
        assert "id" in data  # System-generated field
        assert "created_at" in data  # System-generated timestamp

    def test_create_user_duplicate_email(self, client):
        """Test that duplicate email returns error."""
        # Given: User already exists
        user_data = {
            "name": "First User",
            "email": "duplicate@example.com",
            "age": 25,
        }
        client.post("/api/v1/postgres/users/", json=user_data)

        # When: Try to create user with same email
        duplicate_data = {
            "name": "Second User",
            "email": "duplicate@example.com",  # Same email
            "age": 30,
        }
        response = client.post("/api/v1/postgres/users/", json=duplicate_data)

        # Then: Error response is returned
        assert response.status_code == 400
        error_data = response.json()
        assert "detail" in error_data
        # Error message should indicate email conflict
        assert "email" in error_data["detail"].lower() or "exists" in error_data["detail"].lower()

    def test_create_user_invalid_data(self, client):
        """Test validation errors for invalid input."""
        # Given: Invalid user data (missing required fields)
        invalid_data = {
            "name": "Incomplete User",
            # Missing email and age
        }

        # When: POST request with invalid data
        response = client.post("/api/v1/postgres/users/", json=invalid_data)

        # Then: Validation error is returned
        assert response.status_code == 422  # Unprocessable Entity
        error_data = response.json()
        assert "detail" in error_data

    def test_create_user_invalid_email_format(self, client):
        """Test that invalid email format is rejected."""
        # Given: User data with invalid email
        invalid_data = {
            "name": "Test User",
            "email": "not-an-email",  # Invalid format
            "age": 25,
        }

        # When: POST request
        response = client.post("/api/v1/postgres/users/", json=invalid_data)

        # Then: Validation error
        assert response.status_code == 422


class TestUserAPIRetrieval:
    """Black box tests for user retrieval endpoints."""

    @pytest.fixture
    def client(self):
        """Create test client."""
        return TestClient(app)

    @pytest.fixture
    def sample_users(self, client):
        """Create sample users for testing."""
        users = [
            {"name": "Alice", "email": "alice@test.com", "age": 25, "is_active": True},
            {"name": "Bob", "email": "bob@test.com", "age": 35, "is_active": True},
            {"name": "Charlie", "email": "charlie@test.com", "age": 45, "is_active": False},
        ]
        created_users = []
        for user_data in users:
            response = client.post("/api/v1/postgres/users/", json=user_data)
            created_users.append(response.json())
        return created_users

    def test_get_user_by_id_success(self, client, sample_users):
        """Test retrieving user by ID."""
        # Given: User exists (from fixture)
        user_id = sample_users[0]["id"]

        # When: GET request for user
        response = client.get(f"/api/v1/postgres/users/{user_id}")

        # Then: User data is returned
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == user_id
        assert data["name"] == "Alice"
        assert data["email"] == "alice@test.com"

    def test_get_user_by_id_not_found(self, client):
        """Test that non-existent user returns 404."""
        # Given: User ID that doesn't exist
        non_existent_id = 99999

        # When: GET request
        response = client.get(f"/api/v1/postgres/users/{non_existent_id}")

        # Then: Not found error
        assert response.status_code == 404
        error_data = response.json()
        assert "detail" in error_data

    def test_list_users_pagination(self, client, sample_users):
        """Test pagination behavior."""
        # Given: Multiple users exist (from fixture)

        # When: GET request with pagination
        response = client.get("/api/v1/postgres/users/?page=1&page_size=2")

        # Then: Paginated response structure
        assert response.status_code == 200
        data = response.json()
        assert "items" in data
        assert "total" in data
        assert "page" in data
        assert "page_size" in data
        assert "has_next" in data
        assert "has_prev" in data
        assert len(data["items"]) <= 2  # Page size limit

    def test_list_users_filter_by_age(self, client, sample_users):
        """Test filtering users by age."""
        # Given: Users with different ages (from fixture)

        # When: GET request with age filter
        response = client.get("/api/v1/postgres/users/?age_min=30")

        # Then: Only users matching filter are returned
        assert response.status_code == 200
        data = response.json()
        assert all(user["age"] >= 30 for user in data["items"])

    def test_list_users_filter_by_active_status(self, client, sample_users):
        """Test filtering users by active status."""
        # Given: Users with different active statuses (from fixture)

        # When: GET request with active filter
        response = client.get("/api/v1/postgres/users/?is_active=true")

        # Then: Only active users are returned
        assert response.status_code == 200
        data = response.json()
        assert all(user["is_active"] is True for user in data["items"])


class TestUserAPIUpdate:
    """Black box tests for user update endpoint."""

    @pytest.fixture
    def client(self):
        """Create test client."""
        return TestClient(app)

    @pytest.fixture
    def existing_user(self, client):
        """Create a user for update testing."""
        user_data = {
            "name": "Original Name",
            "email": "original@test.com",
            "age": 25,
            "is_active": True,
        }
        response = client.post("/api/v1/postgres/users/", json=user_data)
        return response.json()

    def test_update_user_success(self, client, existing_user):
        """Test successful user update."""
        # Given: Existing user and update data
        user_id = existing_user["id"]
        update_data = {
            "name": "Updated Name",
            "age": 30,
        }

        # When: PUT request to update user
        response = client.put(f"/api/v1/postgres/users/{user_id}", json=update_data)

        # Then: User is updated
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == update_data["name"]
        assert data["age"] == update_data["age"]
        assert data["email"] == existing_user["email"]  # Unchanged

    def test_update_user_not_found(self, client):
        """Test updating non-existent user."""
        # Given: Non-existent user ID
        non_existent_id = 99999
        update_data = {"name": "New Name"}

        # When: PUT request
        response = client.put(f"/api/v1/postgres/users/{non_existent_id}", json=update_data)

        # Then: Not found error
        assert response.status_code == 404


class TestUserAPIDelete:
    """Black box tests for user deletion endpoint."""

    @pytest.fixture
    def client(self):
        """Create test client."""
        return TestClient(app)

    @pytest.fixture
    def existing_user(self, client):
        """Create a user for deletion testing."""
        user_data = {
            "name": "To Be Deleted",
            "email": "delete@test.com",
            "age": 25,
        }
        response = client.post("/api/v1/postgres/users/", json=user_data)
        return response.json()

    def test_delete_user_success(self, client, existing_user):
        """Test successful user deletion."""
        # Given: Existing user
        user_id = existing_user["id"]

        # When: DELETE request
        response = client.delete(f"/api/v1/postgres/users/{user_id}")

        # Then: User is deleted
        assert response.status_code == 200

        # Verify user no longer exists
        get_response = client.get(f"/api/v1/postgres/users/{user_id}")
        assert get_response.status_code == 404

    def test_delete_user_not_found(self, client):
        """Test deleting non-existent user."""
        # Given: Non-existent user ID
        non_existent_id = 99999

        # When: DELETE request
        response = client.delete(f"/api/v1/postgres/users/{non_existent_id}")

        # Then: Not found error
        assert response.status_code == 404


class TestUserAPIResponseFormat:
    """Black box tests for API response format consistency."""

    @pytest.fixture
    def client(self):
        """Create test client."""
        return TestClient(app)

    def test_response_content_type(self, client):
        """Test that responses have correct content type."""
        # Given: Any endpoint
        # When: GET request
        response = client.get("/api/v1/postgres/users/")

        # Then: Content type is JSON
        assert response.status_code == 200
        assert "application/json" in response.headers["content-type"]

    def test_error_response_format(self, client):
        """Test that error responses have consistent format."""
        # Given: Invalid request
        # When: GET non-existent user
        response = client.get("/api/v1/postgres/users/99999")

        # Then: Error response has standard format
        assert response.status_code == 404
        error_data = response.json()
        assert "detail" in error_data  # Standard FastAPI error format

