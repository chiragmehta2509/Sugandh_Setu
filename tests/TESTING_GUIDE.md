# Testing Guide for Developers

This guide provides practical examples and best practices for writing tests in the SugandhSetu Core Module.

## Quick Start

### 1. Set Up Test Environment

```bash
# Install dependencies
pip install -r requirements-dev.txt

# Set up test database and Redis (if needed)
bash tests/setup_test_env.sh

# Verify infrastructure
python tests/verify_test_infrastructure.py
```

### 2. Run Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=core_module --cov-report=html

# Run specific category
pytest -m unit
pytest -m property
pytest -m integration
```

## Writing Unit Tests

Unit tests verify individual functions and methods work correctly.

### Example: Testing a Simple Function

```python
import pytest

@pytest.mark.unit
def test_hash_password():
    """Test password hashing produces valid hash."""
    from core_module.auth.password import hash_password
    
    password = "TestPassword123!"
    password_hash = hash_password(password)
    
    # Verify hash is not empty
    assert password_hash
    
    # Verify hash is different from password
    assert password_hash != password
    
    # Verify hash starts with bcrypt prefix
    assert password_hash.startswith("$2b$")
```

### Example: Testing with Fixtures

```python
import pytest

@pytest.mark.unit
def test_user_authentication(test_user, db_connection):
    """Test user authentication with valid credentials."""
    from core_module.auth.service import AuthenticationService
    
    # Use test_user fixture for test data
    username = test_user["username"]
    password = test_user["password"]
    
    # Create service instance
    auth_service = AuthenticationService(db_connection)
    
    # Test authentication
    result = auth_service.authenticate(username, password)
    
    assert result.success
    assert result.user_id == test_user["user_id"]
```

### Example: Testing Error Handling

```python
import pytest

@pytest.mark.unit
def test_invalid_authentication():
    """Test authentication fails with invalid credentials."""
    from core_module.auth.service import AuthenticationService
    from core_module.auth.exceptions import AuthenticationError
    
    auth_service = AuthenticationService()
    
    # Test with invalid credentials
    with pytest.raises(AuthenticationError) as exc_info:
        auth_service.authenticate("invalid_user", "wrong_password")
    
    # Verify error details
    assert exc_info.value.error_code == "AUTH-001"
    assert "Invalid credentials" in str(exc_info.value)
```

## Writing Property-Based Tests

Property-based tests verify universal properties hold for all inputs.

### Example: Basic Property Test

```python
import pytest
from hypothesis import given, strategies as st

@pytest.mark.property
@given(password=st.text(min_size=8, max_size=100))
def test_password_hash_verification_property(password):
    """Property: Hashing then verifying succeeds for any valid password."""
    from core_module.auth.password import hash_password, verify_password
    
    # Hash the password
    password_hash = hash_password(password)
    
    # Verify the password matches the hash
    assert verify_password(password, password_hash)
    
    # Verify a different password doesn't match
    assert not verify_password(password + "x", password_hash)
```

### Example: Testing Round-Trip Properties

```python
import pytest
from hypothesis import given, strategies as st

@pytest.mark.property
@given(data=st.binary(min_size=1, max_size=1000))
def test_encryption_round_trip(data, encryption_key):
    """Property: Encrypting then decrypting produces original data."""
    from core_module.database.encryption import EncryptionService
    
    encryption_service = EncryptionService(encryption_key)
    
    # Encrypt the data
    nonce, ciphertext = encryption_service.encrypt(data)
    
    # Decrypt the data
    decrypted = encryption_service.decrypt(nonce, ciphertext)
    
    # Verify round-trip preserves data
    assert decrypted == data
```

### Example: Testing with Constraints

```python
import pytest
from hypothesis import given, strategies as st, assume

@pytest.mark.property
@given(
    latitude=st.floats(min_value=-90, max_value=90),
    longitude=st.floats(min_value=-180, max_value=180)
)
def test_gps_validation_property(latitude, longitude):
    """Property: Valid GPS coordinates pass validation."""
    from core_module.validation.validator import Validator
    
    # Skip invalid float values (NaN, inf)
    assume(not (math.isnan(latitude) or math.isnan(longitude)))
    assume(not (math.isinf(latitude) or math.isinf(longitude)))
    
    validator = Validator()
    result = validator.validate_gps_coordinates(latitude, longitude, {})
    
    # All valid coordinates should pass
    assert result.is_valid
```

### Example: Stateful Property Testing

```python
import pytest
from hypothesis.stateful import RuleBasedStateMachine, rule, invariant

