"""User model for PostgreSQL using Tortoise ORM."""

from tortoise import fields, models
from tortoise.contrib.pydantic import pydantic_model_creator


class User(models.Model):
    """User model with Tortoise ORM."""

    id = fields.IntField(pk=True)
    name = fields.CharField(max_length=100)
    email = fields.CharField(max_length=255, unique=True)
    age = fields.IntField(null=True)
    is_active = fields.BooleanField(default=True)
    created_at = fields.DatetimeField(auto_now_add=True)
    updated_at = fields.DatetimeField(auto_now=True)

    class Meta:
        """Model metadata."""

        table = "users"
        app = "postgres"
        indexes = [
            ("email",),  # Single column index
            ("is_active", "created_at"),  # Composite index
        ]

    def __str__(self):
        """String representation."""
        return f"User(id={self.id}, name='{self.name}', email='{self.email}')"

    @property
    def is_adult(self) -> bool:
        """Check if user is an adult."""
        return self.age is not None and self.age >= 18


# Pydantic models for API serialization (disabled due to Pydantic v2 compatibility issues)
# User_Pydantic = pydantic_model_creator(User, name="User")
# UserIn_Pydantic = pydantic_model_creator(User, name="UserIn", exclude_readonly=True)
# UserOut_Pydantic = pydantic_model_creator(
#     User, name="UserOut", exclude=("password",) if hasattr(User, "password") else ()
# )
