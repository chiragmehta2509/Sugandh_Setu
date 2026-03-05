# Redis Session Store

## Overview

The `SessionStore` class provides secure, encrypted session storage using Redis with AES-256-GCM encryption. It implements the session storage requirements for the SugandhSetu Core Module authentication system.

## Features

- **AES-256-GCM Encryption**: All session data is encrypted before storage in Redis
- **24-Hour TTL**: Configurable session expiration (default: 24 hours)
- **Automatic Serialization**: Handles datetime objects and complex data structures
- **Key Format**: Uses `session:{token}` format for Redis keys
- **Error Handling**: Graceful error handling with logging

## Architecture

```
┌─────────────────────────────────────────────────────────┐
│                   SessionStore                          │
├─────────────────────────────────────────────────────────┤
│  + store(token, data) -> bool                          │
│  + retrieve(token) -> Optional[Dict]                   │
│  + delete(token) -> bool                               │
│  + refresh(token) -> bool                              │
│  + exists(token) -> bool                               │
└─────────────────────────────────────────────────────────┘
                    │                │
                    ▼                ▼
        ┌──────────────────┐  ┌──────────────────┐
        │ EncryptionService│  │   Redis Client   │
        │   (AES-256-GCM)  │  │  (Session Store) │
        └──────────────────┘  └──────────────────┘
```

## Usage

### Basic Usage

```python
import redis
from core_module.auth.session_store import SessionStore
from core_module.database.encryption import EncryptionService
from datetime import datetime, timedelta

# Initialize Redis client
redis_client = redis.Redis(
    host='localhost',
    port=6379,
    db=0,
    decode_responses=False  # Important: we need bytes for encryption
)

# Initialize encryption service
encryption_key = EncryptionService.generate_key()
encryption_service = EncryptionService(encryption_key)

# Create session store
session_store = SessionStore(
    redis_client=redis_client,
    encryption_service=encryption_service,
    ttl_hours=24
)

# Store a session
session_token = "abc123xyz789"
session_data = {
    "session_id": "session-123",
    "user_id": "user-456",
    "username": "john_doe",
    "roles": ["farmer"],
    "created_at": datetime.utcnow(),
    "expires_at": datetime.utcnow() + timedelta(hours=24),
    "last_accessed": datetime.utcnow(),
    "ip_address": "192.168.1.1",
    "user_agent": "Mozilla/5.0"
}

success = session_store.store(session_token, session_data)
# Returns: True

# Retrieve a session
retrieved_data = session_store.retrieve(session_token)
# Returns: session_data dictionary with decrypted values

# Check if session exists
exists = session_store.exists(session_token)
# Returns: True

# Refresh session TTL
refreshed = session_store.refresh(session_token)
# Returns: True

# Delete a session
deleted = session_store.delete(session_token)
# Returns: True
```

### Integration with Authentication Service

```python
from core_module.auth import AuthenticationService, SessionStore
from core_module.database import DatabaseManager
from core_module.database.encryption import EncryptionService
import redis

# Initialize components
db_manager = DatabaseManager(db_config)
redis_client = redis.Redis(host='localhost', port=6379, db=0)
encryption_service = EncryptionService(encryption_key)
session_store = SessionStore(redis_client, encryption_service)

# Create authentication service
auth_service = AuthenticationService(db_manager, session_store)

# Authenticate user
result = auth_service.authenticate("username", "password")
if result.success:
    # Session is automatically stored in Redis
    print(f"Session token: {result.session_token}")
```

## API Reference

### `SessionStore.__init__(redis_client, encryption_service, ttl_hours=24)`

Initialize the session store.

**Parameters:**
- `redis_client` (redis.Redis): Redis client instance
- `encryption_service` (EncryptionService): Encryption service for session data
- `ttl_hours` (int): Session time-to-live in hours (default: 24)

### `store(token: str, session_data: Dict[str, Any]) -> bool`

Store encrypted session data in Redis.

**Parameters:**
- `token` (str): Session token (used as part of Redis key)
- `session_data` (dict): Session data to store

**Returns:**
- `bool`: True if stored successfully, False otherwise

