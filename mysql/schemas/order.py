"""Pydantic schemas for Order API endpoints."""

from typing import Optional, List
from pydantic import BaseModel, EmailStr, Field
from decimal import Decimal
from datetime import datetime

from .product import ProductResponse


class OrderItemCreate(BaseModel):
    """Schema for creating an order item."""

    product_id: int = Field(..., gt=0)
    quantity: int = Field(..., gt=0)
    unit_price: Decimal = Field(..., gt=0, decimal_places=2)


class OrderItemResponse(BaseModel):
    """Schema for order item response."""

    id: int
    product_id: int
    product: Optional[ProductResponse] = None
    quantity: int
    unit_price: Decimal
    subtotal: Decimal

    class Config:
        from_attributes = True
        json_encoders = {Decimal: lambda v: float(v)}


class OrderBase(BaseModel):
    """Base schema for Order."""

    customer_name: str = Field(..., min_length=1, max_length=200)
    customer_email: EmailStr
    status: str = Field("pending", pattern="^(pending|completed|cancelled)$")


class OrderCreate(OrderBase):
    """Schema for creating a new order."""

    items: List[OrderItemCreate] = Field(..., min_items=1)


class OrderUpdate(BaseModel):
    """Schema for updating an order."""

    customer_name: Optional[str] = Field(None, min_length=1, max_length=200)
    customer_email: Optional[EmailStr] = None
    status: Optional[str] = Field(None, pattern="^(pending|completed|cancelled)$")


class OrderResponse(OrderBase):
    """Schema for Order API responses."""

    id: int
    total_amount: Decimal
    items: List[OrderItemResponse] = []
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
        json_encoders = {datetime: lambda v: v.isoformat(), Decimal: lambda v: float(v)}


class OrderListResponse(BaseModel):
    """Schema for paginated order list responses."""

    items: list[OrderResponse]
    total: int
    page: int
    page_size: int
    has_next: bool
    has_prev: bool
