"""Unit tests for core dependencies module."""

import pytest
from unittest.mock import AsyncMock, patch
from fastapi import HTTPException

from core.dependencies import (
    get_database_status,
    get_redis_client,
    get_mongodb_client,
    get_elasticsearch_client,
)
from core.database import db_manager


class TestDatabaseStatusDependency:
    """Test database status dependency."""

    async def test_get_database_status_initialized(self):
        """Test getting database status when initialized."""
        with patch.object(db_manager, "_initialized", True):
            result = await get_database_status()
            assert result == db_manager

    async def test_get_database_status_not_initialized(self):
        """Test getting database status when not initialized."""
        with patch.object(db_manager, "_initialized", False):
            with pytest.raises(HTTPException) as exc_info:
                await get_database_status()

            assert exc_info.value.status_code == 503
            assert "Database connections not initialized" in exc_info.value.detail


class TestRedisClientDependency:
    """Test Redis client dependency."""

    async def test_get_redis_client_available(self):
        """Test getting Redis client when available."""
        mock_redis = AsyncMock()
        with patch.object(db_manager, "redis", mock_redis):
            result = await get_redis_client()()
            assert result == mock_redis

    async def test_get_redis_client_not_available(self):
        """Test getting Redis client when not available."""
        with patch.object(db_manager, "redis", None):
            with pytest.raises(HTTPException) as exc_info:
                await get_redis_client()()

            assert exc_info.value.status_code == 503
            assert "Redis connection not available" in exc_info.value.detail


class TestMongoDBClientDependency:
    """Test MongoDB client dependency."""

    async def test_get_mongodb_client_available(self):
        """Test getting MongoDB client when available."""
        mock_mongo = AsyncMock()
        with patch.object(db_manager, "mongodb", mock_mongo):
            result = await get_mongodb_client()()
            assert result == mock_mongo

    async def test_get_mongodb_client_not_available(self):
        """Test getting MongoDB client when not available."""
        with patch.object(db_manager, "mongodb", None):
            with pytest.raises(HTTPException) as exc_info:
                await get_mongodb_client()()

            assert exc_info.value.status_code == 503
            assert "MongoDB connection not available" in exc_info.value.detail


class TestElasticsearchClientDependency:
    """Test Elasticsearch client dependency."""

    async def test_get_elasticsearch_client_available(self):
        """Test getting Elasticsearch client when available."""
        mock_es = AsyncMock()
        with patch.object(db_manager, "elasticsearch", mock_es):
            result = await get_elasticsearch_client()()
            assert result == mock_es

    async def test_get_elasticsearch_client_not_available(self):
        """Test getting Elasticsearch client when not available."""
        with patch.object(db_manager, "elasticsearch", None):
            with pytest.raises(HTTPException) as exc_info:
                await get_elasticsearch_client()()

            assert exc_info.value.status_code == 503
            assert "Elasticsearch connection not available" in exc_info.value.detail


if __name__ == "__main__":
    pytest.main([__file__])
