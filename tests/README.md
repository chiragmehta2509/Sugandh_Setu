# Testing Infrastructure

This directory contains the comprehensive testing suite for the SugandhSetu Core Module.

## Overview

The testing infrastructure includes:
- **Unit tests**: Test individual components in isolation
- **Property-based tests**: Test universal properties using Hypothesis
- **Integration tests**: Test component interactions
- **Performance tests**: Verify response time and throughput requirements
- **Security tests**: Validate security controls and attack prevention

## Test Configuration

### Pytest Configuration

The test suite is configured via `pytest.ini` with:
- **Coverage reporting**: Enabled with HTML and terminal output
- **Test markers**: Categorize tests (unit, integration, property, performance, security)
- **Hypothesis profiles**: Configure property-based testing iterations

### Hypothesis Configuration

Property-based tests use Hypothesis with three profiles:

1. **default**: 100 examples, 5s deadline (for local development)
2. **ci**: 200 examples, 10s deadline (for continuous integration)
3. **debug**: 10 examples, verbose output (for troubleshooting)

Set the profile via environment variable:
```bash
export HYPOTHESIS_PROFILE=ci
pytest
```

## Test Fixtures

### Database Fixtures

- `test_db_config`: Test database configuration
- `isolated_test_database`: Session-scoped isolated test database
- `db_connection`: Function-scoped database connection
- `db_config`: DatabaseConfig instance for tests

### Redis Fixtures

- `test_redis_config`: Test Redis configuration
- `redis_client`: Redis client with automatic cleanup

### User Fixtures

- `test_user`: Standard farmer user
- `test_admin_user`: Cooperative admin user
- `test_stakeholder_user`: Stakeholder user
- `multiple_test_users`: List of users with different roles

### Data Fixtures

- `encryption_key`: 256-bit encryption key for testing
- `test_session_data`: Sample session data
- `test_analysis_result`: Sample analysis result data

## Running Tests

### Run All Tests
```bash
pytest
```

### Run Specific Test Categories
```bash
# Unit tests only
pytest -m unit

# Property-based tests only
pytest -m property

# Integration tests only
pytest -m integration

# Performance tests only
pytest -m performance

# Security tests only
pytest -m security
```

### Run with Coverage Report
```bash
pytest --cov=core_module --cov-report=html
```

Coverage report will be generated in `htmlcov/index.html`.

### Run Specific Test File
```bash
pytest tests/test_authentication_service.py
```

### Run Specific Test Function
```bash
pytest tests/test_authentication_service.py::test_valid_authentication
```

### Run with Verbose Output
```bash
pytest -v
```

### Run with Hypothesis Debug Profile
```bash
HYPOTHESIS_PROFILE=debug pytest tests/test_validation.py -v
```

## Test Database Setup

### Prerequisites

1. PostgreSQL server running on localhost:5432
2. Test user with database creation privileges:
   ```sql
   CREATE USER test_user WITH PASSWORD 'test_password';
   ALTER USER test_user CREATEDB;
   ```

### Environment Variables

Configure test database via environment variables:
```bash
export TEST_DB_HOST=localhost
export TEST_DB_PORT=5432
export TEST_DB_NAME=sugandhsetu_test
export TEST_DB_USER=test_user
export TEST_DB_PASSWORD=test_password
```

### Isolated Test Database

The `isolated_test_database` fixture:
- Creates a fresh test database before the test session
- Drops the database after all tests complete
- Ensures complete isolation from production data

## Redis Setup

### Prerequisites

1. Redis server running on localhost:6379
2. Test database configured (default: DB 1)

### Environment Variables

Configure test Redis via environment variables:
```bash
export TEST_REDIS_HOST=localhost
export TEST_REDIS_PORT=6379
export TEST_REDIS_DB=1
export TEST_REDIS_PASSWORD=
```

### Redis Cleanup

