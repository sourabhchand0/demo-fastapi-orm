# Database Migrations Guide - Demo FastAPI ORM

## Current Migration Approach

### How Migrations Currently Work

The project currently uses **automatic schema generation** via Tortoise ORM:

```python
# In core/database.py
await Tortoise.init(config=config)
await Tortoise.generate_schemas(safe=True)  # ← Current approach
```

**What this does:**
- Automatically creates tables from model definitions on startup
- `safe=True` means it won't drop existing tables or columns
- **Limitation**: Only creates missing tables/columns, doesn't handle:
  - Column type changes
  - Column renames
  - Data migrations
  - Rollbacks

### When Schema Generation Runs

1. **Application Startup**: Every time the FastAPI app starts
2. **Automatic**: No manual migration commands needed
3. **Safe Mode**: Won't modify existing data

## Setting Up Proper Migrations

### Option 1: Aerich (Tortoise ORM Migration Tool) - Recommended

Aerich is Tortoise ORM's official migration tool (similar to Django migrations).

#### Installation

```bash
pip install aerich
# OR
poetry add aerich
```

#### Setup

1. **Initialize Aerich**:
```bash
aerich init -t core.config.TORTOISE_ORM
# This creates:
# - aerich.ini (configuration)
# - migrations/ (migration files directory)
```

2. **Create aerich.ini** (if not auto-generated):
```ini
[aerich]
tortoise_orm = core.config.TORTOISE_ORM
location = ./migrations
src_folder = .
```

3. **Update core/config.py** to export Tortoise config:
```python
# Add to core/config.py
TORTOISE_ORM = {
    "connections": {
        "default": settings.postgres_url,
        "mysql": settings.mysql_url,
    },
    "apps": {
        "postgres": {
            "models": ["postgres.models.user"],
            "default_connection": "default",
        },
        "mysql": {
            "models": ["mysql.models.product"],
            "default_connection": "mysql",
        },
    },
}
```

#### Usage

```bash
# 1. Create initial migration (after model changes)
aerich migrate --name "initial_schema"

# 2. Apply migrations
aerich upgrade

# 3. Rollback (if needed)
aerich downgrade

# 4. Show migration status
aerich history
```

### Option 2: Alembic (SQLAlchemy Migration Tool)

If you want to use Alembic (already in dependencies), you'll need to switch to SQLAlchemy models.

#### Setup

```bash
# Initialize Alembic
alembic init alembic

# Edit alembic/env.py to include your models
# from sqlalchemy.ext.declarative import declarative_base
# Base = declarative_base()
# target_metadata = Base.metadata
```

#### Usage

```bash
# Create migration
alembic revision --autogenerate -m "add_products_table"

# Apply migrations
alembic upgrade head

# Rollback
alembic downgrade -1
```

## Migration Workflow Examples

### Current Workflow (Automatic Schema Generation)

**Pros:**
- ✅ Simple - no migration files to manage
- ✅ Automatic on startup
- ✅ Good for development/prototyping

**Cons:**
- ❌ No version control for schema changes
- ❌ Can't handle complex migrations (renames, data transforms)
- ❌ No rollback capability
- ❌ Not suitable for production

**When to use:**
- Development/Prototyping
- Small projects
- Single developer

### Proper Migration Workflow (Aerich)

**Pros:**
- ✅ Version controlled schema changes
- ✅ Can handle complex migrations
- ✅ Rollback capability
- ✅ Production-ready
- ✅ Team collaboration friendly

**Cons:**
- ⚠️ Requires manual migration creation
- ⚠️ Need to run migrations before deployment

**When to use:**
- Production environments
- Team projects
- Complex schema changes needed

## Example: Adding a New Field

### Current Approach (Automatic)

1. **Add field to model**:
```python
# postgres/models/user.py
class User(models.Model):
    name = fields.CharField(max_length=100)
    email = fields.CharField(max_length=100, unique=True)
    age = fields.IntField(null=True)
    phone = fields.CharField(max_length=20, null=True)  # ← New field
```

