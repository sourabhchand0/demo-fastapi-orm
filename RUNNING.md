# Running and Testing Demo FastAPI ORM

This guide explains how to run and test the FastAPI multi-database ORM demo.

## Prerequisites

- Docker and Docker Compose installed
- Python 3.11+ installed
- Poetry installed (or pip)

## Quick Start

### 1. Start All Database Services

Start all required databases using Docker Compose:

```bash
# Start all database services (PostgreSQL, MySQL, Redis, MongoDB, Elasticsearch)
docker-compose up -d postgres mysql redis mongodb elasticsearch

# Check that all services are healthy
docker-compose ps
```

Wait for all services to show "healthy" status (this may take 1-2 minutes).

### 2. Set Up Python Environment

```bash
# Install dependencies using Poetry (recommended)
poetry install

# OR using pip
pip install -r requirements.txt  # If you have requirements.txt
# OR install from pyproject.toml
pip install -e .
```

### 3. Configure Environment Variables

The application uses environment variables for configuration. The Docker Compose setup provides these automatically, but for local development, you may need to set them manually:

**Required environment variables:**
```bash
export POSTGRES_URL="postgres://wi_orm:wi_orm_password@localhost:5432/wi_orm_demo"
export MYSQL_URL="mysql://wi_orm:wi_orm_password@localhost:3306/wi_orm_demo"
export REDIS_URL="redis://localhost:6379/0"
export MONGODB_URL="mongodb://wi_orm:password@localhost:27017/wi_orm_demo?authSource=admin"
export ELASTICSEARCH_URL="http://localhost:9200"
```

**Optional environment variables:**

```bash
DEBUG=true
SECRET_KEY=dev-secret-key-change-in-production
API_V1_PREFIX=/api/v1

# Database URLs (already configured for docker-compose)
POSTGRES_URL=postgresql://wi_orm:password@localhost:5432/wi_orm_demo
MYSQL_URL=mysql://wi_orm:password@localhost:3306/wi_orm_demo
REDIS_URL=redis://localhost:6379/0
MONGODB_URL=mongodb://localhost:27017/wi_orm_demo
ELASTICSEARCH_URL=http://localhost:9200
```

### 4. Run the Application

```bash
# Using uvicorn directly
uvicorn main:app --reload --host 0.0.0.0 --port 8000

# OR using the main.py entry point
python main.py

# OR using Poetry
poetry run uvicorn main:app --reload
```

The application will start on `http://localhost:8000`

### 5. Access API Documentation

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **Health Check**: http://localhost:8000/health
- **OpenAPI JSON**: http://localhost:8000/api/v1/openapi.json

## Testing the API Endpoints

### Using cURL

#### PostgreSQL - User CRUD

```bash
# Create a user
curl -X POST "http://localhost:8000/api/v1/postgres/users/" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "John Doe",
    "email": "john@example.com",
    "age": 30,
    "is_active": true
  }'

# List users
curl "http://localhost:8000/api/v1/postgres/users/?page=1&page_size=10"

# Get user by ID
curl "http://localhost:8000/api/v1/postgres/users/1"

# Update user
curl -X PUT "http://localhost:8000/api/v1/postgres/users/1" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "John Updated",
    "age": 31
  }'

# Delete user
curl -X DELETE "http://localhost:8000/api/v1/postgres/users/1"
```

#### MySQL - Product CRUD

```bash
# Create a product
curl -X POST "http://localhost:8000/api/v1/mysql/products/" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Laptop",
    "description": "High-performance laptop",
    "price": 999.99,
    "stock_quantity": 10,
    "category": "Electronics",
    "is_active": true
  }'

# List products
curl "http://localhost:8000/api/v1/mysql/products/?page=1&page_size=10"

# Create an order with items (transactional)
curl -X POST "http://localhost:8000/api/v1/mysql/orders/" \
  -H "Content-Type: application/json" \
  -d '{
    "customer_name": "Jane Doe",
    "customer_email": "jane@example.com",
    "status": "pending",
    "items": [
      {
        "product_id": 1,
        "quantity": 2,
        "unit_price": 999.99
      }
    ]
  }'
```

