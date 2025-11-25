#!/bin/bash
# Curl Examples for WI ORM MS API
# Base URL - adjust if running on different host/port
BASE_URL="http://localhost:8000"
API_V1="${BASE_URL}/api/v1"

echo "=== WI ORM MS API - Curl Examples ==="
echo ""

# Health Check
echo "# Health Check"
echo "curl -X GET ${BASE_URL}/health"
echo ""

# Root Endpoint
echo "# Root Endpoint"
echo "curl -X GET ${BASE_URL}/"
echo ""

# ============================================
# POSTGRESQL USER ENDPOINTS
# ============================================
echo "=== POSTGRESQL USER ENDPOINTS ==="
echo ""

# Create User
echo "# Create a new user"
echo "curl -X POST ${API_V1}/postgres/users \\"
echo "  -H 'Content-Type: application/json' \\"
echo "  -d '{"
echo "    \"name\": \"John Doe\","
echo "    \"email\": \"john.doe@example.com\","
echo "    \"age\": 30,"
echo "    \"is_active\": true"
echo "  }'"
echo ""

# Get All Users (Paginated)
echo "# Get all users (paginated)"
echo "curl -X GET '${API_V1}/postgres/users?page=1&page_size=10'"
echo ""

# Get Users with Filters
echo "# Get users with filters"
echo "curl -X GET '${API_V1}/postgres/users?name_contains=John&age_min=25&age_max=35&is_active=true&page=1&page_size=10'"
echo ""

# Get User by ID
echo "# Get user by ID (replace {user_id} with actual ID)"
echo "curl -X GET ${API_V1}/postgres/users/1"
echo ""

# Update User
echo "# Update a user (replace {user_id} with actual ID)"
echo "curl -X PUT ${API_V1}/postgres/users/1 \\"
echo "  -H 'Content-Type: application/json' \\"
echo "  -d '{"
echo "    \"name\": \"John Updated\","
echo "    \"age\": 31"
echo "  }'"
echo ""

# Delete User
echo "# Delete a user (replace {user_id} with actual ID)"
echo "curl -X DELETE ${API_V1}/postgres/users/1"
echo ""

# Get User Statistics
echo "# Get user statistics"
echo "curl -X GET ${API_V1}/postgres/users/stats/"
echo ""

# ============================================
# MYSQL PRODUCT ENDPOINTS (ORM + Raw SQL)
# ============================================
echo "=== MYSQL PRODUCT ENDPOINTS (ORM + Raw SQL) ==="
echo ""

# Create Product
echo "# Create a new product"
echo "curl -X POST ${API_V1}/mysql/products \\"
echo "  -H 'Content-Type: application/json' \\"
echo "  -d '{"
echo "    \"name\": \"Laptop\","
echo "    \"description\": \"High-performance laptop\","
echo "    \"price\": 1299.99,"
echo "    \"stock_quantity\": 10,"
echo "    \"category\": \"Electronics\","
echo "    \"is_active\": true"
echo "  }'"
echo ""

# Get All Products (Paginated)
echo "# Get all products (paginated)"
echo "curl -X GET '${API_V1}/mysql/products?page=1&page_size=10'"
echo ""

# Get Products by Category
echo "# Get products by category"
echo "curl -X GET '${API_V1}/mysql/products?category=Electronics&page=1&page_size=10'"
echo ""

# Get Products by Active Status
echo "# Get active products only"
echo "curl -X GET '${API_V1}/mysql/products?is_active=true&page=1&page_size=10'"
echo ""

# Get Product by ID
echo "# Get product by ID (replace {product_id} with actual ID)"
echo "curl -X GET ${API_V1}/mysql/products/1"
echo ""

# Update Product
echo "# Update a product (replace {product_id} with actual ID)"
echo "curl -X PUT ${API_V1}/mysql/products/1 \\"
echo "  -H 'Content-Type: application/json' \\"
echo "  -d '{"
echo "    \"name\": \"Updated Laptop\","
echo "    \"price\": 1199.99,"
echo "    \"stock_quantity\": 15"
echo "  }'"
echo ""

