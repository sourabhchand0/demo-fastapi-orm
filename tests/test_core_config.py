"""Unit tests for core configuration module."""

import os
import pytest
from unittest.mock import patch

from core.config import Settings, settings


class TestSettings:
    """Test application settings configuration."""

    def test_settings_creation(self):
        """Test that settings can be created with default values."""
        test_settings = Settings()
        assert isinstance(test_settings, Settings)
        assert test_settings.api_v1_prefix == "/api/v1"

    def test_secret_key_validation(self):
        """Test secret key validation and generation."""
        # Test with provided secret key
        with patch.dict(os.environ, {"SECRET_KEY": "test-secret"}):
            test_settings = Settings()
            assert test_settings.secret_key == "test-secret"

        # Test auto-generation when not provided
        with patch.dict(os.environ, {}, clear=True):
            test_settings = Settings()
            assert (
                len(test_settings.secret_key) == 43
            )  # URL-safe base64 length for 32 bytes

    def test_database_urls_property(self):
        """Test database URLs property returns all configured URLs."""
        test_settings = Settings(
            postgres_url="postgresql://user:pass@localhost:5432/test",
            redis_url="redis://localhost:6379/0",
        )

        urls = test_settings.database_urls
        assert "postgres" in urls
        assert "redis" in urls
        assert urls["postgres"] == "postgresql://user:pass@localhost:5432/test"
        assert urls["redis"] == "redis://localhost:6379/0"

    def test_enabled_databases_property(self):
        """Test enabled databases property returns list of configured databases."""
        test_settings = Settings(
            postgres_url="postgresql://user:pass@localhost:5432/test",
            redis_url="redis://localhost:6379/0",
            mysql_url=None,
        )

        enabled = test_settings.enabled_databases
        assert "postgres" in enabled
        assert "redis" in enabled
        assert "mysql" not in enabled

    @patch.dict(
        os.environ,
        {
            "DEBUG": "true",
            "SECRET_KEY": "test-secret",
            "POSTGRES_URL": "postgresql://user:pass@localhost:5432/test",
        },
    )
    def test_settings_from_env(self):
        """Test loading settings from environment variables."""
        test_settings = Settings()
        assert test_settings.debug is True
        assert test_settings.secret_key == "test-secret"
        assert (
            test_settings.postgres_url == "postgresql://user:pass@localhost:5432/test"
        )


class TestGlobalSettings:
    """Test global settings instance."""

    def test_global_settings_instance(self):
        """Test that global settings instance exists and is properly configured."""
        assert isinstance(settings, Settings)
        assert hasattr(settings, "debug")
        assert hasattr(settings, "secret_key")
        assert hasattr(settings, "database_urls")


if __name__ == "__main__":
    pytest.main([__file__])