#### Redis - Cache and Sessions

```bash
# Set cache value
curl -X POST "http://localhost:8000/api/v1/redis/cache/mykey?ttl=3600" \
  -H "Content-Type: application/json" \
  -d '"my cached value"'

# Get cache value
curl "http://localhost:8000/api/v1/redis/cache/mykey"

# Create session
curl -X POST "http://localhost:8000/api/v1/redis/session/?ttl=3600" \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "123",
    "username": "johndoe"
  }'

# Get session
curl "http://localhost:8000/api/v1/redis/session/{session_id}"
```

#### MongoDB - Logs and Analytics

```bash
# Create log entry
curl -X POST "http://localhost:8000/api/v1/mongodb/logs/" \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "user_123",
    "level": "INFO",
    "message": "User logged in",
    "metadata": {"ip": "192.168.1.1"}
  }'

# Query logs
curl "http://localhost:8000/api/v1/mongodb/logs/?level=INFO&limit=10"

# Create analytics event
curl -X POST "http://localhost:8000/api/v1/mongodb/analytics/" \
  -H "Content-Type: application/json" \
  -d '{
    "event_type": "page_view",
    "user_id": "user_123",
    "properties": {"page": "/home"}
  }'

# Aggregate analytics
curl "http://localhost:8000/api/v1/mongodb/analytics/?group_by=hour"
```

#### Elasticsearch - Search

```bash
# Index a document
curl -X POST "http://localhost:8000/api/v1/elasticsearch/index/" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Introduction to FastAPI",
    "content": "FastAPI is a modern web framework for building APIs",
    "category": "tutorial",
    "tags": ["python", "fastapi", "api"]
  }'

# Search documents
curl -X POST "http://localhost:8000/api/v1/elasticsearch/search/" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "FastAPI",
    "size": 10,
    "highlight": true
  }'

# Bulk index documents
curl -X POST "http://localhost:8000/api/v1/elasticsearch/bulk/" \
  -H "Content-Type: application/json" \
  -d '[
    {
      "title": "Document 1",
      "content": "Content 1",
      "category": "docs"
    },
    {
      "title": "Document 2",
      "content": "Content 2",
      "category": "docs"
    }
  ]'

# Get aggregations
curl "http://localhost:8000/api/v1/elasticsearch/agg/"
```

### Using Python Requests

Create a test script `test_api.py`:

```python
import requests

BASE_URL = "http://localhost:8000/api/v1"

# Test PostgreSQL
response = requests.post(f"{BASE_URL}/postgres/users/", json={
    "name": "Test User",
    "email": "test@example.com",
    "age": 25
})
print("Create User:", response.json())

# Test MySQL
response = requests.post(f"{BASE_URL}/mysql/products/", json={
    "name": "Test Product",
    "price": 99.99,
    "stock_quantity": 5
})
print("Create Product:", response.json())

# Test Redis
response = requests.post(f"{BASE_URL}/redis/cache/testkey?ttl=60", json="test value")
print("Set Cache:", response.json())

# Test MongoDB
response = requests.post(f"{BASE_URL}/mongodb/logs/", json={
    "level": "INFO",
    "message": "Test log entry"
})
print("Create Log:", response.json())

# Test Elasticsearch
response = requests.post(f"{BASE_URL}/elasticsearch/index/", json={
    "title": "Test Document",
    "content": "This is a test document"
})
print("Index Document:", response.json())
```

Run it:
```bash
python test_api.py
```

## Running Tests

### Unit Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=. --cov-report=html

# Run specific test file
pytest tests/test_postgres_user_api.py

# Run tests for specific database
pytest -m postgres
pytest -m mysql
pytest -m redis
pytest -m mongodb
pytest -m elasticsearch

# Run with verbose output
pytest -v

# Run with output
pytest -s
```

### Integration Tests

```bash
# Run integration tests
pytest -m integration

# Run end-to-end tests
pytest -m e2e
```

### Test Coverage

```bash
# Generate coverage report
pytest --cov=. --cov-report=term-missing --cov-report=html

# View HTML coverage report
open htmlcov/index.html  # macOS
# OR
xdg-open htmlcov/index.html  # Linux
```

## Using Docker Compose (Full Stack)

Run everything together:

```bash
# Start all services including the app
docker-compose up

