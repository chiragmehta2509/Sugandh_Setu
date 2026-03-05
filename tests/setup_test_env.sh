#!/bin/bash
# Setup script for test environment

set -e

echo "Setting up test environment for SugandhSetu Core Module..."

# Colors for output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Check if PostgreSQL is running
echo -e "${YELLOW}Checking PostgreSQL...${NC}"
if pg_isready -q; then
    echo -e "${GREEN}✓ PostgreSQL is running${NC}"
else
    echo -e "${RED}✗ PostgreSQL is not running${NC}"
    echo "Please start PostgreSQL before running tests"
    exit 1
fi

# Check if Redis is running
echo -e "${YELLOW}Checking Redis...${NC}"
if redis-cli ping > /dev/null 2>&1; then
    echo -e "${GREEN}✓ Redis is running${NC}"
else
    echo -e "${RED}✗ Redis is not running${NC}"
    echo "Please start Redis before running tests"
    exit 1
fi

# Set default test environment variables
export TEST_DB_HOST=${TEST_DB_HOST:-localhost}
export TEST_DB_PORT=${TEST_DB_PORT:-5432}
export TEST_DB_NAME=${TEST_DB_NAME:-sugandhsetu_test}
export TEST_DB_USER=${TEST_DB_USER:-test_user}
export TEST_DB_PASSWORD=${TEST_DB_PASSWORD:-test_password}

export TEST_REDIS_HOST=${TEST_REDIS_HOST:-localhost}
export TEST_REDIS_PORT=${TEST_REDIS_PORT:-6379}
export TEST_REDIS_DB=${TEST_REDIS_DB:-1}
export TEST_REDIS_PASSWORD=${TEST_REDIS_PASSWORD:-}

echo -e "${YELLOW}Creating test database user if not exists...${NC}"
psql -U postgres -tc "SELECT 1 FROM pg_user WHERE usename = '${TEST_DB_USER}'" | grep -q 1 || \
    psql -U postgres -c "CREATE USER ${TEST_DB_USER} WITH PASSWORD '${TEST_DB_PASSWORD}'; ALTER USER ${TEST_DB_USER} CREATEDB;"

echo -e "${GREEN}✓ Test database user configured${NC}"

echo -e "${YELLOW}Test environment configuration:${NC}"
echo "  Database: ${TEST_DB_HOST}:${TEST_DB_PORT}/${TEST_DB_NAME}"
echo "  Redis: ${TEST_REDIS_HOST}:${TEST_REDIS_PORT}/${TEST_REDIS_DB}"

echo -e "${GREEN}✓ Test environment setup complete${NC}"
echo ""
echo "You can now run tests with:"
echo "  pytest"
echo "  pytest -m unit"
echo "  pytest -m property"
echo "  pytest --cov=core_module --cov-report=html"
