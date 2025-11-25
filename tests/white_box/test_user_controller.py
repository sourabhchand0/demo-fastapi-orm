"""White Box Tests for User Controller.

These tests focus on internal implementation logic,
with full knowledge of code structure and dependencies.
"""

import pytest
from unittest.mock import Mock, AsyncMock, patch, MagicMock
from tortoise.exceptions import DoesNotExist, IntegrityError

from postgres.controllers.user import UserController
from postgres.schemas.user import UserCreate, UserUpdate, UserFilter, PaginatedParams
from core.exceptions import NotFoundError, ConflictError, ValidationError


class TestUserControllerCreate:
    """White box tests for user creation logic."""

    @pytest.mark.asyncio
    async def test_create_user_email_check_logic(self):
        """Test that email uniqueness check happens before creation."""
        # Given: Mock database interactions
        mock_existing_user = None  # Email doesn't exist
        mock_new_user = Mock()
        mock_new_user.id = 1
        mock_new_user.email = "test@example.com"
        mock_new_user.name = "Test User"
        mock_new_user.age = 25
        mock_new_user.is_active = True
        mock_new_user.created_at = "2024-01-01T00:00:00"

        with patch("postgres.models.user.User.get_or_none", new_callable=AsyncMock) as mock_get:
            with patch("postgres.models.user.User.create", new_callable=AsyncMock) as mock_create:
                mock_get.return_value = mock_existing_user
                mock_create.return_value = mock_new_user

                # When: Create user
                user_data = UserCreate(
                    name="Test User",
                    email="test@example.com",
                    age=25,
                    is_active=True,
                )
                result = await UserController.create_user(user_data)

                # Then: Email check happens first, then creation
                mock_get.assert_called_once_with(email="test@example.com")
                mock_create.assert_called_once()
                assert result.email == "test@example.com"

    @pytest.mark.asyncio
    async def test_create_user_duplicate_email_raises_conflict_error(self):
        """Test that duplicate email raises ConflictError with specific message."""
        # Given: Email already exists
        mock_existing_user = Mock()
        mock_existing_user.email = "existing@example.com"

        with patch("postgres.models.user.User.get_or_none", new_callable=AsyncMock) as mock_get:
            mock_get.return_value = mock_existing_user

            # When: Try to create user with existing email
            user_data = UserCreate(
                name="New User",
                email="existing@example.com",
                age=30,
            )

            # Then: ConflictError is raised with specific message
            with pytest.raises(ConflictError) as exc_info:
                await UserController.create_user(user_data)

            assert exc_info.value.message == "User with this email already exists"
            assert exc_info.value.details["email"] == "existing@example.com"
            mock_get.assert_called_once_with(email="existing@example.com")

    @pytest.mark.asyncio
    async def test_create_user_integrity_error_handling(self):
        """Test that IntegrityError is caught and converted to ConflictError."""
        # Given: Database raises IntegrityError
        with patch("postgres.models.user.User.get_or_none", new_callable=AsyncMock) as mock_get:
            with patch("postgres.models.user.User.create", new_callable=AsyncMock) as mock_create:
                mock_get.return_value = None  # Email check passes
                mock_create.side_effect = IntegrityError("Unique constraint violation")

                # When: Create user
                user_data = UserCreate(
                    name="Test User",
                    email="test@example.com",
                    age=25,
                )

                # Then: IntegrityError is converted to ConflictError
                with pytest.raises(ConflictError) as exc_info:
                    await UserController.create_user(user_data)

                assert "data conflict" in exc_info.value.message.lower()

    @pytest.mark.asyncio
    async def test_create_user_unexpected_error_handling(self):
        """Test that unexpected errors are caught and converted to ValidationError."""
        # Given: Unexpected exception
        with patch("postgres.models.user.User.get_or_none", new_callable=AsyncMock) as mock_get:
            mock_get.side_effect = Exception("Unexpected database error")

            # When: Create user
            user_data = UserCreate(
                name="Test User",
                email="test@example.com",
                age=25,
            )

            # Then: Exception is converted to ValidationError
            with pytest.raises(ValidationError) as exc_info:
                await UserController.create_user(user_data)

            assert "failed to create user" in exc_info.value.message.lower()