# Start in detached mode
docker-compose up -d

# View logs
docker-compose logs -f demo-fastapi-orm

# Stop all services
docker-compose down

# Stop and remove volumes (clean slate)
docker-compose down -v
```

## Database Management

### PostgreSQL

```bash
# Connect to PostgreSQL
docker-compose exec postgres psql -U wi_orm -d wi_orm_demo

# List tables
\dt

# Query users
SELECT * FROM users;
```

### MySQL

```bash
# Connect to MySQL
docker-compose exec mysql mysql -u wi_orm -ppassword wi_orm_demo

# List tables
SHOW TABLES;

# Query products
SELECT * FROM products;
```

### Redis

```bash
# Connect to Redis CLI
docker-compose exec redis redis-cli

# List keys
KEYS *

# Get value
GET session:abc123
```

### MongoDB

```bash
# Connect to MongoDB shell
docker-compose exec mongodb mongosh -u wi_orm -p password

# List databases
show dbs

# Use database
use wi_orm_demo

# Query logs
db.logs.find().pretty()
```

### Elasticsearch

```bash
# Check cluster health
curl http://localhost:9200/_cluster/health

# List indices
curl http://localhost:9200/_cat/indices

# Search
curl http://localhost:9200/wi_orm_documents/_search?q=FastAPI
```

## Troubleshooting

### Database Connection Issues

1. **Check if databases are running:**
   ```bash
   docker-compose ps
   ```

2. **Check database logs:**
   ```bash
   docker-compose logs postgres
   docker-compose logs mysql
   docker-compose logs redis
   docker-compose logs mongodb
   docker-compose logs elasticsearch
   ```

3. **Restart a specific service:**
   ```bash
   docker-compose restart postgres
   ```

### Application Issues

1. **Check application logs:**
   ```bash
   # If running directly
   # Check terminal output

   # If running in Docker
   docker-compose logs demo-fastapi-orm
   ```

2. **Verify environment variables:**
   ```bash
   # Check .env file exists
   cat .env
   ```

3. **Test database connections:**
   ```bash
   # Test PostgreSQL
   docker-compose exec postgres psql -U wi_orm -d wi_orm_demo -c "SELECT 1;"

   # Test Redis
   docker-compose exec redis redis-cli ping
   ```

### Common Issues

**Issue**: `Connection refused` errors
- **Solution**: Ensure all database containers are healthy before starting the app

**Issue**: `ModuleNotFoundError`
- **Solution**: Install dependencies: `poetry install` or `pip install -e .`

**Issue**: Port already in use
- **Solution**: Change port in docker-compose.yml or stop conflicting services

**Issue**: Tortoise ORM schema generation fails
- **Solution**: Ensure database is accessible and credentials are correct

## Performance Testing

### Using Apache Bench (ab)

```bash
# Install ab (if not installed)
# macOS: brew install httpd
# Linux: apt-get install apache2-utils

# Test GET endpoint
ab -n 1000 -c 10 http://localhost:8000/api/v1/postgres/users/

# Test POST endpoint
ab -n 100 -c 5 -p post_data.json -T application/json \
  http://localhost:8000/api/v1/postgres/users/
```

### Using wrk

```bash
# Install wrk
# macOS: brew install wrk
# Linux: apt-get install wrk

# Test GET endpoint
wrk -t4 -c100 -d30s http://localhost:8000/api/v1/postgres/users/
```

## Next Steps

1. **Explore API Documentation**: Visit http://localhost:8000/docs
2. **Run Test Suite**: `pytest`
3. **Review Code**: Check individual module implementations
4. **Extend Functionality**: Add more endpoints or features
5. **Production Setup**: Configure for production deployment

## Additional Resources

- FastAPI Documentation: https://fastapi.tiangolo.com/
- Tortoise ORM Documentation: https://tortoise.github.io/
- Redis Python Client: https://redis-py.readthedocs.io/
- Motor (MongoDB): https://motor.readthedocs.io/
- Elasticsearch Python Client: https://elasticsearch-py.readthedocs.io/
