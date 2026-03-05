# Authentication Module

This module provides user authentication, session management, and role-based authorization for the SugandhSetu Core Module.

## Data Models

### User

Represents a platform user with authentication credentials and roles.

**Fields:**
- `user_id` (str): Unique user identifier (UUID)
- `username` (str): User's username (max 100 characters)
- `email` (str): User's email address (RFC 5322 compliant)
- `password_hash` (str): bcrypt hashed password with work factor 12
- `roles` (List[str]): List of assigned roles (farmer, cooperative_admin, stakeholder)
- `created_at` (datetime): Account creation timestamp
- `updated_at` (datetime): Last update timestamp
- `last_login` (Optional[datetime]): Last successful login timestamp
- `account_locked_until` (Optional[datetime]): Account lockout expiration timestamp
- `failed_login_attempts` (int): Count of consecutive failed login attempts

### Session

Represents an active user session.

**Fields:**
- `session_id` (str): Unique session identifier (UUID)
- `user_id` (str): Associated user identifier
- `token` (str): Cryptographically secure session token (256 bits)
- `created_at` (datetime): Session creation timestamp
- `expires_at` (datetime): Session expiration timestamp (24 hours from creation)
- `last_accessed` (datetime): Last activity timestamp
- `ip_address` (str): Client IP address
- `user_agent` (str): Client user agent string

### AuthResult

Result of an authentication attempt.

**Fields:**
- `success` (bool): Whether authentication succeeded
- `session_token` (Optional[str]): Session token if successful
- `user_id` (Optional[str]): User identifier if successful
- `roles` (List[str]): List of user roles if successful
- `error_code` (Optional[str]): Error code if failed (e.g., AUTH-001, AUTH-002)

### SessionInfo

Information about a validated session.

**Fields:**
- `user_id` (str): Associated user identifier
- `username` (str): User's username
- `roles` (List[str]): List of user roles
- `created_at` (datetime): Session creation timestamp
- `expires_at` (datetime): Session expiration timestamp
- `is_valid` (bool): Whether the session is currently valid

## Database Schema

The authentication module uses two PostgreSQL tables:

### users table

Stores user accounts with authentication credentials.

**Columns:**
- `user_id`: UUID primary key (auto-generated)
- `username`: VARCHAR(100) unique, not null
- `email`: VARCHAR(255) unique, not null
- `password_hash`: VARCHAR(255) not null
- `roles`: TEXT[] not null
- `created_at`: TIMESTAMP WITH TIME ZONE (default: NOW())
- `updated_at`: TIMESTAMP WITH TIME ZONE (default: NOW())
- `last_login`: TIMESTAMP WITH TIME ZONE
- `account_locked_until`: TIMESTAMP WITH TIME ZONE
- `failed_login_attempts`: INTEGER (default: 0)

**Constraints:**
- Email must match RFC 5322 format
- Username length must be ≤ 100 characters
- Failed login attempts must be ≥ 0

**Indexes:**
- `idx_users_username` on username
- `idx_users_email` on email
- `idx_users_last_login` on last_login

### sessions table

Stores active user sessions (primarily used as fallback; Redis is primary storage).

**Columns:**
- `session_id`: UUID primary key (auto-generated)
- `user_id`: UUID foreign key to users(user_id) with CASCADE delete
- `token`: VARCHAR(255) unique, not null
- `created_at`: TIMESTAMP WITH TIME ZONE (default: NOW())
- `expires_at`: TIMESTAMP WITH TIME ZONE not null
- `last_accessed`: TIMESTAMP WITH TIME ZONE (default: NOW())
- `ip_address`: INET
- `user_agent`: TEXT

**Constraints:**
- expires_at must be greater than created_at

**Indexes:**
- `idx_sessions_user_id` on user_id
- `idx_sessions_token` on token
- `idx_sessions_expires_at` on expires_at

## Database Initialization

To initialize the authentication schema in your PostgreSQL database:

### Using the init_db.py script

```bash
# Set environment variables
export DB_HOST=localhost
export DB_PORT=5432
export DB_NAME=sugandhsetu
export DB_USER=postgres
export DB_PASSWORD=your_password

# Run the initialization script
python -m core_module.auth.init_db
```

### Using psql directly

```bash
psql -U postgres -d sugandhsetu -f core_module/auth/schema.sql
```

## Security Features

### Password Security
- Passwords are hashed using bcrypt with work factor 12
- Minimum computation time of 100ms to prevent timing attacks
- Salts are automatically generated per password (128-bit)

