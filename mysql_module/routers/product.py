"""Product API router endpoints."""

import logging
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status

from ..controllers.product import ProductController
from ..services.product_sql import ProductSQLService
from ..schemas.product import (
    ProductCreate,
    ProductUpdate,
    ProductResponse,
    ProductListResponse,
)
from core.dependencies import get_database_status


logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/mysql/products",
    tags=["MySQL Products"],
    dependencies=[Depends(get_database_status)],
)


@router.post("/", response_model=ProductResponse, status_code=status.HTTP_201_CREATED)
async def create_product(product_data: ProductCreate) -> ProductResponse:
    """Create a new product."""
    try:
        return await ProductController.create_product(product_data)
    except Exception as e:
        logger.error(f"Error creating product: {e}")
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.get("/", response_model=ProductListResponse)
async def get_products(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    category: Optional[str] = None,
    is_active: Optional[bool] = None,
) -> ProductListResponse:
    """Get paginated list of products."""
    return await ProductController.get_products_paginated(
        page, page_size, category, is_active
    )


@router.get("/{product_id}", response_model=ProductResponse)
async def get_product(product_id: int) -> ProductResponse:
    """Get a product by ID."""
    try:
        return await ProductController.get_product_by_id(product_id)
    except Exception as e:
        logger.error(f"Error getting product {product_id}: {e}")
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))


@router.put("/{product_id}", response_model=ProductResponse)
async def update_product(
    product_id: int, product_data: ProductUpdate
) -> ProductResponse:
    """Update a product."""
    try:
        return await ProductController.update_product(product_id, product_data)
    except Exception as e:
        logger.error(f"Error updating product {product_id}: {e}")
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.delete("/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_product(product_id: int):
    """Delete a product."""
    try:
        await ProductController.delete_product(product_id)
    except Exception as e:
        logger.error(f"Error deleting product {product_id}: {e}")
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))


# Raw SQL Query Endpoints (demonstrating raw SQL instead of ORM)
@router.get("/sql/", response_model=ProductListResponse)
async def get_products_sql(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    category: Optional[str] = None,
    is_active: Optional[bool] = None,
) -> ProductListResponse:
    """
    Get paginated list of products using raw SQL queries.

    This endpoint demonstrates using raw SQL queries instead of ORM methods.
    Compare with GET /mysql/products/ which uses Tortoise ORM.
    """
    try:
        return await ProductSQLService.get_products_paginated(
            page, page_size, category, is_active
        )
    except Exception as e:
        logger.error(f"Error getting products with SQL: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e)
        )


@router.get("/sql/{product_id}", response_model=ProductResponse)
async def get_product_sql(product_id: int) -> ProductResponse:
    """
    Get a product by ID using raw SQL queries.

    This endpoint demonstrates using raw SQL queries instead of ORM methods.
    Compare with GET /mysql/products/{product_id} which uses Tortoise ORM.
    """
    try:
        return await ProductSQLService.get_product_by_id(product_id)
    except Exception as e:
        logger.error(f"Error getting product {product_id} with SQL: {e}")
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
