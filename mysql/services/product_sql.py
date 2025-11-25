"""Product service using raw SQL queries instead of ORM."""

import logging
from typing import List, Optional
from math import ceil
from decimal import Decimal

from tortoise import connections
from ..schemas.product import ProductResponse, ProductListResponse

logger = logging.getLogger(__name__)


class ProductSQLService:
    """Service for product operations using raw SQL queries."""

    @staticmethod
    async def get_products_paginated(
        page: int = 1,
        page_size: int = 10,
        category: Optional[str] = None,
        is_active: Optional[bool] = None,
    ) -> ProductListResponse:
        """Get paginated list of products using raw SQL."""
        conn = connections.get("mysql")

        # Build WHERE clause dynamically
        where_conditions = []
        params = []

        if category:
            where_conditions.append("category = %s")
            params.append(category)
        if is_active is not None:
            where_conditions.append("is_active = %s")
            params.append(1 if is_active else 0)

        where_clause = (
            " WHERE " + " AND ".join(where_conditions) if where_conditions else ""
        )

        # Get total count using raw SQL
        count_query = f"SELECT COUNT(*) as total FROM products{where_clause}"
        count_result = await conn.execute_query_dict(count_query, params)
        total = count_result[0]["total"] if count_result else 0

        # Get paginated results using raw SQL
        offset = (page - 1) * page_size
        select_query = f"""
            SELECT id, name, description, price, stock_quantity, category, is_active, created_at, updated_at
            FROM products{where_clause}
            ORDER BY id DESC
            LIMIT %s OFFSET %s
        """
        params.extend([page_size, offset])

        results = await conn.execute_query_dict(select_query, params)

        # Convert to ProductResponse objects
        product_responses = []
        for row in results:
            product_responses.append(
                ProductResponse(
                    id=row["id"],
                    name=row["name"],
                    description=row["description"],
                    price=Decimal(str(row["price"])),
                    stock_quantity=row["stock_quantity"],
                    category=row["category"],
                    is_active=bool(row["is_active"]),
                    created_at=row["created_at"],
                    updated_at=row["updated_at"],
                )
            )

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
    async def get_product_by_id(product_id: int) -> ProductResponse:
        """Get a product by ID using raw SQL."""
        conn = connections.get("mysql")

        query = """
            SELECT id, name, description, price, stock_quantity, category, is_active, created_at, updated_at
            FROM products
            WHERE id = %s
        """

        results = await conn.execute_query_dict(query, [product_id])

        if not results:
            from core.exceptions import NotFoundError

            raise NotFoundError(
                message=f"Product with id {product_id} not found",
                details={"product_id": product_id},
            )

        row = results[0]
        return ProductResponse(
            id=row["id"],
            name=row["name"],
            description=row["description"],
            price=Decimal(str(row["price"])),
            stock_quantity=row["stock_quantity"],
            category=row["category"],
            is_active=bool(row["is_active"]),
            created_at=row["created_at"],
            updated_at=row["updated_at"],
        )