@pytest.mark.property
class SessionStateMachine(RuleBasedStateMachine):
    """Stateful test for session management."""
    
    def __init__(self):
        super().__init__()
        self.active_sessions = set()
        self.auth_service = AuthenticationService()
    
    @rule()
    def login(self):
        """Rule: User can log in."""
        result = self.auth_service.authenticate("user", "password")
        if result.success:
            self.active_sessions.add(result.session_token)
    
    @rule(token=st.sampled_from(lambda self: list(self.active_sessions)))
    def logout(self, token):
        """Rule: User can log out."""
        self.auth_service.logout(token)
        self.active_sessions.remove(token)
    
    @invariant()
    def all_active_sessions_are_valid(self):
        """Invariant: All active sessions are valid."""
        for token in self.active_sessions:
            session_info = self.auth_service.validate_session(token)
            assert session_info.is_valid

# Run the state machine
TestSessionStateMachine = SessionStateMachine.TestCase
```

## Writing Integration Tests

Integration tests verify components work together correctly.

### Example: End-to-End Flow

```python
import pytest

@pytest.mark.integration
def test_authentication_flow(db_connection, redis_client, test_user):
    """Test complete authentication flow from login to logout."""
    from core_module.auth.service import AuthenticationService
    from core_module.database.manager import DatabaseManager
    from core_module.auth.session_store import SessionStore
    
    # Set up components
    db_manager = DatabaseManager(db_connection)
    session_store = SessionStore(redis_client)
    auth_service = AuthenticationService(db_manager, session_store)
    
    # Step 1: Login
    login_result = auth_service.authenticate(
        test_user["username"],
        test_user["password"]
    )
    assert login_result.success
    token = login_result.session_token
    
    # Step 2: Validate session
    session_info = auth_service.validate_session(token)
    assert session_info.is_valid
    assert session_info.user_id == test_user["user_id"]
    
    # Step 3: Check permissions
    has_permission = auth_service.check_permission(
        token,
        "upload_image",
        "create"
    )
    assert has_permission
    
    # Step 4: Logout
    auth_service.logout(token)
    
    # Step 5: Verify session is invalid
    with pytest.raises(SessionInvalidError):
        auth_service.validate_session(token)
```

### Example: Database Integration

```python
import pytest

@pytest.mark.integration
def test_transaction_rollback(db_connection):
    """Test transaction rollback restores database state."""
    from core_module.database.manager import DatabaseManager
    
    db_manager = DatabaseManager(db_connection)
    
    # Get initial count
    initial_count = db_manager.execute_query(
        "SELECT COUNT(*) FROM users",
        {}
    ).fetchone()[0]
    
    # Start transaction and insert data
    transaction = db_manager.begin_transaction()
    try:
        transaction.execute(
            "INSERT INTO users (username, email) VALUES (%s, %s)",
            {"username": "test", "email": "test@example.com"}
        )
        
        # Rollback transaction
        transaction.rollback()
    except Exception:
        transaction.rollback()
        raise
    
    # Verify count is unchanged
    final_count = db_manager.execute_query(
        "SELECT COUNT(*) FROM users",
        {}
    ).fetchone()[0]
    
    assert final_count == initial_count
```

## Writing Performance Tests

Performance tests verify response time and throughput requirements.

### Example: Response Time Test

```python
import pytest
import time

@pytest.mark.performance
def test_authentication_performance(test_user):
    """Test authentication completes within 200ms."""
    from core_module.auth.service import AuthenticationService
    
    auth_service = AuthenticationService()
    
    # Measure authentication time
    start_time = time.time()
    result = auth_service.authenticate(
        test_user["username"],
        test_user["password"]
    )
    elapsed_ms = (time.time() - start_time) * 1000
    
    # Verify success and performance
    assert result.success
    assert elapsed_ms < 200, f"Authentication took {elapsed_ms}ms (target: <200ms)"
```

### Example: Concurrent Load Test

```python
import pytest
import concurrent.futures

@pytest.mark.performance
@pytest.mark.slow
def test_concurrent_authentication(test_user):
    """Test authentication under concurrent load."""
    from core_module.auth.service import AuthenticationService
    
    auth_service = AuthenticationService()
    num_concurrent = 100
    
    def authenticate_user():
        return auth_service.authenticate(
            test_user["username"],
            test_user["password"]
        )
    
    # Run concurrent authentications
    with concurrent.futures.ThreadPoolExecutor(max_workers=num_concurrent) as executor:
        futures = [executor.submit(authenticate_user) for _ in range(num_concurrent)]
        results = [f.result() for f in concurrent.futures.as_completed(futures)]
    
    # Verify all succeeded
    assert all(r.success for r in results)
```

## Writing Security Tests

Security tests verify security controls and attack prevention.

### Example: SQL Injection Test

```python
import pytest

@pytest.mark.security
def test_sql_injection_prevention():
    """Test SQL injection attacks are blocked."""
    from core_module.validation.validator import Validator
    
    validator = Validator()
    
    # Test various SQL injection patterns
    injection_attempts = [
        "admin' OR '1'='1",
        "'; DROP TABLE users; --",
        "1' UNION SELECT * FROM users --",
        "admin'--",
    ]
    
    for attempt in injection_attempts:
        result = validator.validate_user_input(
            {"username": attempt},
            {"username": {"max_length": 100}}
        )
        
        # All injection attempts should be rejected
        assert not result.is_valid
        assert any("SQL injection" in error.message for error in result.errors)
