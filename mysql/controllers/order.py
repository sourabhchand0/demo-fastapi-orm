"""Order controller with transaction management."""

import logging
from typing import List
from math import ceil
from decimal import Decimal

from tortoise.exceptions import DoesNotExist
from tortoise.transactions import in_transaction

from ..models.product import Product, Order, OrderItem
from ..schemas.order import (
    OrderCreate,
    OrderUpdate,
    OrderResponse,
    OrderListResponse,
    OrderItemCreate,
)
from core.exceptions import NotFoundError, ValidationError


logger = logging.getLogger(__name__)


class OrderController:
    """Controller for Order business logic with transaction support."""

    @staticmethod
    async def create_order(order_data: OrderCreate) -> OrderResponse:
        """Create a new order with items (transactional)."""
        from tortoise import connections

        mysql_conn = connections.get("mysql")

        try:
            # Calculate total and validate products
            total_amount = Decimal("0.00")
            order_items_data = []

            for item_data in order_data.items:
                # Get product using MySQL connection
                product = await Product.get(id=item_data.product_id).using_db(
                    mysql_conn
                )
                if not product.is_active:
                    raise ValidationError(
                        message=f"Product {product.id} is not active",
                        details={"product_id": product.id},
                    )
                if product.stock_quantity < item_data.quantity:
                    raise ValidationError(
                        message=f"Insufficient stock for product {product.id}",
                        details={
                            "product_id": product.id,
                            "available": product.stock_quantity,
                            "requested": item_data.quantity,
                        },
                    )

                # Calculate subtotal
                subtotal = Decimal(str(item_data.unit_price)) * item_data.quantity
                total_amount += subtotal

                order_items_data.append(
                    {
                        "product": product,
                        "quantity": item_data.quantity,
                        "unit_price": item_data.unit_price,
                        "subtotal": subtotal,
                    }
                )

            # Create order
            order = await Order.create(
                customer_name=order_data.customer_name,
                customer_email=order_data.customer_email,
                total_amount=total_amount,
                status=order_data.status,
                using_db=mysql_conn,
            )

            # Create order items and update stock
            for item_data in order_items_data:
                await OrderItem.create(
                    order=order,
                    product=item_data["product"],
                    quantity=item_data["quantity"],
                    unit_price=item_data["unit_price"],
                    subtotal=item_data["subtotal"],
                    using_db=mysql_conn,
                )

                # Update product stock
                item_data["product"].stock_quantity -= item_data["quantity"]
                await item_data["product"].save(using_db=mysql_conn)

            logger.info(f"Created order: {order.id} with {len(order_items_data)} items")
            await order.fetch_related("items", "items__product")
            return OrderResponse.from_orm(order)

        except DoesNotExist as e:
            raise NotFoundError(message="Product not found", details={"error": str(e)})
        except Exception as e:
            logger.error(f"Error creating order: {e}")
            raise ValidationError(
                message="Failed to create order", details={"error": str(e)}
            )

    @staticmethod
    async def get_order_by_id(order_id: int) -> OrderResponse:
        """Get an order by ID with items."""
        from tortoise import connections

        mysql_conn = connections.get("mysql")

        try:
            order = (
                await Order.get(id=order_id)
                .using_db(mysql_conn)
                .prefetch_related("items", "items__product")
            )
            return OrderResponse.from_orm(order)
        except DoesNotExist:
            raise NotFoundError(
                message=f"Order with id {order_id} not found",
                details={"order_id": order_id},
            )

    @staticmethod
    async def get_orders_paginated(
        page: int = 1, page_size: int = 10, status: str = None
    ) -> OrderListResponse:
        """Get paginated list of orders."""
        from tortoise import connections

        mysql_conn = connections.get("mysql")

        query = Order.all().using_db(mysql_conn)

        if status:
            query = query.filter(status=status)

        total = await query.count()
        offset = (page - 1) * page_size
        orders = (
            await query.offset(offset)
            .limit(page_size)
            .prefetch_related("items", "items__product")
        )

        order_responses = [OrderResponse.from_orm(o) for o in orders]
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
    async def update_order(order_id: int, update_data: OrderUpdate) -> OrderResponse:
        """Update an existing order."""
        from tortoise import connections

        mysql_conn = connections.get("mysql")

        try:
            order = await Order.get(id=order_id).using_db(mysql_conn)
            update_dict = update_data.model_dump(exclude_unset=True)
            await order.update_from_dict(update_dict).save(using_db=mysql_conn)
            await order.fetch_related("items", "items__product")
            logger.info(f"Updated order: {order.id}")
            return OrderResponse.from_orm(order)
        except DoesNotExist:
            raise NotFoundError(
                message=f"Order with id {order_id} not found",
                details={"order_id": order_id},
            )
        except Exception as e:
            logger.error(f"Error updating order {order_id}: {e}")
            raise ValidationError(
                message="Failed to update order", details={"error": str(e)}
            )