2. **Restart application** - schema auto-generates

### Proper Migration Approach (Aerich)

1. **Add field to model** (same as above)

2. **Create migration**:
```bash
aerich migrate --name "add_phone_to_user"
```

3. **Review migration file** (in `migrations/`):
```python
# migrations/models/0_20231124_add_phone_to_user.py
from tortoise import BaseDBAsyncClient

async def upgrade(db: BaseDBAsyncClient) -> str:
    return """
        ALTER TABLE "users" ADD "phone" VARCHAR(20);
    """

async def downgrade(db: BaseDBAsyncClient) -> str:
    return """
        ALTER TABLE "users" DROP COLUMN "phone";
    """
```

4. **Apply migration**:
```bash
aerich upgrade
```

## Multi-Database Migrations

Since this project uses multiple databases (PostgreSQL + MySQL), you need to handle migrations separately:

### Aerich Multi-Database Setup

```python
# core/config.py
TORTOISE_ORM = {
    "connections": {
        "default": settings.postgres_url,
        "mysql": settings.mysql_url,
    },
    "apps": {
        "postgres": {
            "models": ["postgres.models.user"],
            "default_connection": "default",
        },
        "mysql": {
            "models": ["mysql.models.product"],
            "default_connection": "mysql",
        },
    },
}
```

### Running Migrations Per Database

```bash
# Migrate PostgreSQL (default connection)
aerich upgrade

# For MySQL, you may need separate Aerich config or manual SQL
```

**Note**: Aerich primarily works with the "default" connection. For multiple databases, you might need:
- Separate Aerich configs per database
- Or use raw SQL migrations
- Or use Alembic with multiple databases

## Production Migration Strategy

### Recommended Approach

1. **Development**: Use automatic schema generation (`generate_schemas`)
2. **Staging/Production**: Use Aerich migrations

### Deployment Script Example

```bash
#!/bin/bash
# deploy.sh

# 1. Run migrations before starting app
aerich upgrade

# 2. Start application
uvicorn app:app --host 0.0.0.0 --port 8000
```

### CI/CD Integration

```yaml
# .github/workflows/deploy.yml
- name: Run Migrations
  run: |
    aerich upgrade
    
- name: Deploy Application
  run: |
    # Start app
```

## Current Status

**Current Implementation:**
- ✅ Automatic schema generation on startup
- ✅ Works for development
- ⚠️ Not production-ready for complex changes
- ⚠️ No migration history/versioning

**Recommended Next Steps:**
1. Set up Aerich for proper migrations
2. Create initial migration from current schema
3. Switch to migration-based approach for production
4. Keep automatic generation for development (optional)

## Migration Commands Reference

### Aerich Commands

```bash
# 1. Initialize Aerich with Tortoise config
aerich init -t core.config.TORTOISE_ORM --location ./migrations

# 2. Initialize MySQL database
aerich --app mysql init-db

# 3. Create migration for MySQL
aerich --app mysql migrate --name "add_user_field"

# 4. Apply MySQL migrations
aerich --app mysql upgrade

# 5. Rollback last migration (if needed)
aerich --app mysql downgrade

# After upgrade: Start your application
# The database schema is now updated and ready

# 6. Show all migration history
aerich history

# 7. Show latest head versions per app
aerich heads
```

### Alembic Commands (if using SQLAlchemy)

```bash
# Initialize
alembic init alembic

# Create migration
alembic revision --autogenerate -m "description"

# Apply migrations
alembic upgrade head

# Rollback
alembic downgrade -1

# Show history
alembic history

# Show current version
alembic current
```

## Summary

**Current State:**
- Using `Tortoise.generate_schemas(safe=True)` for automatic table creation
- Simple but limited - good for development

**For Production:**
- Set up Aerich for proper migration management
- Create migration files for schema changes
- Enable rollbacks and complex migrations

