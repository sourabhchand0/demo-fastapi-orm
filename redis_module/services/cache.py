"""Cache service using Redis."""

import logging
import json
from typing import Optional, Any
from datetime import timedelta

# Redis import handled above

# Import from redis package (not our local redis_module)
try:
    import redis.asyncio as redis_async

    Redis = redis_async.Redis
except (ImportError, AttributeError):
    try:
        from redis import asyncio as redis_async

        Redis = redis_async.Redis
    except (ImportError, AttributeError):
        try:
            from aioredis import Redis
        except ImportError:
            Redis = None

from core.database import db_manager


logger = logging.getLogger(__name__)


class CacheService:
    """Service for Redis caching operations."""

    @staticmethod
    async def get_redis() -> Optional[Redis]:
        """Get Redis client."""
        return db_manager.redis

    @staticmethod
    async def set(key: str, value: Any, ttl: Optional[int] = None) -> bool:
        """Set a cache value."""
        redis = await CacheService.get_redis()
        if not redis:
            raise ConnectionError("Redis connection not available")

        try:
            # Serialize value to JSON
            serialized_value = json.dumps(value)
            if ttl:
                return await redis.setex(key, ttl, serialized_value)
            else:
                return await redis.set(key, serialized_value)
        except Exception as e:
            logger.error(f"Error setting cache key {key}: {e}")
            raise

    @staticmethod
    async def get(key: str) -> Optional[Any]:
        """Get a cache value."""
        redis = await CacheService.get_redis()
        if not redis:
            raise ConnectionError("Redis connection not available")

        try:
            value = await redis.get(key)
            if value:
                return json.loads(value)
            return None
        except Exception as e:
            logger.error(f"Error getting cache key {key}: {e}")
            raise

    @staticmethod
    async def delete(key: str) -> bool:
        """Delete a cache key."""
        redis = await CacheService.get_redis()
        if not redis:
            raise ConnectionError("Redis connection not available")

        try:
            return await redis.delete(key) > 0
        except Exception as e:
            logger.error(f"Error deleting cache key {key}: {e}")
            raise

    @staticmethod
    async def exists(key: str) -> bool:
        """Check if a key exists."""
        redis = await CacheService.get_redis()
        if not redis:
            raise ConnectionError("Redis connection not available")

        try:
            return await redis.exists(key) > 0
        except Exception as e:
            logger.error(f"Error checking cache key {key}: {e}")
            raise

    @staticmethod
    async def set_hash(key: str, mapping: dict, ttl: Optional[int] = None) -> bool:
        """Set a hash in Redis."""
        redis = await CacheService.get_redis()
        if not redis:
            raise ConnectionError("Redis connection not available")

        try:
            result = await redis.hset(key, mapping=mapping)
            if ttl:
                await redis.expire(key, ttl)
            return result >= 0
        except Exception as e:
            logger.error(f"Error setting hash {key}: {e}")
            raise

    @staticmethod
    async def get_hash(key: str) -> Optional[dict]:
        """Get a hash from Redis."""
        redis = await CacheService.get_redis()
        if not redis:
            raise ConnectionError("Redis connection not available")

        try:
            return await redis.hgetall(key)
        except Exception as e:
            logger.error(f"Error getting hash {key}: {e}")
            raise
