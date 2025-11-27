"""Product model for MySQL using Tortoise ORM."""

from tortoise import fields, models
from tortoise.contrib.pydantic import pydantic_model_creator


class Product(models.Model):
    """Product model with Tortoise ORM."""

    id = fields.IntField(pk=True)
    name = fields.CharField(max_length=200)
    full_name = fields.CharField(max_length=200, null=True)
    description = fields.TextField(null=True)
    price = fields.DecimalField(max_digits=10, decimal_places=2)
    stock_quantity = fields.IntField(default=0)
    category = fields.CharField(max_length=100, null=True)
    is_active = fields.BooleanField(default=True)
    created_at = fields.DatetimeField(auto_now_add=True)
    updated_at = fields.DatetimeField(auto_now=True)

    class Meta:
        """Model metadata."""

        table = "products"
        app = "mysql"
        indexes = [
            ("name",),
            ("category", "is_active"),
        ]

    def __str__(self):
        """String representation."""
        return f"Product(id={self.id}, name='{self.name}', price={self.price})"

    @property
    def is_in_stock(self) -> bool:
        """Check if product is in stock."""
        return self.stock_quantity > 0


class Order(models.Model):
    """Order model with relationships to Product."""

    id = fields.IntField(pk=True)
    customer_name = fields.CharField(max_length=200)
    customer_email = fields.CharField(max_length=255)
    total_amount = fields.DecimalField(max_digits=10, decimal_places=2)
    status = fields.CharField(
        max_length=50, default="pending"
    )  # pending, completed, cancelled
    created_at = fields.DatetimeField(auto_now_add=True)
    updated_at = fields.DatetimeField(auto_now=True)

    # Relationship to OrderItem (one-to-many)
    items: fields.ReverseRelation["OrderItem"]

    class Meta:
        """Model metadata."""

        table = "orders"
        app = "mysql"
        indexes = [
            ("customer_email",),
            ("status", "created_at"),
        ]

    def __str__(self):
        """String representation."""
        return f"Order(id={self.id}, customer='{self.customer_name}', total={self.total_amount})"


class OrderItem(models.Model):
    """OrderItem model linking Orders to Products."""

    id = fields.IntField(pk=True)
    order = fields.ForeignKeyField("mysql.Order", related_name="items")
    product = fields.ForeignKeyField("mysql.Product", related_name="order_items")
    quantity = fields.IntField()
    unit_price = fields.DecimalField(max_digits=10, decimal_places=2)
    subtotal = fields.DecimalField(max_digits=10, decimal_places=2)

    class Meta:
        """Model metadata."""

        table = "order_items"
        app = "mysql"
        indexes = [
            ("order_id",),
            ("product_id",),
        ]

    def __str__(self):
        """String representation."""
        return f"OrderItem(id={self.id}, order={self.order_id}, product={self.product_id}, qty={self.quantity})"


# Pydantic models for API serialization (disabled due to Pydantic v2 compatibility issues)
# Product_Pydantic = pydantic_model_creator(Product, name="Product")
# ProductIn_Pydantic = pydantic_model_creator(
#     Product, name="ProductIn", exclude_readonly=True
# )
# ProductOut_Pydantic = pydantic_model_creator(Product, name="ProductOut")

# Order_Pydantic = pydantic_model_creator(Order, name="Order")
# OrderIn_Pydantic = pydantic_model_creator(Order, name="OrderIn", exclude_readonly=True)
# OrderOut_Pydantic = pydantic_model_creator(Order, name="OrderOut")

# OrderItem_Pydantic = pydantic_model_creator(OrderItem, name="OrderItem")
# OrderItemIn_Pydantic = pydantic_model_creator(
#     OrderItem, name="OrderItemIn", exclude_readonly=True
# )
# OrderItemOut_Pydantic = pydantic_model_creator(OrderItem, name="OrderItemOut")