# Delete Product
echo "# Delete a product (replace {product_id} with actual ID)"
echo "curl -X DELETE ${API_V1}/mysql/products/1"
echo ""

# ============================================
# MYSQL ORDER ENDPOINTS (ORM + Raw SQL)
# ============================================
echo "=== MYSQL ORDER ENDPOINTS (ORM + Raw SQL) ==="
echo ""

# Create Order
echo "# Create a new order"
echo "curl -X POST ${API_V1}/mysql/orders \\"
echo "  -H 'Content-Type: application/json' \\"
echo "  -d '{"
echo "    \"customer_name\": \"John Doe\","
echo "    \"customer_email\": \"john.doe@example.com\","
echo "    \"status\": \"pending\","
echo "    \"items\": ["
echo "      {"
echo "        \"product_id\": 1,"
echo "        \"quantity\": 2,"
echo "        \"unit_price\": 1299.99"
echo "      }"
echo "    ]"
echo "  }'"
echo ""

# Get All Orders (Paginated)
echo "# Get all orders (paginated)"
echo "curl -X GET '${API_V1}/mysql/orders?page=1&page_size=10'"
echo ""

# Get Orders by Status
echo "# Get orders by status"
echo "curl -X GET '${API_V1}/mysql/orders?status=pending&page=1&page_size=10'"
echo ""

# Get Order by ID
echo "# Get order by ID (replace {order_id} with actual ID)"
echo "curl -X GET ${API_V1}/mysql/orders/1"
echo ""

# Update Order
echo "# Update an order (replace {order_id} with actual ID)"
echo "curl -X PUT ${API_V1}/mysql/orders/1 \\"
echo "  -H 'Content-Type: application/json' \\"
echo "  -d '{"
echo "    \"status\": \"completed\""
echo "  }'"
echo ""

# ============================================
# MYSQL RAW SQL QUERY ENDPOINTS
# ============================================
echo "=== MYSQL RAW SQL QUERY ENDPOINTS ==="
echo ""

# Execute Raw SQL Query (MySQL)
echo "# Execute raw SQL query on MySQL"
echo "curl -X POST ${API_V1}/mysql/sql/query/ \\"
echo "  -H 'Content-Type: application/json' \\"
echo "  -d '{"
echo "    \"query\": \"SELECT id, name, price FROM products WHERE price > %s LIMIT 5\","
echo "    \"params\": [100],"
echo "    \"max_rows\": 10"
echo "  }'"
echo ""

# ============================================
# POSTGRESQL RAW SQL QUERY ENDPOINTS
# ============================================
echo "=== POSTGRESQL RAW SQL QUERY ENDPOINTS ==="
echo ""

# Execute Raw SQL Query (PostgreSQL)
echo "# Execute raw SQL query on PostgreSQL"
echo "curl -X POST ${API_V1}/postgres/sql/query/ \\"
echo "  -H 'Content-Type: application/json' \\"
echo "  -d '{"
echo "    \"query\": \"SELECT id, name, email FROM users WHERE age > \$1 LIMIT 5\","
echo "    \"params\": [25],"
echo "    \"max_rows\": 10"
echo "  }'"
echo ""

# ============================================
# REDIS CACHE ENDPOINTS
# ============================================
echo "=== REDIS CACHE ENDPOINTS ==="
echo ""

# Set Cache
echo "# Set a cache value"
echo "curl -X POST ${API_V1}/redis/cache/ \\"
echo "  -H 'Content-Type: application/json' \\"
echo "  -d '{"
echo "    \"key\": \"user:123\","
echo "    \"value\": \"JohnDoe\","
echo "    \"ttl\": 300"
echo "  }'"
echo ""

# Get Cache
echo "# Get a cache value (replace {key} with actual key)"
echo "curl -X GET ${API_V1}/redis/cache/user:123"
echo ""

# Delete Cache
echo "# Delete a cache value (replace {key} with actual key)"
echo "curl -X DELETE ${API_V1}/redis/cache/user:123"
echo ""

# ============================================
# REDIS SESSION ENDPOINTS
# ============================================
echo "=== REDIS SESSION ENDPOINTS ==="
echo ""