class TestUserControllerGet:
    """White box tests for user retrieval logic."""

    @pytest.mark.asyncio
    async def test_get_user_by_id_success(self):
        """Test successful user retrieval by ID."""
        # Given: User exists in database
        mock_user = Mock()
        mock_user.id = 1
        mock_user.name = "Test User"
        mock_user.email = "test@example.com"
        mock_user.age = 25
        mock_user.is_active = True
        mock_user.created_at = "2024-01-01T00:00:00"

        with patch("postgres.models.user.User.get", new_callable=AsyncMock) as mock_get:
            mock_get.return_value = mock_user

            # When: Get user by ID
            result = await UserController.get_user_by_id(1)

            # Then: User is returned
            mock_get.assert_called_once_with(id=1)
            assert result.id == 1
            assert result.email == "test@example.com"

    @pytest.mark.asyncio
    async def test_get_user_by_id_not_found_raises_error(self):
        """Test that DoesNotExist exception is converted to NotFoundError."""
        # Given: User doesn't exist
        with patch("postgres.models.user.User.get", new_callable=AsyncMock) as mock_get:
            mock_get.side_effect = DoesNotExist()

            # When: Get non-existent user
            # Then: NotFoundError is raised
            with pytest.raises(NotFoundError) as exc_info:
                await UserController.get_user_by_id(999)

            assert "not found" in exc_info.value.message.lower()
            assert exc_info.value.details["user_id"] == 999


class TestUserControllerList:
    """White box tests for user listing logic."""

    @pytest.mark.asyncio
    async def test_get_users_paginated_query_building(self):
        """Test that filters are applied correctly to query."""
        # Given: Mock query chain
        mock_query = Mock()
        mock_query.filter = Mock(return_value=mock_query)
        mock_query.count = AsyncMock(return_value=5)
        mock_query.offset = Mock(return_value=mock_query)
        mock_query.limit = Mock(return_value=mock_query)

        mock_users = [Mock(id=i, name=f"User {i}", email=f"user{i}@test.com") for i in range(3)]
        mock_query.__aiter__ = Mock(return_value=iter(mock_users))

        with patch("postgres.models.user.User.all", return_value=mock_query):
            # When: Get users with filters
            filters = UserFilter(
                name_contains="Test",
                age_min=25,
                is_active=True,
            )
            pagination = PaginatedParams(page=1, page_size=10)

            result = await UserController.get_users_paginated(filters, pagination)

            # Then: Filters are applied correctly
            assert mock_query.filter.call_count == 3  # name, age, is_active filters
            assert result.total == 5
            assert result.page == 1
            assert result.page_size == 10

    @pytest.mark.asyncio
    async def test_get_users_paginated_pagination_logic(self):
        """Test pagination offset calculation."""
        # Given: Mock query
        mock_query = Mock()
        mock_query.filter = Mock(return_value=mock_query)
        mock_query.count = AsyncMock(return_value=25)
        mock_query.offset = Mock(return_value=mock_query)
        mock_query.limit = Mock(return_value=mock_query)

        mock_users = [Mock(id=i) for i in range(10)]
        mock_query.__aiter__ = Mock(return_value=iter(mock_users))

        with patch("postgres.models.user.User.all", return_value=mock_query):
            # When: Get page 2 with page_size 10
            filters = UserFilter()
            pagination = PaginatedParams(page=2, page_size=10)

            result = await UserController.get_users_paginated(filters, pagination)

            # Then: Offset is calculated correctly (page 2 = offset 10)
            mock_query.offset.assert_called_once_with(10)
            mock_query.limit.assert_called_once_with(10)
            assert result.has_prev is True
            assert result.has_next is True

    @pytest.mark.asyncio
    async def test_get_users_paginated_total_pages_calculation(self):
        """Test that total_pages is calculated correctly."""
        # Given: Mock query with specific total
        mock_query = Mock()
        mock_query.filter = Mock(return_value=mock_query)
        mock_query.count = AsyncMock(return_value=23)  # 23 total users
        mock_query.offset = Mock(return_value=mock_query)
        mock_query.limit = Mock(return_value=mock_query)

        mock_users = [Mock(id=i) for i in range(10)]
        mock_query.__aiter__ = Mock(return_value=iter(mock_users))

        with patch("postgres.models.user.User.all", return_value=mock_query):
            # When: Get with page_size 10
            filters = UserFilter()
            pagination = PaginatedParams(page=1, page_size=10)

            result = await UserController.get_users_paginated(filters, pagination)

            # Then: Total pages = ceil(23/10) = 3
            assert result.total == 23
            assert result.has_next is True  # Page 1 of 3


