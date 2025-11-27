"""User API router endpoints."""

import logging
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from fastapi.responses import JSONResponse

from ..controllers.user import UserController
from ..schemas.user import (
    UserCreate,
    UserUpdate,
    UserResponse,
    UserListResponse,
    UserFilter,
    PaginatedParams,
)
from core.dependencies import get_database_status


logger = logging.getLogger(__name__)

# Create router
router = APIRouter(
    prefix="/postgres/users",
    tags=["PostgreSQL Users"],
    dependencies=[Depends(get_database_status)],
)


@router.post(
    "/",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create User",
    description="Create a new user in PostgreSQL database",
)
async def create_user(user_data: UserCreate) -> UserResponse:
    """Create a new user."""
    try:
        return await UserController.create_user(user_data)
    except Exception as e:
        logger.error(f"Error creating user: {e}")
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.get(
    "/",
    response_model=UserListResponse,
    summary="List Users",
    description="Get paginated list of users with optional filters",
)
async def get_users(
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(10, ge=1, le=100, description="Items per page"),
    name_contains: Optional[str] = Query(None, description="Filter by name containing"),
    email_contains: Optional[str] = Query(
        None, description="Filter by email containing"
    ),
    age_min: Optional[int] = Query(None, ge=0, description="Minimum age"),
    age_max: Optional[int] = Query(None, le=150, description="Maximum age"),
    is_active: Optional[bool] = Query(None, description="Filter by active status"),
) -> UserListResponse:
    """Get paginated list of users with filters."""
    try:
        filters = UserFilter(
            name_contains=name_contains,
            email_contains=email_contains,
            age_min=age_min,
            age_max=age_max,
            is_active=is_active,
        )
        pagination = PaginatedParams(page=page, page_size=page_size)

        return await UserController.get_users_paginated(filters, pagination)
    except Exception as e:
        logger.error(f"Error getting users: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve users",
        )


@router.get(
    "/{user_id}",
    response_model=UserResponse,
    summary="Get User",
    description="Get a specific user by ID",
)
async def get_user(user_id: int) -> UserResponse:
    """Get a user by ID."""
    try:
        return await UserController.get_user_by_id(user_id)
    except Exception as e:
        logger.error(f"Error getting user {user_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User with id {user_id} not found",
        )


@router.put(
    "/{user_id}",
    response_model=UserResponse,
    summary="Update User",
    description="Update an existing user",
)
async def update_user(user_id: int, user_data: UserUpdate) -> UserResponse:
    """Update a user by ID."""
    try:
        return await UserController.update_user(user_id, user_data)
    except Exception as e:
        logger.error(f"Error updating user {user_id}: {e}")
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.delete(
    "/{user_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete User",
    description="Delete a user by ID",
)
async def delete_user(user_id: int):
    """Delete a user by ID."""
    try:
        await UserController.delete_user(user_id)
        return JSONResponse(status_code=status.HTTP_204_NO_CONTENT, content=None)
    except Exception as e:
        logger.error(f"Error deleting user {user_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User with id {user_id} not found",
        )


@router.get(
    "/stats/", summary="User Statistics", description="Get user statistics and metrics"
)
async def get_user_stats():
    """Get user statistics."""
    try:
        return await UserController.get_user_stats()
    except Exception as e:
        logger.error(f"Error getting user stats: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get user statistics",
        )
