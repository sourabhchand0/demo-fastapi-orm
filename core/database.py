"""Database connection management for all supported databases."""

import asyncio
import logging
from typing import Dict, Optional

# Import Redis async client (local module renamed to redis_module to avoid conflict)
try:
    # Try redis package async client (redis >= 4.2.0)
    import redis.asyncio as redis_async

    Redis = redis_async.Redis
except (ImportError, AttributeError):
    try:
        # Fallback: try direct import
        from redis import asyncio as redis_async

        Redis = redis_async.Redis
    except (ImportError, AttributeError):
        try:
            # Fallback to aioredis
            from aioredis import Redis
        except ImportError:
            Redis = None

# Import elasticsearch package (local module renamed to es_module to avoid conflict)
from elasticsearch import AsyncElasticsearch
from motor.motor_asyncio import AsyncIOMotorClient
from tortoise import Tortoise

from .config import settings

logger = logging.getLogger(__name__)


class DatabaseManager:
    """Centralized database connection manager."""

    def __init__(self):
        self._connections: Dict[str, any] = {}
        self._initialized = False

    async def init_databases(self):
        """Initialize all configured database connections."""
        if self._initialized:
            return

        logger.info("Initializing database connections...")

        # Initialize Tortoise ORM for relational databases
        await self._init_tortoise_orm()

        # Initialize Redis
        if settings.redis_url:
            await self._init_redis()

        # Initialize MongoDB
        if settings.mongodb_url:
            await self._init_mongodb()

        # Initialize Elasticsearch
        if settings.elasticsearch_url:
            await self._init_elasticsearch()

        self._initialized = True
        logger.info("Database connections initialized successfully")

    async def close_databases(self):
        """Close all database connections."""
        logger.info("Closing database connections...")

        # Close main Tortoise ORM connections (PostgreSQL)
        await Tortoise.close_connections()

        # Close MySQL Tortoise instance if it exists
        if hasattr(self, "_mysql_tortoise"):
            await self._mysql_tortoise.close_connections()

        # Close Redis connection
        if "redis" in self._connections:
            await self._connections["redis"].close()

        # Close Elasticsearch connection
        if "elasticsearch" in self._connections:
            await self._connections["elasticsearch"].close()

        # MongoDB client doesn't need explicit closing (handled by motor)
        self._connections.clear()
        self._initialized = False
        logger.info("Database connections closed")

    async def _init_databases_independently(self):
        """Initialize databases with proper Tortoise ORM configuration."""

        # Initialize Tortoise ORM once with all databases configured properly
        # CRITICAL: Tortoise requires a "default" connection when multiple connections exist
        config = {"connections": {}, "apps": {}, "use_tz": False, "timezone": "UTC"}

        # Set the first database as "default" to satisfy Tortoise's requirement
        if settings.postgres_url:
            config["connections"]["default"] = settings.postgres_url
            config["connections"]["postgres"] = settings.postgres_url
            config["apps"]["postgres"] = {
                "models": ["postgres_module.models.user"],
                "default_connection": "postgres",
            }

        if settings.mysql_url:
            config["connections"]["mysql"] = settings.mysql_url
            config["apps"]["mysql"] = {
                "models": ["mysql_module.models.product"],
                "default_connection": "mysql",
            }

        # Initialize Tortoise once with the complete configuration
        await Tortoise.init(config=config)
        await Tortoise.generate_schemas(safe=True)

        logger.info("All databases initialized with Tortoise ORM")

    async def _init_tortoise_orm(self):
        """Legacy method - now delegates to independent initialization."""
        await self._init_databases_independently()

    async def _init_redis(self):
        """Initialize Redis connection."""
        try:
            redis_client = Redis.from_url(settings.redis_url)
            # Test connection
            await redis_client.ping()
            self._connections["redis"] = redis_client
            logger.info("Redis connection established")
        except Exception as e:
            logger.error(f"Failed to connect to Redis: {e}")
            raise

    async def _init_mongodb(self):
        """Initialize MongoDB connection."""
        try:
            mongo_client = AsyncIOMotorClient(settings.mongodb_url)
            # Test connection with timeout
            try:
                await asyncio.wait_for(mongo_client.admin.command("ping"), timeout=2.0)
                self._connections["mongodb"] = mongo_client
                logger.info("MongoDB connection established")
            except (asyncio.TimeoutError, Exception) as e:
                logger.warning(f"MongoDB not available at {settings.mongodb_url}: {e}")
                logger.info("Continuing without MongoDB - endpoints will return 503")
                mongo_client.close()
        except Exception as e:
            logger.warning(f"Failed to initialize MongoDB: {e}")
            logger.info("Continuing without MongoDB - endpoints will return 503")

    async def _init_elasticsearch(self):
        """Initialize Elasticsearch connection."""
        try:
            es_client = AsyncElasticsearch([settings.elasticsearch_url])
            # Test connection with timeout
            try:
                await asyncio.wait_for(es_client.info(), timeout=2.0)
                self._connections["elasticsearch"] = es_client
                logger.info("Elasticsearch connection established")
            except (asyncio.TimeoutError, Exception) as e:
                logger.warning(
                    f"Elasticsearch not available at {settings.elasticsearch_url}: {e}"
                )
                logger.info(
                    "Continuing without Elasticsearch - endpoints will return 503"
                )
                await es_client.close()
        except Exception as e:
            logger.warning(f"Failed to initialize Elasticsearch: {e}")
            logger.info("Continuing without Elasticsearch - endpoints will return 503")

    @property
    def redis(self) -> Optional[Redis]:
        """Get Redis client instance."""
        return self._connections.get("redis")

    @property
    def mongodb(self) -> Optional[AsyncIOMotorClient]:
        """Get MongoDB client instance."""
        return self._connections.get("mongodb")

    @property
    def elasticsearch(self) -> Optional[AsyncElasticsearch]:
        """Get Elasticsearch client instance."""
        return self._connections.get("elasticsearch")

    def get_mongo_database(self, db_name: Optional[str] = None):
        """Get MongoDB database instance."""
        if not self.mongodb:
            return None
        if db_name is None:
            # Parse database name from URL, handling query parameters
            url_parts = settings.mongodb_url.split("/")
            db_part = url_parts[-1].split("?")[0]  # Remove query parameters
            db_name = db_part
        return self.mongodb[db_name]


# Global database manager instance
db_manager = DatabaseManager()


async def init_databases():
    """Initialize all databases (convenience function)."""
    await db_manager.init_databases()


async def close_databases():
    """Close all databases (convenience function)."""
    await db_manager.close_databases()