# Create Session
echo "# Create a new session"
echo "curl -X POST '${API_V1}/redis/sessions/?user_id=123&username=johndoe&ttl=3600'"
echo ""

# Get Session
echo "# Get session data (replace {session_id} with actual session ID)"
echo "curl -X GET ${API_V1}/redis/sessions/{session_id}"
echo ""

# Update Session
echo "# Update session data (replace {session_id} with actual session ID)"
echo "curl -X PUT '${API_V1}/redis/sessions/{session_id}?user_id=123&username=johndoe'"
echo ""

# Delete Session
echo "# Delete a session (replace {session_id} with actual session ID)"
echo "curl -X DELETE ${API_V1}/redis/sessions/{session_id}"
echo ""

# ============================================
# MONGODB LOG ENDPOINTS
# ============================================
echo "=== MONGODB LOG ENDPOINTS ==="
echo ""

# Create Log Entry
echo "# Create a log entry"
echo "curl -X POST ${API_V1}/mongodb/logs/ \\"
echo "  -H 'Content-Type: application/json' \\"
echo "  -d '{"
echo "    \"user_id\": \"123\","
echo "    \"level\": \"INFO\","
echo "    \"message\": \"User logged in\","
echo "    \"metadata\": {"
echo "      \"ip\": \"192.168.1.1\","
echo "      \"browser\": \"Chrome\""
echo "    }"
echo "  }'"
echo ""

# Get Logs
echo "# Get logs with filters"
echo "curl -X GET '${API_V1}/mongodb/logs/?user_id=123&level=INFO&limit=100'"
echo ""

# ============================================
# MONGODB ANALYTICS ENDPOINTS
# ============================================
echo "=== MONGODB ANALYTICS ENDPOINTS ==="
echo ""

# Create Analytics Event
echo "# Create an analytics event"
echo "curl -X POST ${API_V1}/mongodb/analytics/ \\"
echo "  -H 'Content-Type: application/json' \\"
echo "  -d '{"
echo "    \"event_type\": \"page_view\","
echo "    \"user_id\": \"123\","
echo "    \"session_id\": \"session_abc\","
echo "    \"properties\": {"
echo "      \"page\": \"/home\","
echo "      \"duration\": 45"
echo "    }"
echo "  }'"
echo ""

# Aggregate Analytics
echo "# Aggregate analytics data"
echo "curl -X GET '${API_V1}/mongodb/analytics/?event_type=page_view&group_by=hour'"
echo ""

# ============================================
# ELASTICSEARCH SEARCH ENDPOINTS
# ============================================
echo "=== ELASTICSEARCH SEARCH ENDPOINTS ==="
echo ""

# Index Document
echo "# Index a document"
echo "curl -X POST ${API_V1}/elasticsearch/index/ \\"
echo "  -H 'Content-Type: application/json' \\"
echo "  -d '{"
echo "    \"title\": \"Introduction to FastAPI\","
echo "    \"content\": \"FastAPI is a modern web framework...\","
echo "    \"category\": \"Technology\","
echo "    \"tags\": [\"python\", \"web\", \"api\"]"
echo "  }'"
echo ""

# Search Documents
echo "# Search documents"
echo "curl -X POST ${API_V1}/elasticsearch/search/ \\"
echo "  -H 'Content-Type: application/json' \\"
echo "  -d '{"
echo "    \"query\": \"FastAPI\","
echo "    \"category\": \"Technology\","
echo "    \"size\": 10,"
echo "    \"from\": 0,"
echo "    \"highlight\": true"
echo "  }'"
echo ""

# Bulk Index Documents
echo "# Bulk index documents"
echo "curl -X POST ${API_V1}/elasticsearch/bulk/ \\"
echo "  -H 'Content-Type: application/json' \\"
echo "  -d '["
echo "    {"
echo "      \"title\": \"Document 1\","
echo "      \"content\": \"Content 1\","
echo "      \"category\": \"Tech\""
echo "    },"
echo "    {"
echo "      \"title\": \"Document 2\","
echo "      \"content\": \"Content 2\","
echo "      \"category\": \"Tech\""
echo "    }"
echo "  ]'"
echo ""