**Example:**
```python
success = session_store.store("token123", {
    "user_id": "user-456",
    "username": "john_doe",
    "created_at": datetime.utcnow()
})
```

### `retrieve(token: str) -> Optional[Dict[str, Any]]`

Retrieve and decrypt session data from Redis.

**Parameters:**
- `token` (str): Session token

**Returns:**
- `dict` or `None`: Decrypted session data if found, None otherwise

**Example:**
```python
session_data = session_store.retrieve("token123")
if session_data:
    print(f"User: {session_data['username']}")
```

### `delete(token: str) -> bool`

Delete session from Redis.

**Parameters:**
- `token` (str): Session token

**Returns:**
- `bool`: True if deleted successfully, False otherwise

**Example:**
```python
deleted = session_store.delete("token123")
```

### `refresh(token: str) -> bool`

Refresh session TTL to extend expiration.

**Parameters:**
- `token` (str): Session token

**Returns:**
- `bool`: True if refreshed successfully, False otherwise

**Example:**
```python
refreshed = session_store.refresh("token123")
```

### `exists(token: str) -> bool`

Check if session exists in Redis.

**Parameters:**
- `token` (str): Session token

**Returns:**
- `bool`: True if session exists, False otherwise

**Example:**
```python
if session_store.exists("token123"):
    print("Session is active")
```

## Data Format

### Redis Key Format

```
session:{token}
```

Example: `session:abc123xyz789`

### Stored Data Format

The data is stored as encrypted bytes with the following structure:

```
[nonce (12 bytes)][ciphertext (variable length)]
```

- **Nonce**: 96-bit (12-byte) random nonce for AES-GCM
- **Ciphertext**: Encrypted JSON data with authentication tag

### Session Data Structure

```python
{
    "session_id": str,        # Unique session identifier
    "user_id": str,           # User identifier
    "username": str,          # Username
    "roles": List[str],       # User roles
    "created_at": datetime,   # Session creation time
    "expires_at": datetime,   # Session expiration time
    "last_accessed": datetime,# Last access time
    "ip_address": str,        # Client IP address
    "user_agent": str         # Client user agent
}
```

## Security Features

### Encryption

- **Algorithm**: AES-256-GCM (Galois/Counter Mode)
- **Key Size**: 256 bits (32 bytes)
- **Nonce Size**: 96 bits (12 bytes)
- **Authentication**: Built-in authentication tag prevents tampering

### Data Protection

1. **Confidentiality**: All session data is encrypted before storage
2. **Integrity**: Authentication tag ensures data hasn't been tampered with
3. **Freshness**: Random nonce for each encryption operation
4. **No Plaintext Leakage**: Sensitive data never stored in plaintext

### Example: Verifying Encryption

```python
# Store session
session_store.store(token, session_data)

# Get raw encrypted data from Redis
raw_data = redis_client.get(f"session:{token}")

# Verify sensitive data is not in plaintext
assert b"username" not in raw_data
assert b"user_id" not in raw_data
```

## Performance Characteristics

- **Store Operation**: O(1) - Single Redis SETEX command
- **Retrieve Operation**: O(1) - Single Redis GET command
- **Delete Operation**: O(1) - Single Redis DEL command
- **Refresh Operation**: O(1) - Single Redis EXPIRE command
- **Exists Operation**: O(1) - Single Redis EXISTS command

### Typical Response Times

- Store: < 5ms
- Retrieve: < 5ms
- Delete: < 2ms
- Refresh: < 2ms
- Exists: < 1ms

## Error Handling

The SessionStore handles errors gracefully:

```python
# All methods return False/None on error
success = session_store.store(token, data)
if not success:
    # Handle storage error
    logger.error("Failed to store session")

# Retrieve returns None on error
data = session_store.retrieve(token)
if data is None:
    # Session not found or decryption failed
    logger.warning("Session not found")
```

### Common Error Scenarios

1. **Redis Connection Error**: Returns False/None, logs error
2. **Decryption Error**: Returns None, logs error (corrupted data)
3. **Serialization Error**: Returns False, logs error (invalid data)
4. **Session Not Found**: Returns None (normal case, not an error)