### Session Token Generation
- Session tokens are generated using `secrets.token_urlsafe(32)` for 256 bits of entropy
- Tokens are 43 characters long (base64url encoding)
- Tokens contain only URL-safe characters (A-Z, a-z, 0-9, -, _)
- Collision probability is negligible (2^-256)
- Tokens are cryptographically secure using OS random number generator

**Usage:**
```python
from core_module.auth import generate_session_token

# Generate a new session token
token = generate_session_token()
# Example: 'xQ3N3oNxyFOPODHn9AFrjmD-UU-N2dHTG8uRD9nTa5k'
```

### Session Security
- Session tokens are generated using `generate_session_token()` for 256 bits of entropy
- Sessions are stored in Redis with AES-256 encryption using `SessionStore`
- Sessions expire after 24 hours (configurable)
- Sessions are automatically refreshed on activity
- See [SESSION_STORE.md](SESSION_STORE.md) for detailed documentation

**SessionStore Features:**
- AES-256-GCM encryption for all session data
- Automatic serialization of datetime objects
- Configurable TTL (default: 24 hours)
- Redis key format: `session:{token}`
- Graceful error handling with logging

**Usage:**
```python
import redis
from core_module.auth import SessionStore
from core_module.database.encryption import EncryptionService

# Initialize Redis and encryption
redis_client = redis.Redis(host='localhost', port=6379, db=0)
encryption_service = EncryptionService(encryption_key)

# Create session store
session_store = SessionStore(redis_client, encryption_service, ttl_hours=24)

# Store session
session_store.store(token, session_data)

# Retrieve session
data = session_store.retrieve(token)

# Refresh TTL
session_store.refresh(token)

# Delete session
session_store.delete(token)
```

### Account Lockout
- After 5 failed login attempts within 15 minutes, the account is locked for 30 minutes
- Lockout tracking uses Redis-based counter with automatic expiration
- Failed login attempts are tracked in the users table

### Role-Based Access Control
- Three role types: farmer, cooperative_admin, stakeholder
- Roles are loaded during authentication
- Permission checks complete within 5ms
- Unauthorized access attempts are logged

## Usage Example

```python
from datetime import datetime, timedelta
from core_module.auth.models import User, Session, AuthResult, SessionInfo
from core_module.auth import generate_session_token, hash_password, verify_password

# Hash a password for a new user
password = "secure_password_123"
password_hash = hash_password(password)

# Create a new user
user = User(
    user_id="123e4567-e89b-12d3-a456-426614174000",
    username="farmer1",
    email="farmer1@example.com",
    password_hash=password_hash,
    roles=["farmer"],
    created_at=datetime.utcnow(),
    updated_at=datetime.utcnow()
)

# Verify password during login
is_valid = verify_password(password, user.password_hash)  # Returns True

# Generate a session token
session_token = generate_session_token()
# Example: 'xQ3N3oNxyFOPODHn9AFrjmD-UU-N2dHTG8uRD9nTa5k'

# Create a session
now = datetime.utcnow()
session = Session(
    session_id="session-123",
    user_id=user.user_id,
    token=session_token,
    created_at=now,
    expires_at=now + timedelta(hours=24),
    last_accessed=now,
    ip_address="192.168.1.1",
    user_agent="Mozilla/5.0"
)

# Authentication result
auth_result = AuthResult(
    success=True,
    session_token=session.token,
    user_id=user.user_id,
    roles=user.roles
)

# Session info
session_info = SessionInfo(
    user_id=user.user_id,
    username=user.username,
    roles=user.roles,
    created_at=session.created_at,
    expires_at=session.expires_at,
    is_valid=True
)
```

## Requirements Validation

This implementation satisfies the following requirements:

- **Requirement 3.1**: User authentication with session creation
- **Requirement 4.1**: Session management with token validation
- **Data Models**: User, Session, AuthResult, SessionInfo dataclasses
- **Database Schema**: PostgreSQL tables for users and sessions
- **Security**: Password hashing, session encryption, account lockout

## Testing

Run the unit tests for the authentication module:

```bash
# Test password hashing
pytest tests/test_password_hashing.py -v

# Test session token generation
pytest tests/test_token_generation.py -v

# Test data models
pytest tests/test_auth_models.py -v

# Run all auth tests
pytest tests/test_password_hashing.py tests/test_token_generation.py tests/test_auth_models.py -v
```

Test coverage:
- **Password hashing**: 21 tests covering hashing, verification, edge cases, and security
- **Token generation**: 15 tests covering length, entropy, uniqueness, URL-safety, and security properties
- **Data models**: 12 tests covering User, Session, AuthResult, and SessionInfo models

All tests should pass with 100% coverage of the implemented functionality.
