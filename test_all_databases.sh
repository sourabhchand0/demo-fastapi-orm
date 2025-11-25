#!/bin/bash

# Comprehensive test script for Demo FastAPI ORM
# Tests PostgreSQL, MySQL, MongoDB, Redis, and Elasticsearch APIs

BASE_URL="http://localhost:8000/api/v1"
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo "=========================================="
echo "Testing All Databases - Demo FastAPI ORM"
echo "=========================================="
echo ""

# Test counter
PASSED=0
FAILED=0

# Function to test endpoint
test_endpoint() {
    local method=$1
    local endpoint=$2
    local data=$3
    local description=$4
    
    echo -n "Testing: $description ... "
    
    if [ "$method" = "GET" ]; then
        response=$(curl -s -w "\n%{http_code}" "$BASE_URL$endpoint")
    elif [ "$method" = "DELETE" ]; then
        response=$(curl -s -w "\n%{http_code}" -X DELETE "$BASE_URL$endpoint")
    else
        response=$(curl -s -w "\n%{http_code}" -X "$method" \
            -H "Content-Type: application/json" \
            -d "$data" \
            "$BASE_URL$endpoint")
    fi
    
    http_code=$(echo "$response" | tail -n1)
    body=$(echo "$response" | sed '$d')
    
    if [ "$http_code" -ge 200 ] && [ "$http_code" -lt 300 ]; then
        echo -e "${GREEN}✓ PASS${NC} (HTTP $http_code)"
        ((PASSED++))
        return 0
    else
        echo -e "${RED}✗ FAIL${NC} (HTTP $http_code)"
        echo "  Response: $body" | head -c 200
        echo ""
        ((FAILED++))
        return 1
    fi
}

# ==========================================
# PostgreSQL Tests
# ==========================================
echo -e "${YELLOW}=== PostgreSQL Tests ===${NC}"

# Create user with unique email (using timestamp)
TIMESTAMP=$(date +%s)
USER_DATA="{\"name\":\"Test User\",\"email\":\"test${TIMESTAMP}@example.com\",\"age\":25}"
test_endpoint "POST" "/postgres/users/" "$USER_DATA" "Create PostgreSQL User"

# Get user ID from response (if available)
USER_ID=$(curl -s -X POST -H "Content-Type: application/json" \
    -d "{\"name\":\"Get User Test\",\"email\":\"getuser${TIMESTAMP}@example.com\",\"age\":30}" \
    "$BASE_URL/postgres/users/" | python3 -c "import sys, json; print(json.load(sys.stdin).get('id', ''))" 2>/dev/null)

# List users
test_endpoint "GET" "/postgres/users/" "" "List PostgreSQL Users"

# Get user by ID (if we have a valid ID)
if [ ! -z "$USER_ID" ] && [ "$USER_ID" != "None" ]; then
    test_endpoint "GET" "/postgres/users/$USER_ID" "" "Get PostgreSQL User by ID"
fi

# Get stats
test_endpoint "GET" "/postgres/users/stats/" "" "Get PostgreSQL User Stats"

echo ""

# ==========================================
# MySQL Product Tests
# ==========================================
echo -e "${YELLOW}=== MySQL Product Tests ===${NC}"

# Create product
PRODUCT_DATA='{"name":"Test Product","description":"Test Description","price":99.99,"stock_quantity":100,"category":"Test","is_active":true}'
test_endpoint "POST" "/mysql/products/" "$PRODUCT_DATA" "Create MySQL Product"

# Get product ID
PRODUCT_ID=$(curl -s -X POST -H "Content-Type: application/json" \
    -d '{"name":"Get Product Test","description":"Test","price":49.99,"stock_quantity":50,"category":"Test","is_active":true}' \
    "$BASE_URL/mysql/products/" | python3 -c "import sys, json; print(json.load(sys.stdin).get('id', ''))" 2>/dev/null)

# List products
test_endpoint "GET" "/mysql/products/" "" "List MySQL Products"

# Get product by ID
if [ ! -z "$PRODUCT_ID" ] && [ "$PRODUCT_ID" != "None" ]; then
    test_endpoint "GET" "/mysql/products/$PRODUCT_ID" "" "Get MySQL Product by ID"
fi

echo ""

# ==========================================
# MySQL Order Tests
# ==========================================
echo -e "${YELLOW}=== MySQL Order Tests ===${NC}"

# Create a product specifically for order testing (with sufficient stock)
ORDER_PRODUCT_DATA='{"name":"Order Test Product","description":"Product for order testing","price":49.99,"stock_quantity":100,"category":"Test","is_active":true}'
ORDER_PRODUCT_RESPONSE=$(curl -s -X POST -H "Content-Type: application/json" -d "$ORDER_PRODUCT_DATA" "$BASE_URL/mysql/products/")
ORDER_PRODUCT_ID=$(echo "$ORDER_PRODUCT_RESPONSE" | python3 -c "import sys, json; print(json.load(sys.stdin).get('id', '2'))" 2>/dev/null || echo "2")

