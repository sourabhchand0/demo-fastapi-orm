"""Order service using raw SQL queries instead of ORM."""

import logging
from typing import Optional
from math import ceil
from decimal import Decimal

from tortoise import connections
from ..schemas.order import OrderResponse, OrderListResponse

logger = logging.getLogger(__name__)


class OrderSQLService:
    """Service for order operations using raw SQL queries."""

    @staticmethod
    async def get_orders_paginated(
        page: int = 1, page_size: int = 10, status: Optional[str] = None
    ) -> OrderListResponse:
        """Get paginated list of orders using raw SQL."""
        conn = connections.get("mysql")

        # Build WHERE clause
        where_clause = ""
        params = []

        if status:
            where_clause = " WHERE status = %s"
            params.append(status)

        # Get total count using raw SQL
        count_query = f"SELECT COUNT(*) as total FROM orders{where_clause}"
        count_result = await conn.execute_query_dict(count_query, params)
        total = count_result[0]["total"] if count_result else 0

        # Get paginated orders using raw SQL
        offset = (page - 1) * page_size
        orders_query = f"""
            SELECT id, customer_name, customer_email, total_amount, status, created_at, updated_at
            FROM orders{where_clause}
            ORDER BY id DESC
            LIMIT %s OFFSET %s
        """
        params.extend([page_size, offset])
        orders_rows = await conn.execute_query_dict(orders_query, params)

        # Get order items for each order using raw SQL JOIN
        order_responses = []
        for order_row in orders_rows:
            order_id = order_row["id"]

            # Get order items with product details using JOIN
            items_query = """
                SELECT 
                    oi.id, oi.order_id, oi.product_id, oi.quantity, oi.unit_price, oi.subtotal,
                    p.name as product_name, p.description as product_description, p.price as product_price,
                    p.stock_quantity as product_stock_quantity, p.category as product_category,
                    p.is_active as product_is_active, p.created_at as product_created_at,
                    p.updated_at as product_updated_at
                FROM order_items oi
                INNER JOIN products p ON oi.product_id = p.id
                WHERE oi.order_id = %s
            """
            items_rows = await conn.execute_query_dict(items_query, [order_id])

            # Build order items
            items = []
            for item_row in items_rows:
                items.append(
                    {
                        "id": item_row["id"],
                        "product_id": item_row["product_id"],
                        "product": {
                            "id": item_row["product_id"],
                            "name": item_row["product_name"],
                            "description": item_row["product_description"],
                            "price": Decimal(str(item_row["product_price"])),
                            "stock_quantity": item_row["product_stock_quantity"],
                            "category": item_row["product_category"],
                            "is_active": bool(item_row["product_is_active"]),
                            "created_at": item_row["product_created_at"],
                            "updated_at": item_row["product_updated_at"],
                        },
                        "quantity": item_row["quantity"],
                        "unit_price": Decimal(str(item_row["unit_price"])),
                        "subtotal": Decimal(str(item_row["subtotal"])),
                    }
                )

            order_responses.append(
                OrderResponse(
                    id=order_row["id"],
                    customer_name=order_row["customer_name"],
                    customer_email=order_row["customer_email"],
                    total_amount=Decimal(str(order_row["total_amount"])),
                    status=order_row["status"],
                    items=items,
                    created_at=order_row["created_at"],
                    updated_at=order_row["updated_at"],
                )
            )

        total_pages = ceil(total / page_size)

        return OrderListResponse(
            items=order_responses,
            total=total,
            page=page,
            page_size=page_size,
            has_next=page < total_pages,
            has_prev=page > 1,
        )

    @staticmethod
    async def get_order_by_id(order_id: int) -> OrderResponse:
        """Get an order by ID using raw SQL."""
        conn = connections.get("mysql")

        # Get order using raw SQL
        order_query = """
            SELECT id, customer_name, customer_email, total_amount, status, created_at, updated_at
            FROM orders
            WHERE id = %s
        """
        order_results = await conn.execute_query_dict(order_query, [order_id])

        if not order_results:
            from core.exceptions import NotFoundError

            raise NotFoundError(
                message=f"Order with id {order_id} not found",
                details={"order_id": order_id},
            )

        order_row = order_results[0]

        # Get order items with product details using JOIN
        items_query = """
            SELECT 
                oi.id, oi.order_id, oi.product_id, oi.quantity, oi.unit_price, oi.subtotal,
                p.name as product_name, p.description as product_description, p.price as product_price,
                p.stock_quantity as product_stock_quantity, p.category as product_category,
                p.is_active as product_is_active, p.created_at as product_created_at,
                p.updated_at as product_updated_at
            FROM order_items oi
            INNER JOIN products p ON oi.product_id = p.id
            WHERE oi.order_id = %s
        """
        items_rows = await conn.execute_query_dict(items_query, [order_id])

        # Build order items
        items = []
        for item_row in items_rows:
            items.append(
                {
                    "id": item_row["id"],
                    "product_id": item_row["product_id"],
                    "product": {
                        "id": item_row["product_id"],
                        "name": item_row["product_name"],
                        "description": item_row["product_description"],
                        "price": Decimal(str(item_row["product_price"])),
                        "stock_quantity": item_row["product_stock_quantity"],
                        "category": item_row["product_category"],
                        "is_active": bool(item_row["product_is_active"]),
                        "created_at": item_row["product_created_at"],
                        "updated_at": item_row["product_updated_at"],
                    },
                    "quantity": item_row["quantity"],
                    "unit_price": Decimal(str(item_row["unit_price"])),
                    "subtotal": Decimal(str(item_row["subtotal"])),
                }
            )

        return OrderResponse(
            id=order_row["id"],
            customer_name=order_row["customer_name"],
            customer_email=order_row["customer_email"],
            total_amount=Decimal(str(order_row["total_amount"])),
            status=order_row["status"],
            items=items,
            created_at=order_row["created_at"],
            updated_at=order_row["updated_at"],
        )
