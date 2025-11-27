"""Product controller with business logic for CRUD operations."""

import logging
from typing import List
from math import ceil
from decimal import Decimal

from tortoise.exceptions import DoesNotExist, IntegrityError
from tortoise.transactions import in_transaction

from ..models.product import Product
from ..schemas.product import (
    ProductCreate,
    ProductUpdate,
    ProductResponse,
    ProductListResponse,
)
from core.exceptions import NotFoundError, ConflictError, ValidationError


logger = logging.getLogger(__name__)


class ProductController:
    """Controller for Product business logic."""

    @staticmethod
    async def create_product(product_data: ProductCreate) -> ProductResponse:
        """Create a new product."""
        try:
            product = await Product.create(**product_data.dict())
            logger.info(f"Created product: {product.id} - {product.name}")
            return ProductResponse.from_orm(product)
        except IntegrityError as e:
            logger.error(f"Integrity error creating product: {e}")
            raise ConflictError(
                message="Failed to create product due to data conflict",
                details={"error": str(e)},
            )
        except Exception as e:
            logger.error(f"Unexpected error creating product: {e}")
            raise ValidationError(
                message="Failed to create product", details={"error": str(e)}
            )

    @staticmethod
    async def get_product_by_id(product_id: int) -> ProductResponse:
        """Get a product by ID."""
        try:
            product = await Product.get(id=product_id)
            return ProductResponse.from_orm(product)
        except DoesNotExist:
            raise NotFoundError(
                message=f"Product with id {product_id} not found",
                details={"product_id": product_id},
            )

    @staticmethod
    async def get_products_paginated(
        page: int = 1, page_size: int = 10, category: str = None, is_active: bool = None
    ) -> ProductListResponse:
        """Get paginated list of products."""
        query = Product.all()

        if category:
            query = query.filter(category=category)
        if is_active is not None:
            query = query.filter(is_active=is_active)

        total = await query.count()
        offset = (page - 1) * page_size
        products = await query.offset(offset).limit(page_size)

        product_responses = [ProductResponse.from_orm(p) for p in products]
        total_pages = ceil(total / page_size)

        return ProductListResponse(
            items=product_responses,
            total=total,
            page=page,
            page_size=page_size,
            has_next=page < total_pages,
            has_prev=page > 1,
        )

    @staticmethod
    async def update_product(
        product_id: int, update_data: ProductUpdate
    ) -> ProductResponse:
        """Update an existing product."""
        try:
            product = await Product.get(id=product_id)
            update_dict = update_data.dict(exclude_unset=True)
            await product.update_from_dict(update_dict).save()
            await product.refresh_from_db()
            logger.info(f"Updated product: {product.id}")
            return ProductResponse.from_orm(product)
        except DoesNotExist:
            raise NotFoundError(
                message=f"Product with id {product_id} not found",
                details={"product_id": product_id},
            )
        except Exception as e:
            logger.error(f"Error updating product {product_id}: {e}")
            raise ValidationError(
                message="Failed to update product", details={"error": str(e)}
            )

    @staticmethod
    async def delete_product(product_id: int) -> bool:
        """Delete a product by ID."""
        try:
            product = await Product.get(id=product_id)
            await product.delete()
            logger.info(f"Deleted product: {product_id}")
            return True
        except DoesNotExist:
            raise NotFoundError(
                message=f"Product with id {product_id} not found",
                details={"product_id": product_id},
            )