# Create order using the product we just created
ORDER_DATA="{\"customer_name\":\"Order Test Customer\",\"customer_email\":\"order${TIMESTAMP}@example.com\",\"status\":\"pending\",\"items\":[{\"product_id\":$ORDER_PRODUCT_ID,\"quantity\":2,\"unit_price\":49.99}]}"
test_endpoint "POST" "/mysql/orders/" "$ORDER_DATA" "Create MySQL Order"

# Get order ID
ORDER_ID=$(curl -s -X POST -H "Content-Type: application/json" \
    -d "$ORDER_DATA" \
    "$BASE_URL/mysql/orders/" | python3 -c "import sys, json; print(json.load(sys.stdin).get('id', ''))" 2>/dev/null)

# List orders
test_endpoint "GET" "/mysql/orders/" "" "List MySQL Orders"

# Get order by ID
if [ ! -z "$ORDER_ID" ] && [ "$ORDER_ID" != "None" ]; then
    test_endpoint "GET" "/mysql/orders/$ORDER_ID" "" "Get MySQL Order by ID"
fi

echo ""

# ==========================================
# MongoDB Tests
# ==========================================
echo -e "${YELLOW}=== MongoDB Tests ===${NC}"

# Create log
LOG_DATA='{"level":"INFO","message":"Test log entry","service":"test-service","metadata":{"key":"value"}}'
test_endpoint "POST" "/mongodb/logs/" "$LOG_DATA" "Create MongoDB Log"

# Get logs
test_endpoint "GET" "/mongodb/logs/" "" "Get MongoDB Logs"

# Create analytics event
ANALYTICS_DATA='{"event_type":"page_view","user_id":"test_user_123","properties":{"page":"/test","duration":30}}'
test_endpoint "POST" "/mongodb/analytics/" "$ANALYTICS_DATA" "Create MongoDB Analytics Event"

# Get analytics
test_endpoint "GET" "/mongodb/analytics/" "" "Get MongoDB Analytics"

echo ""

# ==========================================
# Redis Cache Tests
# ==========================================
echo -e "${YELLOW}=== Redis Cache Tests ===${NC}"

# Set cache
CACHE_DATA='{"key":"test_key","value":"test_value","ttl":300}'
test_endpoint "POST" "/redis/cache/" "$CACHE_DATA" "Set Redis Cache"

# Get cache
test_endpoint "GET" "/redis/cache/test_key" "" "Get Redis Cache"

# Delete cache
test_endpoint "DELETE" "/redis/cache/test_key" "" "Delete Redis Cache"

echo ""

# ==========================================
# Redis Session Tests
# ==========================================
echo -e "${YELLOW}=== Redis Session Tests ===${NC}"

# Create session (using query parameters)
echo -n "Testing: Create Redis Session ... "
SESSION_RESPONSE=$(curl -s -X POST "$BASE_URL/redis/sessions/?user_id=user123&username=testuser&ttl=3600")
SESSION_HTTP_CODE=$(curl -s -o /dev/null -w "%{http_code}" -X POST "$BASE_URL/redis/sessions/?user_id=user123&username=testuser&ttl=3600")
if [ "$SESSION_HTTP_CODE" -ge 200 ] && [ "$SESSION_HTTP_CODE" -lt 300 ]; then
    echo -e "${GREEN}✓ PASS${NC} (HTTP $SESSION_HTTP_CODE)"
    ((PASSED++))
    SESSION_ID=$(echo "$SESSION_RESPONSE" | python3 -c "import sys, json; print(json.load(sys.stdin).get('session_id', ''))" 2>/dev/null)
    if [ ! -z "$SESSION_ID" ] && [ "$SESSION_ID" != "None" ]; then
        test_endpoint "GET" "/redis/sessions/$SESSION_ID" "" "Get Redis Session"
    fi
else
    echo -e "${RED}✗ FAIL${NC} (HTTP $SESSION_HTTP_CODE)"
    ((FAILED++))
fi

echo ""

# ==========================================
# Elasticsearch Tests
# ==========================================
echo -e "${YELLOW}=== Elasticsearch Tests ===${NC}"
echo "Note: Elasticsearch may not be available (ARM64 compatibility issue)"

# Index document (using correct SearchDocument structure)
INDEX_DATA='{"title":"Test Document","content":"This is a test document for Elasticsearch","category":"test","tags":["test","demo"]}'
test_endpoint "POST" "/elasticsearch/index/" "$INDEX_DATA" "Index Elasticsearch Document"

# Search documents (using correct SearchQuery structure)
SEARCH_DATA='{"query":"test","size":10}'
test_endpoint "POST" "/elasticsearch/search/" "$SEARCH_DATA" "Search Elasticsearch Documents"

# Get aggregations
test_endpoint "GET" "/elasticsearch/agg/" "" "Get Elasticsearch Aggregations"

echo ""

# ==========================================
# Summary
# ==========================================
echo "=========================================="
echo "Test Summary"
echo "=========================================="
echo -e "${GREEN}Passed: $PASSED${NC}"
echo -e "${RED}Failed: $FAILED${NC}"
echo "Total: $((PASSED + FAILED))"
echo ""

if [ $FAILED -eq 0 ]; then
    echo -e "${GREEN}All tests passed! ✓${NC}"
    exit 0
else
    echo -e "${RED}Some tests failed! ✗${NC}"
    exit 1
fi