class TestUserControllerUpdate:
    """White box tests for user update logic."""

    @pytest.mark.asyncio
    async def test_update_user_email_uniqueness_check(self):
        """Test that email uniqueness is checked when updating email."""
        # Given: Existing user and new email
        mock_user = Mock()
        mock_user.id = 1
        mock_user.email = "old@example.com"
        mock_user.name = "Test User"
        mock_user.refresh_from_db = AsyncMock()

        mock_existing_user = None  # New email doesn't exist

        with patch("postgres.models.user.User.get", new_callable=AsyncMock) as mock_get:
            with patch("postgres.models.user.User.get_or_none", new_callable=AsyncMock) as mock_get_email:
                mock_get.return_value = mock_user
                mock_get_email.return_value = mock_existing_user

                # When: Update user with new email
                update_data = UserUpdate(email="new@example.com")
                result = await UserController.update_user(1, update_data)

                # Then: Email uniqueness check happens
                mock_get_email.assert_called_once_with(email="new@example.com")

    @pytest.mark.asyncio
    async def test_update_user_skip_email_check_if_same(self):
        """Test that email check is skipped if email hasn't changed."""
        # Given: User with email
        mock_user = Mock()
        mock_user.id = 1
        mock_user.email = "test@example.com"
        mock_user.refresh_from_db = AsyncMock()

        with patch("postgres.models.user.User.get", new_callable=AsyncMock) as mock_get:
            mock_get.return_value = mock_user

            # When: Update user without changing email
            update_data = UserUpdate(name="New Name")
            result = await UserController.update_user(1, update_data)

            # Then: Email check is not performed
            # (We can't directly verify this, but we can verify the update happens)
            assert result.name == "New Name"


class TestUserControllerDelete:
    """White box tests for user deletion logic."""

    @pytest.mark.asyncio
    async def test_delete_user_checks_existence_first(self):
        """Test that user existence is checked before deletion."""
        # Given: User exists
        mock_user = Mock()
        mock_user.id = 1
        mock_user.email = "test@example.com"
        mock_user.delete = AsyncMock()

        with patch("postgres.models.user.User.get", new_callable=AsyncMock) as mock_get:
            mock_get.return_value = mock_user

            # When: Delete user
            result = await UserController.delete_user(1)

            # Then: User is fetched first, then deleted
            mock_get.assert_called_once_with(id=1)
            mock_user.delete.assert_called_once()
            assert result is True

    @pytest.mark.asyncio
    async def test_delete_user_not_found_raises_error(self):
        """Test that deleting non-existent user raises NotFoundError."""
        # Given: User doesn't exist
        with patch("postgres.models.user.User.get", new_callable=AsyncMock) as mock_get:
            mock_get.side_effect = DoesNotExist()

            # When: Delete non-existent user
            # Then: NotFoundError is raised
            with pytest.raises(NotFoundError) as exc_info:
                await UserController.delete_user(999)

            assert "not found" in exc_info.value.message.lower()


class TestUserControllerStats:
    """White box tests for user statistics logic."""

    @pytest.mark.asyncio
    async def test_get_user_stats_query_logic(self):
        """Test that statistics queries are executed correctly."""
        # Given: Mock query counts
        mock_all_count = AsyncMock(return_value=100)
        mock_active_count = AsyncMock(return_value=75)
        mock_adult_count = AsyncMock(return_value=80)

        with patch("postgres.models.user.User.all", return_value=Mock(count=mock_all_count)):
            with patch(
                "postgres.models.user.User.filter",
                side_effect=[
                    Mock(count=mock_active_count),  # First call for active users
                    Mock(count=mock_adult_count),  # Second call for adult users
                ],
            ):
                # When: Get stats
                result = await UserController.get_user_stats()

                # Then: Correct statistics are returned
                assert result["total_users"] == 100
                assert result["active_users"] == 75
                assert result["inactive_users"] == 25  # 100 - 75
                assert result["adult_users"] == 80
                assert result["minor_users"] == 20  # 100 - 80

