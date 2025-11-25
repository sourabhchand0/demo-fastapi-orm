# FastAPI Multi-Database ORM Demo - Developer Guide

## What This Document Contains

This developer guide provides essential context before you start exploring the codebase. It covers the project's purpose, architecture, technology stack, and key concepts you'll encounter.

---

## Project Overview

### Purpose
This is a comprehensive FastAPI demonstration project that showcases:
- Multi-database architecture with 5 different database technologies
- Dual implementation approach: Both ORM and Raw SQL for relational databases
- Clean modular architecture with separation of concerns
- Production-ready patterns for API development

### Core Achievement
Successfully demonstrates Tortoise ORM integration with multiple databases while maintaining clean module separation and providing both ORM and raw SQL approaches for maximum flexibility.

---

## Architecture Overview

### Database Modules
```
demo-fastapi-orm/
├── postgres/          # PostgreSQL module (ORM + Raw SQL)
├── mysql/            # MySQL module (ORM + Raw SQL + Transactions)
├── redis/            # Redis module (Cache + Sessions)
├── mongodb/          # MongoDB module (Logs + Analytics)
└── elasticsearch/    # Elasticsearch module (Search + Indexing)
```

### Layered Architecture Pattern
Each database module follows this consistent structure:
```
module_name/
├── models/           # Tortoise ORM models (relational DBs)
├── schemas/          # Pydantic request/response models
├── controllers/      # Business logic layer
├── services/         # Data access layer
├── routers/          # FastAPI route definitions
└── __init__.py
```

### Key Design Decisions
- Module-per-database: Each database gets its own isolated module
- Dual SQL approaches: ORM for simplicity + Raw SQL for performance/control
- Dependency injection: Database status checks via FastAPI dependencies
- Unified error handling: Custom exceptions with consistent API responses

---

## Technology Stack

### Core Framework
- FastAPI: Modern async web framework for Python
- Uvicorn: ASGI server for FastAPI
- Pydantic v2: Data validation and serialization

### Database Technologies & ORMs
| Database | ORM/Driver | Purpose |
|----------|------------|---------|
| PostgreSQL | Tortoise ORM + asyncpg | Relational data with ACID transactions |
| MySQL | Tortoise ORM + asyncmy | Relational data with complex relationships |
| Redis | redis-py (asyncio) | High-performance caching and sessions |
| MongoDB | Motor (asyncio) | Document storage for logs/analytics |
| Elasticsearch | elasticsearch-py | Full-text search and aggregations |

### Additional Libraries
- Tortoise ORM: Async ORM for relational databases
- Pydantic Settings: Configuration management
- Motor: Async MongoDB driver
- Redis: Async Redis client
- Elasticsearch: Official Elasticsearch client

---

## ORM Selection Rationale

### Why Tortoise ORM?

Tortoise ORM was selected for this project for several key reasons:

#### Primary Advantages
- **Native Async Support**: Built from the ground up for async Python, perfect for FastAPI applications
- **Multi-Database Support**: Single ORM supporting PostgreSQL, MySQL, SQLite, and more
- **Modern Python**: Uses modern Python features like type hints, dataclasses, and async/await
- **Clean API**: Intuitive and readable syntax without excessive boilerplate
- **Pydantic Integration**: Seamless integration with Pydantic models for validation

#### Performance Characteristics
- **Lightweight**: Minimal overhead compared to heavier ORMs
- **Efficient Queries**: Generates clean, optimized SQL
- **Connection Pooling**: Built-in connection management for high concurrency

#### Developer Experience
- **Easy Learning Curve**: Simple to understand and use
- **Good Documentation**: Clear docs with practical examples
- **Active Maintenance**: Regular updates and community support

### Alternatives Considered

#### SQLAlchemy (with SQLAlchemy 2.0)
**Pros:**
- Most comprehensive Python ORM
- Extremely flexible and powerful
- Mature ecosystem with many extensions

**Cons:**
- Steep learning curve and complex API
- Verbose configuration and boilerplate code
- Historical sync-first design (though async support exists)

**Why not chosen:** Overkill for this demo's scope; too complex for educational purposes

#### Django ORM
**Pros:**
- Battle-tested in production
- Rich feature set with admin interface
- Excellent documentation

**Cons:**
- Tightly coupled to Django framework
- Less flexible for microservices architecture
- Harder to use outside Django ecosystem

**Why not chosen:** Framework coupling not suitable for FastAPI microservices

#### Peewee ORM
**Pros:**
- Lightweight and fast
- Simple, intuitive API
- Good for smaller projects

**Cons:**
- Limited advanced features
- Smaller community
- Less mature for complex enterprise scenarios

**Why not chosen:** Wanted to demonstrate enterprise-grade ORM capabilities