## Configuration

### Environment Variables

```bash
# Redis configuration
REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_DB=0
REDIS_PASSWORD=your_password

# Session configuration
SESSION_TTL_HOURS=24

# Encryption key (32 bytes, base64 encoded)
ENCRYPTION_KEY=your_base64_encoded_key
```

### Custom TTL

```python
# Short-lived sessions (1 hour)
session_store = SessionStore(redis_client, encryption_service, ttl_hours=1)

# Long-lived sessions (7 days)
session_store = SessionStore(redis_client, encryption_service, ttl_hours=168)
```

## Testing

### Unit Tests

Run the test suite:

```bash
pytest tests/test_session_store.py -v
```

### Test Coverage

- Initialization and configuration
- Serialization/deserialization round-trip
- Store, retrieve, delete, refresh, exists operations
- Error handling (Redis errors, decryption errors)
- Multiple sessions
- Special characters and edge cases
- Encryption verification
- Full lifecycle integration tests

### Example Test

```python
def test_session_lifecycle(session_store, sample_session_data):
    token = "test-token"
    
    # Store
    assert session_store.store(token, sample_session_data) is True
    
    # Exists
    assert session_store.exists(token) is True
    
    # Retrieve
    data = session_store.retrieve(token)
    assert data["user_id"] == sample_session_data["user_id"]
    
    # Refresh
    assert session_store.refresh(token) is True
    
    # Delete
    assert session_store.delete(token) is True
    assert session_store.exists(token) is False
```

## Requirements Validation

This implementation satisfies the following requirements:

- **Requirement 4.1**: Session data stored in encrypted format using AES-256
- **Requirement 4.5**: Session encryption using AES-256-GCM
- **Requirement 3.6**: 24-hour session expiration (configurable)
- **Requirement 1.6**: Data at rest encryption using AES-256

## Related Components

- `core_module.database.encryption.EncryptionService`: Provides AES-256-GCM encryption
- `core_module.auth.token.generate_session_token()`: Generates secure session tokens
- `core_module.auth.service.AuthenticationService`: Uses SessionStore for session management
- `core_module.auth.models.Session`: Session data model

## Demo

Run the demo script to see the SessionStore in action:

```bash
# Start Redis server
redis-server

# Run demo
python examples/session_store_demo.py
```

The demo demonstrates:
1. Initializing components
2. Storing encrypted sessions
3. Retrieving and decrypting sessions
4. Verifying encryption
5. Refreshing session TTL
6. Managing multiple sessions
7. Deleting sessions

## Troubleshooting

### Redis Connection Error

```python
redis.exceptions.ConnectionError: Error connecting to Redis
```

**Solution**: Ensure Redis server is running:
```bash
redis-server
# or with Docker
docker run -d -p 6379:6379 redis
```

### Decryption Error

```python
cryptography.exceptions.InvalidTag
```

**Solution**: This indicates data corruption or wrong encryption key. Ensure:
1. Same encryption key is used for encrypt/decrypt
2. Data hasn't been modified in Redis
3. Nonce and ciphertext are correctly stored/retrieved

### Session Not Found

```python
session_data = session_store.retrieve(token)
# Returns: None
```

**Possible Causes**:
1. Session expired (TTL reached)
2. Session was deleted
3. Wrong token
4. Redis data was cleared

## Best Practices

1. **Key Management**: Store encryption keys securely (environment variables, key vault)
2. **TTL Configuration**: Set appropriate TTL based on security requirements
3. **Error Handling**: Always check return values and handle None/False cases
4. **Logging**: Monitor session operations for security auditing
5. **Redis Configuration**: Use Redis persistence (RDB/AOF) for session durability
6. **Connection Pooling**: Use Redis connection pooling for better performance
7. **Key Rotation**: Implement encryption key rotation strategy

## Future Enhancements

- [ ] Support for session metadata (device info, location)
- [ ] Session activity tracking
- [ ] Automatic session cleanup for expired sessions
- [ ] Session migration support for key rotation
- [ ] Redis cluster support for high availability
- [ ] Session analytics and monitoring
