"""Application configuration management."""

from __future__ import annotations

import logging
import os
import secrets
from typing import Optional, List, Dict


logger = logging.getLogger(__name__)

try:
    # Try Pydantic v2
    from pydantic_settings import BaseSettings
    from pydantic import field_validator, Field

    PYDANTIC_V2 = True
except ImportError:
    # Fall back to Pydantic v1
    from pydantic import BaseSettings, validator, Field

    PYDANTIC_V2 = False


class Settings(BaseSettings):
    """Application settings with Pydantic validation."""

    # Application settings
    debug: bool = False
    secret_key: str = ""
    api_v1_prefix: str = "/api/v1"

    # Database URLs - explicit type annotations for Pydantic v1
    postgres_url: Optional[str] = None
    mysql_url: Optional[str] = None
    redis_url: Optional[str] = None
    mongodb_url: Optional[str] = None
    elasticsearch_url: Optional[str] = Field(
        default="http://localhost:9200", description="Elasticsearch connection URL"
    )

    # Optional external services
    flagsmith_environment_key: Optional[str] = None
    consul_url: Optional[str] = None

    # Monitoring and logging
    sentry_dsn: Optional[str] = None
    prometheus_port: int = 9090
    log_level: str = "INFO"
    log_format: str = "json"

    class Config:
        """Pydantic configuration."""

        # Disable .env file reading to avoid permission issues
        env_file = None
        case_sensitive = False

    if PYDANTIC_V2:

        @field_validator("secret_key", mode="before")
        @classmethod
        def validate_secret_key(cls, v):
            """Validate and generate secret key if not provided."""
            if not v:
                if os.getenv("SECRET_KEY"):
                    return os.getenv("SECRET_KEY")
                # Generate a random secret key for development
                return secrets.token_urlsafe(32)
            return v

    else:

        @validator("secret_key", pre=True, always=True)
        @classmethod
        def validate_secret_key(cls, v):
            """Validate and generate secret key if not provided."""
            if not v:
                if os.getenv("SECRET_KEY"):
                    return os.getenv("SECRET_KEY")
                # Generate a random secret key for development
                return secrets.token_urlsafe(32)
            return v

    @property
    def database_urls(self) -> Dict[str, Optional[str]]:
        """Get all configured database URLs."""
        return {
            "postgres": self.postgres_url,
            "mysql": self.mysql_url,
            "redis": self.redis_url,
            "mongodb": self.mongodb_url,
            "elasticsearch": self.elasticsearch_url,
        }

    @property
    def enabled_databases(self) -> List[str]:
        """Get list of enabled databases based on configured URLs."""
        return [db for db, url in self.database_urls.items() if url is not None]


# Global settings instance
try:
    settings = Settings()
    logger.info("Settings loaded successfully")
except Exception as e:
    logger.warning(f"Failed to load settings: {e}. Using default values.")
    # Create minimal settings for basic functionality
    settings = Settings(
        debug=True,
        secret_key="default-secret-key-change-in-production",
        api_v1_prefix="/api/v1",
        postgres_url="postgresql://wi_orm:wi_orm_password@localhost:5432/wi_orm_demo",
        mysql_url="mysql://wi_orm:wi_orm_password@localhost:3306/wi_orm_demo",
        redis_url="redis://localhost:6379",
        mongodb_url="mongodb://localhost:27017/wi_orm_demo",
        elasticsearch_url="http://localhost:9200",
    )


# Tortoise ORM configuration for Aerich migrations
# This is used by aerich to understand the database structure

# Tortoise ORM configuration for Aerich migrations
# This is used by aerich to understand the database structure

TORTOISE_ORM = {
    "connections": {
        # Primary DB (MySQL) – also used as "default" connection
        "default": settings.mysql_url
        or "mysql://wi_orm:wi_orm_password@localhost:3306/wi_orm_demo",

        # Secondary DB (Postgres)
        "postgres": settings.postgres_url
        or "postgresql://wi_orm:wi_orm_password@localhost:5432/wi_orm_demo",
        "mongodb": settings.mongodb_url
        or "mongodb://localhost:27017/wi_orm_demo",
    },
    "apps": {
        # MySQL app: product/order/order_item + Aerich tracking
        "mysql": {
            "models": [
                "mysql_module.models.product",
                "aerich.models",  # Aerich migration history lives in MySQL
            ],
            "default_connection": "default",  # uses MySQL ("default" connection)
        },
        # Postgres app: user models only
        "postgres": {
            "models": [
                "postgres_module.models.user",
                # Note: do NOT include "aerich.models" here
            ],
            "default_connection": "postgres",  # uses Postgres connection
        },
        "mongodb": {
        },
    },
    "timezone": "UTC",
}

# Build connections and apps based on available database URLs
# if settings.postgres_url:
#     TORTOISE_ORM["connections"]["default"] = settings.postgres_url
#     TORTOISE_ORM["connections"]["postgres"] = settings.postgres_url
#     TORTOISE_ORM["apps"]["postgres"] = {
#         "models": ["postgres.models.user", "aerich.models"],  # aerich.models required for migrations
#         "default_connection": "postgres",
#     }

# if settings.mysql_url:
#     TORTOISE_ORM["connections"]["mysql"] = settings.mysql_url
#     TORTOISE_ORM["apps"]["mysql"] = {
#         "models": ["mysql.models.product", "aerich.models"],  # aerich.models required for migrations
#         "default_connection": "mysql",
#     }