#### Prisma (Python Client)
**Pros:**
- Modern, type-safe ORM
- Auto-generated from database schema
- Excellent developer experience

**Cons:**
- Newer technology with smaller community
- Less flexibility for complex queries
- Python client still maturing

**Why not chosen:** Preferred established Python ORM with proven track record

### Decision Criteria

The ORM choice was based on these priorities (in order):

1. **Async-First Design**: Critical for FastAPI performance
2. **Multi-Database Support**: Demonstrate various database integrations
3. **Developer Productivity**: Clean, maintainable code
4. **Learning Value**: Educational for developers learning async Python
5. **Production Readiness**: Suitable for real-world applications

### When to Consider Different ORMs

#### Choose Tortoise ORM when:
- Building async Python applications (FastAPI, Starlette)
- Need multi-database support
- Prefer clean, modern Python APIs
- Value developer productivity over ultimate flexibility

#### Choose SQLAlchemy when:
- Need ultimate query flexibility and performance tuning
- Working with complex legacy databases
- Require advanced SQL features and customizations
- Have existing SQLAlchemy codebase

#### Choose Django ORM when:
- Already using Django framework
- Need admin interfaces and rapid prototyping
- Prefer convention over configuration

---

## Key Concepts You'll Encounter

### 1. Tortoise ORM Multi-Database Setup
```python
# Tortoise initializes multiple databases simultaneously
config = {
    "connections": {
        "default": "postgres://...",
        "postgres": "postgres://...",
        "mysql": "mysql://..."
    },
    "apps": {
        "postgres": {"models": ["postgres.models.user"]},
        "mysql": {"models": ["mysql.models.product"]}
    }
}
await Tortoise.init(config=config)
```

### 2. Dual SQL Implementation Pattern
ORM Approach (Simple, type-safe):
```python
# Tortoise ORM
user = await User.create(name="John", email="john@example.com")
users = await User.filter(age__gte=18).limit(10)
```

Raw SQL Approach (Performance, control):
```python
# Direct SQL execution
query = "SELECT * FROM users WHERE age >= %s LIMIT 10"
result = await conn.execute_query_dict(query, [18])
```

### 3. FastAPI Dependency Injection
```python
# Database health check dependency
async def get_database_status():
    # Ensures database is available before processing request
    return db_manager

# Used in routers
@router.get("/", dependencies=[Depends(get_database_status)])
async def get_users(): ...
```

### 4. Response Models with Pagination
```python
class UserListResponse(BaseModel):
    items: List[UserResponse]
    total: int
    page: int
    page_size: int
    has_next: bool
    has_prev: bool
```

---

## Prerequisites

### System Requirements
- Python 3.11+ (uses modern type hints and async features)
- Docker & Docker Compose (for database services)
- Poetry (dependency management) or pip

### Database Services
The project requires these services running:
```bash
# Start all databases
docker-compose up -d postgres mysql redis mongodb elasticsearch

# Check status
docker-compose ps
```

---

## Getting Started (Quick Setup)

### 1. Clone and Setup
```bash
git clone <repository>
cd demo-fastapi-orm

# Install dependencies
poetry install
# OR: pip install -r requirements.txt
```

### 2. Start Databases
```bash
# Start all database services
docker-compose up -d postgres mysql redis mongodb elasticsearch

# Wait for healthy status
docker-compose ps
```

### 3. Run the Application
```bash
# Using uvicorn directly
uvicorn main:app --reload --host 0.0.0.0 --port 8000

# OR using Poetry
poetry run uvicorn main:app --reload
```

### 4. Verify Setup
```bash
# Health check
curl http://localhost:8000/health

# API documentation
open http://localhost:8000/docs
```

---

## API Endpoints Overview

### PostgreSQL Module (`/api/v1/postgres/*`)
- ORM Endpoints: User CRUD operations
- Raw SQL Endpoint: Direct PostgreSQL queries
- Features: Filtering, pagination, statistics

### MySQL Module (`/api/v1/mysql/*`)
- ORM Endpoints: Product and Order management
- Raw SQL Endpoints: Complex queries with JOINs
- Features: Transactions, relationships, raw SQL performance

### Redis Module (`/api/v1/redis/*`)
- Cache Endpoints: Key-value storage with TTL
- Session Endpoints: User session management
- Features: High-performance caching

### MongoDB Module (`/api/v1/mongodb/*`)
- Logs Endpoints: Structured logging
- Analytics Endpoints: Event tracking and aggregation
- Features: Document storage, flexible schemas

### Elasticsearch Module (`/api/v1/elasticsearch/*`)
- Index Endpoints: Document storage
- Search Endpoints: Full-text search with highlighting
- Bulk Operations: Mass document operations

---

## Testing Strategy

