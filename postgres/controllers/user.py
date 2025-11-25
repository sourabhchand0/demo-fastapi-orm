"""User controller with business logic for CRUD operations."""

import logging
from typing import List, Optional, Tuple
from math import ceil

from tortoise.exceptions import DoesNotExist, IntegrityError

from ..models.user import User
from ..schemas.user import (
    UserCreate,
    UserUpdate,
    UserResponse,
    UserListResponse,
    UserFilter,
    PaginatedParams,
)
from core.exceptions import NotFoundError, ConflictError, ValidationError


logger = logging.getLogger(__name__)


class UserController:
    """Controller for User business logic."""

    @staticmethod
    async def create_user(user_data: UserCreate) -> UserResponse:
        """Create a new user."""
        try:
            # Check if email already exists
            existing_user = await User.get_or_none(email=user_data.email)
            if existing_user:
                raise ConflictError(
                    message="User with this email already exists",
                    details={"email": user_data.email},
                )

            # Create user
            user = await User.create(**user_data.model_dump())
            logger.info(f"Created user: {user.id} - {user.email}")

            return UserResponse.model_validate(user)

        except IntegrityError as e:
            logger.error(f"Integrity error creating user: {e}")
            raise ConflictError(
                message="Failed to create user due to data conflict",
                details={"error": str(e)},
            )
        except Exception as e:
            logger.error(f"Unexpected error creating user: {e}")
            raise ValidationError(
                message="Failed to create user", details={"error": str(e)}
            )

    @staticmethod
    async def get_user_by_id(user_id: int) -> UserResponse:
        """Get a user by ID."""
        try:
            user = await User.get(id=user_id)
            return UserResponse.model_validate(user)
        except DoesNotExist:
            raise NotFoundError(
                message=f"User with id {user_id} not found",
                details={"user_id": user_id},
            )

    @staticmethod
    async def get_users_paginated(
        filters: UserFilter, pagination: PaginatedParams
    ) -> UserListResponse:
        """Get paginated list of users with optional filters."""
        # Build query
        query = User.all()

        # Apply filters
        if filters.name_contains:
            query = query.filter(name__icontains=filters.name_contains)
        if filters.email_contains:
            query = query.filter(email__icontains=filters.email_contains)
        if filters.age_min is not None:
            query = query.filter(age__gte=filters.age_min)
        if filters.age_max is not None:
            query = query.filter(age__lte=filters.age_max)
        if filters.is_active is not None:
            query = query.filter(is_active=filters.is_active)
        if filters.created_after:
            query = query.filter(created_at__gte=filters.created_after)
        if filters.created_before:
            query = query.filter(created_at__lte=filters.created_before)

        # Get total count
        total = await query.count()

        # Apply pagination
        offset = (pagination.page - 1) * pagination.page_size
        users = await query.offset(offset).limit(pagination.page_size)

        # Convert to response schema
        user_responses = [UserResponse.model_validate(user) for user in users]

        # Calculate pagination metadata
        total_pages = ceil(total / pagination.page_size)
        has_next = pagination.page < total_pages
        has_prev = pagination.page > 1

        return UserListResponse(
            items=user_responses,
            total=total,
            page=pagination.page,
            page_size=pagination.page_size,
            has_next=has_next,
            has_prev=has_prev,
        )

    @staticmethod
    async def update_user(user_id: int, update_data: UserUpdate) -> UserResponse:
        """Update an existing user."""
        try:
            # Get user
            user = await User.get(id=user_id)

            # Check email uniqueness if email is being updated
            if update_data.email and update_data.email != user.email:
                existing_user = await User.get_or_none(email=update_data.email)
                if existing_user:
                    raise ConflictError(
                        message="User with this email already exists",
                        details={"email": update_data.email},
                    )

            # Update user
            update_dict = update_data.model_dump(exclude_unset=True)
            await user.update_from_dict(update_dict).save()

            logger.info(f"Updated user: {user.id} - {user.email}")

            # Refresh from database
            await user.refresh_from_db()

            return UserResponse.model_validate(user)

        except DoesNotExist:
            raise NotFoundError(
                message=f"User with id {user_id} not found",
                details={"user_id": user_id},
            )
        except IntegrityError as e:
            logger.error(f"Integrity error updating user {user_id}: {e}")
            raise ConflictError(
                message="Failed to update user due to data conflict",
                details={"error": str(e)},
            )
        except Exception as e:
            logger.error(f"Unexpected error updating user {user_id}: {e}")
            raise ValidationError(
                message="Failed to update user", details={"error": str(e)}
            )

    @staticmethod
    async def delete_user(user_id: int) -> bool:
        """Delete a user by ID."""
        try:
            # Get user first to check if it exists
            user = await User.get(id=user_id)

            # Delete user
            await user.delete()

            logger.info(f"Deleted user: {user_id} - {user.email}")

            return True

        except DoesNotExist:
            raise NotFoundError(
                message=f"User with id {user_id} not found",
                details={"user_id": user_id},
            )
        except Exception as e:
            logger.error(f"Unexpected error deleting user {user_id}: {e}")
            raise ValidationError(
                message="Failed to delete user", details={"error": str(e)}
            )

    @staticmethod
    async def get_user_stats() -> dict:
        """Get user statistics."""
        try:
            total_users = await User.all().count()
            active_users = await User.filter(is_active=True).count()
            adult_users = await User.filter(age__gte=18).count()

            return {
                "total_users": total_users,
                "active_users": active_users,
                "inactive_users": total_users - active_users,
                "adult_users": adult_users,
                "minor_users": total_users - adult_users,
            }

        except Exception as e:
            logger.error(f"Error getting user stats: {e}")
            raise ValidationError(
                message="Failed to get user statistics", details={"error": str(e)}
            )
