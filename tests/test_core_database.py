"""Unit tests for core database module."""

import pytest
from unittest.mock import AsyncMock, MagicMock, patch

from core.database import DatabaseManager, db_manager
from core.config import settings


class TestDatabaseManager:
    """Test database manager functionality."""

    @pytest.fixture
    def db_manager_instance(self):
        """Create a fresh database manager instance for testing."""
        return DatabaseManager()

    def test_database_manager_creation(self, db_manager_instance):
        """Test database manager can be created."""
        assert isinstance(db_manager_instance, DatabaseManager)
        assert not db_manager_instance._initialized
        assert db_manager_instance._connections == {}

    @patch("core.database.Tortoise")
    async def test_init_databases_without_urls(
        self, mock_tortoise, db_manager_instance
    ):
        """Test initializing databases when no URLs are configured."""
        with (
            patch.object(settings, "postgres_url", None),
            patch.object(settings, "redis_url", None),
            patch.object(settings, "mongodb_url", None),
            patch.object(settings, "elasticsearch_url", None),
        ):

            await db_manager_instance.init_databases()
            assert db_manager_instance._initialized

            # Tortoise should still be called but with empty config
            mock_tortoise.init.assert_called_once()

    @patch("core.database.Tortoise")
    async def test_init_tortoise_orm_postgres(self, mock_tortoise, db_manager_instance):
        """Test Tortoise ORM initialization with PostgreSQL."""
        with patch.object(
            settings, "postgres_url", "postgresql://user:pass@localhost:5432/test"
        ):
            await db_manager_instance._init_tortoise_orm()

            # Verify Tortoise.init was called
            mock_tortoise.init.assert_called_once()
            # Verify generate_schemas was called
            mock_tortoise.generate_schemas.assert_called_once_with(safe=True)

    @patch("core.database.Redis")
    async def test_init_redis(self, mock_redis_class, db_manager_instance):
        """Test Redis initialization."""
        mock_redis_instance = AsyncMock()
        mock_redis_class.from_url.return_value = mock_redis_instance
        mock_redis_instance.ping.return_value = True

        with patch.object(settings, "redis_url", "redis://localhost:6379/0"):
            await db_manager_instance._init_redis()

            assert "redis" in db_manager_instance._connections
            assert db_manager_instance._connections["redis"] == mock_redis_instance
            mock_redis_instance.ping.assert_called_once()

    @patch("core.database.AsyncIOMotorClient")
    async def test_init_mongodb(self, mock_motor_class, db_manager_instance):
        """Test MongoDB initialization."""
        mock_mongo_instance = AsyncMock()
        mock_motor_class.return_value = mock_mongo_instance
        mock_mongo_instance.admin.command.return_value = {"ok": 1}

        with patch.object(settings, "mongodb_url", "mongodb://localhost:27017/test"):
            await db_manager_instance._init_mongodb()

            assert "mongodb" in db_manager_instance._connections
            assert db_manager_instance._connections["mongodb"] == mock_mongo_instance
            mock_mongo_instance.admin.command.assert_called_once_with("ping")

    @patch("core.database.AsyncElasticsearch")
    async def test_init_elasticsearch(self, mock_es_class, db_manager_instance):
        """Test Elasticsearch initialization."""
        mock_es_instance = AsyncMock()
        mock_es_class.return_value = mock_es_instance
        mock_es_instance.info.return_value = {"version": {"number": "8.0.0"}}

        with patch.object(settings, "elasticsearch_url", "http://localhost:9200"):
            await db_manager_instance._init_elasticsearch()

            assert "elasticsearch" in db_manager_instance._connections
            assert db_manager_instance._connections["elasticsearch"] == mock_es_instance
            mock_es_instance.info.assert_called_once()

    async def test_close_databases(self, db_manager_instance):
        """Test closing all database connections."""
        # Set up mock connections
        mock_redis = AsyncMock()
        mock_es = AsyncMock()
        db_manager_instance._connections = {
            "redis": mock_redis,
            "elasticsearch": mock_es,
        }
        db_manager_instance._initialized = True

        with patch("core.database.Tortoise") as mock_tortoise:
            await db_manager_instance.close_databases()

            # Verify Tortoise connections closed
            mock_tortoise.close_connections.assert_called_once()

            # Verify individual connections closed
            mock_redis.close.assert_called_once()
            mock_es.close.assert_called_once()

            # Verify state reset
            assert db_manager_instance._connections == {}
            assert not db_manager_instance._initialized

    def test_property_accessors(self, db_manager_instance):
        """Test property accessors for database clients."""
        # Test empty connections
        assert db_manager_instance.redis is None
        assert db_manager_instance.mongodb is None
        assert db_manager_instance.elasticsearch is None

        # Test with connections
        mock_redis = MagicMock()
        mock_mongo = MagicMock()
        mock_es = MagicMock()
        db_manager_instance._connections = {
            "redis": mock_redis,
            "mongodb": mock_mongo,
            "elasticsearch": mock_es,
        }

        assert db_manager_instance.redis == mock_redis
        assert db_manager_instance.mongodb == mock_mongo
        assert db_manager_instance.elasticsearch == mock_es

    def test_get_mongo_database(self, db_manager_instance):
        """Test getting MongoDB database instance."""
        # Test without MongoDB client
        assert db_manager_instance.get_mongo_database() is None

        # Test with MongoDB client
        mock_mongo = MagicMock()
        mock_db = MagicMock()
        mock_mongo.__getitem__.return_value = mock_db
        db_manager_instance._connections["mongodb"] = mock_mongo

        with patch.object(settings, "mongodb_url", "mongodb://localhost:27017/test"):
            db = db_manager_instance.get_mongo_database()
            assert db == mock_db
            mock_mongo.__getitem__.assert_called_with("test")


class TestGlobalDatabaseManager:
    """Test global database manager instance."""

    def test_global_db_manager_instance(self):
        """Test that global database manager instance exists."""
        assert isinstance(db_manager, DatabaseManager)


if __name__ == "__main__":
    pytest.main([__file__])