### Test Categories
```bash
# Unit tests (no external dependencies)
pytest tests/test_* -m unit

# Integration tests (require databases)
pytest tests/test_* -m integration

# End-to-end API tests
./test_all_endpoints.sh

# Database-specific tests
./test_all_databases.sh
```

### Test Structure
- Unit Tests: Business logic without database dependencies
- Integration Tests: Full database operations
- API Tests: End-to-end HTTP request/response testing
- Database Tests: Multi-database functionality verification

---

## Important Files & Structure

### Core Configuration
```
core/
├── config.py      # Settings management (Pydantic Settings)
├── database.py    # Multi-database connection management
├── dependencies.py # FastAPI dependency injection
├── exceptions.py  # Custom exception classes
└── __init__.py
```

### Application Entry Points
```
app.py            # FastAPI application setup
main.py           # Alternative entry point
__init__.py       # Package initialization
```

### Database Modules
Each module follows this pattern:
```
postgres/         # PostgreSQL module
├── models/       # Tortoise ORM models
├── schemas/      # Pydantic API models
├── controllers/  # Business logic
├── services/     # Data access (ORM + Raw SQL)
└── routers/      # FastAPI routes
```

### Testing & Scripts
```
tests/            # Unit and integration tests
scripts/          # Database initialization scripts
test_*.sh         # End-to-end test scripts
curl_examples.sh  # API testing examples
```

---

## Common Issues & Solutions

### 1. Database Connection Issues
Problem: Connection refused errors
Solution:
```bash
# Ensure databases are running
docker-compose ps

# Check database logs
docker-compose logs postgres
docker-compose logs mysql

# Restart services
docker-compose restart postgres mysql
```

### 2. Tortoise ORM Initialization Errors
Problem: Unknown DB scheme: postgresql
Solution: Use postgres:// instead of postgresql:// in URLs

### 3. Pydantic Compatibility Issues
Problem: model_config field conflicts
Solution: The project has been fixed to work with Pydantic v2

### 4. Import Errors
Problem: Missing dependencies
Solution:
```bash
# Reinstall dependencies
poetry install --no-cache
# OR
pip install -r requirements.txt --force-reinstall
```

### 5. Port Conflicts
Problem: Port 8000 already in use
Solution:
```bash
# Use different port
uvicorn main:app --port 8001

# Find process using port
lsof -i :8000
kill -9 <PID>
```

---

## Key Patterns to Understand

### 1. Controller-Service Pattern
```python
# Controller (business logic)
class UserController:
    @staticmethod
    async def create_user(data) -> UserResponse:
        # Validation logic
        existing = await User.get_or_none(email=data.email)
        if existing:
            raise ConflictError("Email exists")

        # Delegate to service
        return await UserService.create_user(data)

# Service (data access)
class UserService:
    @staticmethod
    async def create_user(data) -> User:
        return await User.create(**data.model_dump())
```

### 2. Router Organization
```python
router = APIRouter(
    prefix="/postgres/users",
    tags=["PostgreSQL Users"],
    dependencies=[Depends(get_database_status)]
)

@router.post("/", response_model=UserResponse)
async def create_user(user_data: UserCreate):
    return await UserController.create_user(user_data)
```

### 3. Error Handling Pattern
```python
try:
    user = await User.get(id=user_id)
except DoesNotExist:
    raise NotFoundError(f"User {user_id} not found")
except Exception as e:
    raise ValidationError(f"Database error: {e}")
```

### 4. Pagination Implementation
```python
async def get_users_paginated(filters, pagination):
    query = User.all()
    # Apply filters...

    total = await query.count()
    users = await query.offset(offset).limit(page_size)

    return UserListResponse(
        items=users,
        total=total,
        page=pagination.page,
        # ... pagination metadata
    )
```

---

## What to Focus On First

### For New Contributors:
1. Start with health check: GET /health
2. Explore API docs: http://localhost:8000/docs
3. Test simple endpoints: PostgreSQL user CRUD
4. Run the test scripts: ./test_all_databases.sh

### For Database Experts:
1. Compare ORM vs Raw SQL: Check both approaches in MySQL module
2. Study transactions: Order creation in MySQL
3. Examine caching patterns: Redis session management

### For API Developers:
1. Review router patterns: How endpoints are organized
2. Study error handling: Custom exceptions and responses
3. Understand pagination: Consistent across all list endpoints

---

## Support & Resources

### Key Files to Reference:
- README.md: Project overview and setup
- RUNNING.md: Detailed running instructions
- app.py: FastAPI application structure
- core/database.py: Multi-database management
- curl_examples.sh: Complete API testing examples

### Testing Commands:
```bash
# Quick health check
curl http://localhost:8000/health

# Run all tests
./test_all_endpoints.sh

# View API documentation
open http://localhost:8000/docs
```

---