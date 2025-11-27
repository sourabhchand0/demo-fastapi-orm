"""Pydantic schemas for User API endpoints."""

from typing import Optional
from pydantic import BaseModel, EmailStr, Field, validator
from datetime import datetime


class UserBase(BaseModel):
    """Base schema for User with common fields."""

    name: str = Field(..., min_length=1, max_length=100, description="User's full name")
    email: EmailStr = Field(..., description="User's email address")
    age: Optional[int] = Field(None, ge=0, le=150, description="User's age in years")
    is_active: bool = Field(True, description="Whether the user account is active")


class UserCreate(UserBase):
    """Schema for creating a new user."""

    pass

    @validator("name")
    def name_must_not_be_empty(cls, v):
        """Validate name is not empty after stripping whitespace."""
        if not v or not v.strip():
            raise ValueError("Name cannot be empty")
        return v.strip()

    @validator("age")
    def age_must_be_reasonable(cls, v):
        """Validate age is reasonable for a user."""
        if v is not None and v < 13:
            raise ValueError("Users must be at least 13 years old")
        return v


class UserUpdate(BaseModel):
    """Schema for updating an existing user."""

    name: Optional[str] = Field(None, min_length=1, max_length=100)
    email: Optional[EmailStr] = None
    age: Optional[int] = Field(None, ge=0, le=150)
    is_active: Optional[bool] = None

    @validator("name")
    def name_must_not_be_empty_if_provided(cls, v):
        """Validate name is not empty if provided."""
        if v is not None and (not v or not v.strip()):
            raise ValueError("Name cannot be empty")
        return v.strip() if v else v

    @validator("age")
    def age_must_be_reasonable_if_provided(cls, v):
        """Validate age is reasonable if provided."""
        if v is not None and v < 13:
            raise ValueError("Users must be at least 13 years old")
        return v


class UserResponse(UserBase):
    """Schema for User API responses."""

    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        """Pydantic configuration."""

        from_attributes = True
        json_encoders = {datetime: lambda v: v.isoformat()}


class UserListResponse(BaseModel):
    """Schema for paginated user list responses."""

    items: list[UserResponse]
    total: int
    page: int
    page_size: int
    has_next: bool
    has_prev: bool

    class Config:
        """Pydantic configuration."""

        json_encoders = {datetime: lambda v: v.isoformat()}


class UserFilter(BaseModel):
    """Schema for filtering users in list endpoints."""

    name_contains: Optional[str] = None
    email_contains: Optional[str] = None
    age_min: Optional[int] = Field(None, ge=0)
    age_max: Optional[int] = Field(None, le=150)
    is_active: Optional[bool] = None
    created_after: Optional[datetime] = None
    created_before: Optional[datetime] = None


class PaginatedParams(BaseModel):
    """Schema for pagination parameters."""

    page: int = Field(1, ge=1, description="Page number (1-based)")
    page_size: int = Field(10, ge=1, le=100, description="Number of items per page")
