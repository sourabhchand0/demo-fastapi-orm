"""Order API router endpoints."""

import logging
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status

from ..controllers.order import OrderController
from ..services.order_sql import OrderSQLService
from ..schemas.order import OrderCreate, OrderUpdate, OrderResponse, OrderListResponse
from core.dependencies import get_database_status


logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/mysql/orders",
    tags=["MySQL Orders"],
    dependencies=[Depends(get_database_status)],
)


@router.post("/", response_model=OrderResponse, status_code=status.HTTP_201_CREATED)
async def create_order(order_data: OrderCreate) -> OrderResponse:
    """Create a new order with items (transactional)."""
    try:
        return await OrderController.create_order(order_data)
    except Exception as e:
        logger.error(f"Error creating order: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Failed to create order: {str(e)}",
        )


@router.get("/", response_model=OrderListResponse)
async def get_orders(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    status: Optional[str] = Query(None, regex="^(pending|completed|cancelled)$"),
) -> OrderListResponse:
    """Get paginated list of orders."""
    return await OrderController.get_orders_paginated(page, page_size, status)


@router.get("/{order_id}", response_model=OrderResponse)
async def get_order(order_id: int) -> OrderResponse:
    """Get an order by ID."""
    try:
        return await OrderController.get_order_by_id(order_id)
    except Exception as e:
        logger.error(f"Error getting order {order_id}: {e}")
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))


@router.put("/{order_id}", response_model=OrderResponse)
async def update_order(order_id: int, order_data: OrderUpdate) -> OrderResponse:
    """Update an order."""
    try:
        return await OrderController.update_order(order_id, order_data)
    except Exception as e:
        logger.error(f"Error updating order {order_id}: {e}")
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


# Raw SQL Query Endpoints (demonstrating raw SQL instead of ORM)
@router.get("/sql/", response_model=OrderListResponse)
async def get_orders_sql(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    status: Optional[str] = Query(None, regex="^(pending|completed|cancelled)$"),
) -> OrderListResponse:
    """
    Get paginated list of orders using raw SQL queries with JOINs.

    This endpoint demonstrates using raw SQL queries with JOINs instead of ORM methods.
    Compare with GET /mysql/orders/ which uses Tortoise ORM with prefetch_related.
    """
    try:
        return await OrderSQLService.get_orders_paginated(page, page_size, status)
    except Exception as e:
        logger.error(f"Error getting orders with SQL: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e)
        )


@router.get("/sql/{order_id}", response_model=OrderResponse)
async def get_order_sql(order_id: int) -> OrderResponse:
    """
    Get an order by ID using raw SQL queries with JOINs.

    This endpoint demonstrates using raw SQL queries with JOINs instead of ORM methods.
    Compare with GET /mysql/orders/{order_id} which uses Tortoise ORM with prefetch_related.
    """
    try:
        return await OrderSQLService.get_order_by_id(order_id)
    except Exception as e:
        logger.error(f"Error getting order {order_id} with SQL: {e}")
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
