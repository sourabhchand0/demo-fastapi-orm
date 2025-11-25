# FastAPI Multi-Database ORM Demo

A comprehensive demonstration of FastAPI with multi-database architecture using Tortoise ORM, featuring PostgreSQL, MySQL, Redis, MongoDB, and Elasticsearch.

## Overview

This project showcases:
- **Multi-database integration** with 5 different database technologies
- **Dual implementation approach** (ORM + Raw SQL) for relational databases
- **Clean modular architecture** with separation of concerns
- **Production-ready patterns** for modern API development

## Quick Start

### Prerequisites
- Python 3.11+
- Docker & Docker Compose

### Setup
```bash
# Clone repository
git clone <repository>
cd demo-fastapi-orm

# Start databases
docker-compose up -d postgres mysql redis mongodb elasticsearch

# Install dependencies
pip install poetry
poetry install

# Run application
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### Verify Setup
- **API Documentation**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health
- **Run Tests**: `./test_all_endpoints.sh`

## Documentation

For comprehensive information about this project, see:

- **[DEVELOPER_GUIDE.md](DEVELOPER_GUIDE.md)** - Complete developer guide with architecture, setup, and implementation details
- **[RUNNING.md](RUNNING.md)** - Detailed running instructions and API usage examples
- **[MIGRATIONS.md](MIGRATIONS.md)** - Database migration information

## Technology Stack

- **Framework**: FastAPI with Pydantic v2
- **ORM**: Tortoise ORM (PostgreSQL, MySQL)
- **Databases**: PostgreSQL, MySQL, Redis, MongoDB, Elasticsearch
- **Testing**: pytest with comprehensive test coverage
- **Deployment**: Docker Compose for development environment

## API Endpoints

The application provides REST APIs for:
- **PostgreSQL**: User management with CRUD operations
- **MySQL**: Product and order management with transactions
- **Redis**: Caching and session management
- **MongoDB**: Log and analytics storage
- **Elasticsearch**: Full-text search and aggregations

## Contributing

1. Read the [DEVELOPER_GUIDE.md](DEVELOPER_GUIDE.md) for project overview
2. Follow the setup instructions in [RUNNING.md](RUNNING.md)
3. Run tests before submitting changes
4. Ensure code follows the established patterns

## License

This project is proprietary. All rights reserved.
