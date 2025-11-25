"""Test configuration validation for WI ORM MS project."""

import os
import pytest
from pathlib import Path


class TestProjectConfiguration:
    """Test project configuration files and setup."""

    def test_pyproject_toml_exists(self):
        """Test that pyproject.toml exists and is valid."""
        pyproject_path = Path(__file__).parent.parent / "pyproject.toml"
        assert pyproject_path.exists(), "pyproject.toml should exist"

        # Read and validate basic structure
        content = pyproject_path.read_text()
        assert "[tool.poetry]" in content, "Should contain poetry configuration"
        assert "[tool.poetry.dependencies]" in content, "Should contain dependencies"
        assert "[tool.black]" in content, "Should contain black configuration"

    def test_dockerfile_exists(self):
        """Test that Dockerfile exists and contains required elements."""
        dockerfile_path = Path(__file__).parent.parent / "Dockerfile"
        assert dockerfile_path.exists(), "Dockerfile should exist"

        content = dockerfile_path.read_text()
        assert "FROM python:3.11-slim" in content, "Should use Python 3.11 slim"
        assert "EXPOSE 8000" in content, "Should expose port 8000"
        assert "HEALTHCHECK" in content, "Should have health check"
        assert 'CMD ["uvicorn"' in content, "Should run with uvicorn"

    def test_docker_compose_exists(self):
        """Test that docker-compose.yml exists and is properly configured."""
        compose_path = Path(__file__).parent.parent / "docker-compose.yml"
        assert compose_path.exists(), "docker-compose.yml should exist"

        content = compose_path.read_text()
        assert "version: '3.8'" in content, "Should specify version 3.8"

        # Check all required services
        required_services = [
            "demo-fastapi-orm",
            "postgres",
            "mysql",
            "redis",
            "mongodb",
            "elasticsearch",
        ]
        for service in required_services:
            assert f"{service}:" in content, f"Should contain {service} service"

        # Check networks and volumes
        assert "networks:" in content, "Should define networks"
        assert "volumes:" in content, "Should define volumes"

    def test_env_example_exists(self):
        """Test that .env.example exists and contains required variables."""
        env_path = Path(__file__).parent.parent / ".env.example"
        assert env_path.exists(), ".env.example should exist"

        content = env_path.read_text()

        # Check required environment variables
        required_vars = [
            "DEBUG",
            "SECRET_KEY",
            "API_V1_PREFIX",
            "POSTGRES_URL",
            "MYSQL_URL",
            "REDIS_URL",
            "MONGODB_URL",
            "ELASTICSEARCH_URL",
        ]

        for var in required_vars:
            assert f"{var}=" in content, f"Should contain {var} environment variable"

    def test_readme_exists(self):
        """Test that README.md exists and contains required sections."""
        readme_path = Path(__file__).parent.parent / "README.md"
        assert readme_path.exists(), "README.md should exist"

        content = readme_path.read_text()

        # Check required sections
        required_sections = [
            "# WI ORM MS",
            "## Quick Start",
            "## Supported Databases",
            "## API Endpoints",
            "## Development",
        ]

        for section in required_sections:
            assert section in content, f"Should contain section: {section}"

    def test_scripts_directory_exists(self):
        """Test that scripts directory exists with initialization files."""
        scripts_dir = Path(__file__).parent.parent / "scripts"
        assert scripts_dir.exists(), "scripts directory should exist"
        assert scripts_dir.is_dir(), "scripts should be a directory"

        # Check initialization scripts
        required_scripts = ["init-postgres.sql", "init-mysql.sql", "init-mongodb.js"]

        for script in required_scripts:
            script_path = scripts_dir / script
            assert script_path.exists(), f"Should contain {script}"

    def test_project_structure(self):
        """Test that basic project structure is in place."""
        project_root = Path(__file__).parent.parent

        # Check required directories exist
        required_dirs = [
            "core",
            "postgres",
            "mysql",
            "redis",
            "mongodb",
            "elasticsearch",
            "tests",
            "specs",
        ]

        for dir_name in required_dirs:
            dir_path = project_root / dir_name
            assert dir_path.exists(), f"Directory {dir_name} should exist"

    @pytest.mark.asyncio
    async def test_imports_work(self):
        """Test that basic imports work without errors."""
        # This test will be expanded as we add more modules
        try:
            import fastapi
            import pydantic
            import tortoise

            assert fastapi.__version__, "FastAPI should be importable"
            assert pydantic.VERSION, "Pydantic should be importable"
            assert tortoise.__version__, "Tortoise ORM should be importable"
        except ImportError as e:
            pytest.skip(f"Dependencies not installed: {e}")


if __name__ == "__main__":
    pytest.main([__file__])
