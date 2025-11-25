"""Session management service using Redis."""

import logging
import json
import secrets
from typing import Optional, Dict, Any
from datetime import timedelta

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


class SessionService:
    """Service for Redis session management."""

    SESSION_PREFIX = "session:"
    DEFAULT_TTL = 3600  # 1 hour

    @staticmethod
    async def get_redis() -> Optional[Redis]:
        """Get Redis client."""
        return db_manager.redis

    @staticmethod
    def generate_session_id() -> str:
        """Generate a unique session ID."""
        return secrets.token_urlsafe(32)

    @staticmethod
    async def create_session(data: Dict[str, Any], ttl: int = DEFAULT_TTL) -> str:
        """Create a new session."""
        redis = await SessionService.get_redis()
        if not redis:
            raise ConnectionError("Redis connection not available")

        session_id = SessionService.generate_session_id()
        key = f"{SessionService.SESSION_PREFIX}{session_id}"

        try:
            serialized_data = json.dumps(data)
            await redis.setex(key, ttl, serialized_data)
            logger.info(f"Created session: {session_id}")
            return session_id
        except Exception as e:
            logger.error(f"Error creating session: {e}")
            raise

    @staticmethod
    async def get_session(session_id: str) -> Optional[Dict[str, Any]]:
        """Get session data."""
        redis = await SessionService.get_redis()
        if not redis:
            raise ConnectionError("Redis connection not available")

        key = f"{SessionService.SESSION_PREFIX}{session_id}"

        try:
            value = await redis.get(key)
            if value:
                return json.loads(value)
            return None
        except Exception as e:
            logger.error(f"Error getting session {session_id}: {e}")
            raise

    @staticmethod
    async def update_session(
        session_id: str, data: Dict[str, Any], ttl: Optional[int] = None
    ) -> bool:
        """Update session data."""
        redis = await SessionService.get_redis()
        if not redis:
            raise ConnectionError("Redis connection not available")

        key = f"{SessionService.SESSION_PREFIX}{session_id}"

        try:
            serialized_data = json.dumps(data)
            if ttl:
                await redis.setex(key, ttl, serialized_data)
            else:
                await redis.set(key, serialized_data)
            return True
        except Exception as e:
            logger.error(f"Error updating session {session_id}: {e}")
            raise

    @staticmethod
    async def delete_session(session_id: str) -> bool:
        """Delete a session."""
        redis = await SessionService.get_redis()
        if not redis:
            raise ConnectionError("Redis connection not available")

        key = f"{SessionService.SESSION_PREFIX}{session_id}"

        try:
            return await redis.delete(key) > 0
        except Exception as e:
            logger.error(f"Error deleting session {session_id}: {e}")
            raise

    @staticmethod
    async def extend_session(session_id: str, ttl: int = DEFAULT_TTL) -> bool:
        """Extend session expiration."""
        redis = await SessionService.get_redis()
        if not redis:
            raise ConnectionError("Redis connection not available")

        key = f"{SessionService.SESSION_PREFIX}{session_id}"

        try:
            return await redis.expire(key, ttl)
        except Exception as e:
            logger.error(f"Error extending session {session_id}: {e}")
            raise