# Get Aggregations
echo "# Get aggregations and analytics"
echo "curl -X GET ${API_V1}/elasticsearch/agg/"
echo ""

# ============================================
# READY-TO-USE EXAMPLES (Uncomment to use)
# ============================================
echo ""
echo "=== READY-TO-USE EXAMPLES ==="
echo ""

cat << 'EOF'
# 1. Health Check
curl -X GET http://localhost:8000/health

# 2. Create a PostgreSQL User
curl -X POST http://localhost:8000/api/v1/postgres/users \
  -H 'Content-Type: application/json' \
  -d '{
    "name": "Jane Smith",
    "email": "jane.smith@example.com",
    "age": 28,
    "is_active": true
  }'

# 3. Get All Users
curl -X GET 'http://localhost:8000/api/v1/postgres/users?page=1&page_size=10'

# 4. Create a MySQL Product
curl -X POST http://localhost:8000/api/v1/mysql/products \
  -H 'Content-Type: application/json' \
  -d '{
    "name": "MacBook Pro",
    "description": "Apple MacBook Pro 16-inch",
    "price": 2499.99,
    "stock_quantity": 5,
    "category": "Electronics",
    "is_active": true
  }'

# 5. Get All Products
curl -X GET 'http://localhost:8000/api/v1/mysql/products?page=1&page_size=10'

# 6. Create an Order
curl -X POST http://localhost:8000/api/v1/mysql/orders \
  -H 'Content-Type: application/json' \
  -d '{
    "customer_name": "John Doe",
    "customer_email": "john.doe@example.com",
    "status": "pending",
    "items": [
      {
        "product_id": 1,
        "quantity": 1,
        "unit_price": 2499.99
      }
    ]
  }'

# 7. Set Redis Cache
curl -X POST http://localhost:8000/api/v1/redis/cache/ \
  -H 'Content-Type: application/json' \
  -d '{
    "key": "user:123",
    "value": "JohnDoe",
    "ttl": 300
  }'

# 8. Get Redis Cache
curl -X GET http://localhost:8000/api/v1/redis/cache/user:123

# 9. Create MongoDB Log Entry
curl -X POST http://localhost:8000/api/v1/mongodb/logs/ \
  -H 'Content-Type: application/json' \
  -d '{
    "user_id": "123",
    "level": "INFO",
    "message": "User action performed",
    "metadata": {"action": "login"}
  }'

# 10. Search Elasticsearch
curl -X POST http://localhost:8000/api/v1/elasticsearch/search/ \
  -H 'Content-Type: application/json' \
  -d '{
    "query": "FastAPI",
    "size": 10,
    "from": 0
  }'

# 11. Execute Raw SQL Query (MySQL)
curl -X POST http://localhost:8000/api/v1/mysql/sql/query/ \
  -H 'Content-Type: application/json' \
  -d '{
    "query": "SELECT p.id, p.name, p.price, o.customer_name FROM products p LEFT JOIN orders o ON p.id = o.id WHERE p.price > %s LIMIT 3",
    "params": [1000],
    "max_rows": 10
  }'

# 12. Execute Raw SQL Query (PostgreSQL)
curl -X POST http://localhost:8000/api/v1/postgres/sql/query/ \
  -H 'Content-Type: application/json' \
  -d '{
    "query": "SELECT id, name, email, age FROM users WHERE is_active = true AND age > $1 ORDER BY created_at DESC LIMIT 5",
    "params": [20],
    "max_rows": 10
  }'

# 13. Get MySQL Products with Raw SQL
curl -X GET 'http://localhost:8000/api/v1/mysql/products/sql/?page=1&page_size=5&category=Electronics&is_active=true'

# 14. Get MySQL Orders with Raw SQL
curl -X GET 'http://localhost:8000/api/v1/mysql/orders/sql/?page=1&page_size=3&status=pending'

# 15. Create Redis Session
curl -X POST 'http://localhost:8000/api/v1/redis/sessions/?user_id=123&username=johndoe&ttl=3600'
EOF