The `redis_client` fixture:
- Flushes the test database before each test
- Flushes the test database after each test
- Ensures no data pollution between tests

## Coverage Requirements

The test suite must achieve:
- **Overall coverage**: ≥85%
- **Critical components**: ≥95% (Database Manager, Authentication Service, Validator)
- **Public APIs**: 100%
- **Error paths**: 100%

## Performance Targets

Tests verify the following performance requirements:
- Authentication: <200ms at 10,000 concurrent users
- Database queries: <50ms (95th percentile)
- Report generation: <500ms
- Session validation: <10ms
- Permission checks: <5ms
- Health checks: <100ms

## Writing Tests

### Unit Test Example
```python
import pytest

@pytest.mark.unit
def test_password_hashing(test_user):
    """Test password hashing with bcrypt."""
    from core_module.auth.password import hash_password, verify_password
    
    password = test_user["password"]
    password_hash = hash_password(password)
    
    assert verify_password(password, password_hash)
    assert not verify_password("wrong_password", password_hash)
```

### Property-Based Test Example
```python
import pytest
from hypothesis import given, strategies as st

@pytest.mark.property
@given(password=st.text(min_size=8, max_size=100))
def test_password_hash_verification(password):
    """Property: Hashing then verifying succeeds for any valid password."""
    from core_module.auth.password import hash_password, verify_password
    
    password_hash = hash_password(password)
    assert verify_password(password, password_hash)
```

### Integration Test Example
```python
import pytest

@pytest.mark.integration
def test_authentication_flow(db_connection, redis_client, test_user):
    """Test end-to-end authentication flow."""
    from core_module.auth.service import AuthenticationService
    from core_module.database.manager import DatabaseManager
    from core_module.auth.session_store import SessionStore
    
    # Setup
    db_manager = DatabaseManager(db_connection)
    session_store = SessionStore(redis_client)
    auth_service = AuthenticationService(db_manager, session_store)
    
    # Test login
    result = auth_service.authenticate(
        test_user["username"],
        test_user["password"]
    )
    
    assert result.success
    assert result.session_token is not None
    
    # Test session validation
    session_info = auth_service.validate_session(result.session_token)
    assert session_info.is_valid
    
    # Test logout
    auth_service.logout(result.session_token)
    
    # Verify session is invalid after logout
    with pytest.raises(SessionInvalidError):
        auth_service.validate_session(result.session_token)
```

## Continuous Integration

The test suite is designed to run in CI/CD pipelines:

1. Install dependencies:
   ```bash
   pip install -r requirements-dev.txt
   ```

2. Start PostgreSQL and Redis services

3. Run tests with CI profile:
   ```bash
   HYPOTHESIS_PROFILE=ci pytest --cov=core_module --cov-report=xml
   ```

4. Upload coverage report to coverage service

## Troubleshooting

### Database Connection Errors

If tests fail with database connection errors:
1. Verify PostgreSQL is running: `pg_isready`
2. Check test user exists and has CREATEDB privilege
3. Verify environment variables are set correctly

### Redis Connection Errors

If tests fail with Redis connection errors:
1. Verify Redis is running: `redis-cli ping`
2. Check Redis is accessible on configured port
3. Verify environment variables are set correctly

### Hypothesis Flaky Tests

If property-based tests are flaky:
1. Use the debug profile: `HYPOTHESIS_PROFILE=debug pytest -v`
2. Check for non-deterministic behavior in code
3. Add explicit seeds for reproducibility

### Slow Tests

If tests are running slowly:
1. Run only fast tests: `pytest -m "not slow"`
2. Use parallel execution: `pytest -n auto` (requires pytest-xdist)
3. Profile slow tests: `pytest --durations=10`

## Additional Resources

- [pytest documentation](https://docs.pytest.org/)
- [Hypothesis documentation](https://hypothesis.readthedocs.io/)
- [pytest-cov documentation](https://pytest-cov.readthedocs.io/)