```

### Example: Session Token Security Test

```python
import pytest

@pytest.mark.security
def test_session_token_unpredictability():
    """Test session tokens cannot be predicted."""
    from core_module.auth.token import generate_session_token
    
    # Generate multiple tokens
    tokens = [generate_session_token() for _ in range(1000)]
    
    # Verify all tokens are unique
    assert len(tokens) == len(set(tokens))
    
    # Verify tokens have sufficient length (256 bits = 43 base64url chars)
    assert all(len(token) >= 43 for token in tokens)
    
    # Verify tokens are not sequential or predictable
    # (no simple pattern like incrementing numbers)
    for i in range(len(tokens) - 1):
        assert tokens[i] != tokens[i + 1]
```

## Best Practices

### 1. Use Descriptive Test Names

```python
# Good
def test_authentication_fails_with_invalid_password():
    pass

# Bad
def test_auth():
    pass
```

### 2. Follow AAA Pattern (Arrange, Act, Assert)

```python
def test_user_creation():
    # Arrange
    username = "testuser"
    email = "test@example.com"
    
    # Act
    user = create_user(username, email)
    
    # Assert
    assert user.username == username
    assert user.email == email
```

### 3. Test One Thing Per Test

```python
# Good - separate tests
def test_valid_authentication():
    assert authenticate("user", "pass").success

def test_invalid_authentication():
    assert not authenticate("user", "wrong").success

# Bad - testing multiple things
def test_authentication():
    assert authenticate("user", "pass").success
    assert not authenticate("user", "wrong").success
```

### 4. Use Fixtures for Setup

```python
@pytest.fixture
def authenticated_user(auth_service, test_user):
    """Provide an authenticated user session."""
    result = auth_service.authenticate(
        test_user["username"],
        test_user["password"]
    )
    return result.session_token

def test_with_authenticated_user(authenticated_user):
    # Test uses the fixture
    pass
```

### 5. Clean Up Resources

```python
@pytest.fixture
def temp_file():
    """Provide a temporary file."""
    file_path = "/tmp/test_file.txt"
    
    # Setup
    with open(file_path, "w") as f:
        f.write("test data")
    
    yield file_path
    
    # Cleanup
    if os.path.exists(file_path):
        os.remove(file_path)
```

### 6. Use Parametrize for Multiple Cases

```python
@pytest.mark.parametrize("input,expected", [
    ("valid@email.com", True),
    ("invalid.email", False),
    ("@invalid.com", False),
    ("valid+tag@email.com", True),
])
def test_email_validation(input, expected):
    result = validate_email(input)
    assert result == expected
```

## Debugging Tests

### Run Single Test with Verbose Output

```bash
pytest tests/test_auth.py::test_authentication -vv
```

### Use pytest.set_trace() for Debugging

```python
def test_complex_logic():
    result = complex_function()
    
    # Drop into debugger
    import pytest; pytest.set_trace()
    
    assert result.is_valid
```

### Print Hypothesis Examples

```python
from hypothesis import given, strategies as st, note

@given(x=st.integers())
def test_with_logging(x):
    note(f"Testing with x={x}")  # Prints when test fails
    assert x >= 0
```

### Run with Hypothesis Verbosity

```bash
HYPOTHESIS_PROFILE=debug pytest tests/test_validation.py -v
```

## Common Pitfalls

### 1. Not Isolating Tests

```python
# Bad - tests share state
shared_list = []

def test_append():
    shared_list.append(1)
    assert len(shared_list) == 1

def test_append_again():
    shared_list.append(2)
    assert len(shared_list) == 1  # Fails if test_append runs first!

# Good - each test is isolated
def test_append():
    test_list = []
    test_list.append(1)
    assert len(test_list) == 1
```

### 2. Testing Implementation Instead of Behavior

```python
# Bad - testing implementation details
def test_password_uses_bcrypt():
    hash = hash_password("password")
    assert "bcrypt" in str(type(hash))

# Good - testing behavior
def test_password_verification():
    hash = hash_password("password")
    assert verify_password("password", hash)
```

### 3. Ignoring Test Performance

```python
# Bad - slow test without marker
def test_slow_operation():
    time.sleep(10)  # Slows down entire test suite

# Good - marked as slow
@pytest.mark.slow
def test_slow_operation():
    time.sleep(10)  # Can be skipped with pytest -m "not slow"
```

## Additional Resources

- [pytest documentation](https://docs.pytest.org/)
- [Hypothesis documentation](https://hypothesis.readthedocs.io/)
- [Testing Best Practices](https://docs.python-guide.org/writing/tests/)
- [Property-Based Testing Guide](https://hypothesis.works/articles/what-is-property-based-testing/)
