"""
Unit tests for Redis session store with encryption.
"""

import pytest
from datetime import datetime, timedelta
from unittest.mock import Mock, MagicMock

from core_module.auth.session_store import SessionStore
from core_module.database.encryption import EncryptionService


@pytest.fixture
def encryption_service():
    """Create encryption service for testing."""
    key = EncryptionService.generate_key()
    return EncryptionService(key)


@pytest.fixture
def redis_client():
    """Create mock Redis client."""
    mock_redis = Mock()
    mock_redis.setex = Mock(return_value=True)
    mock_redis.get = Mock(return_value=None)
    mock_redis.delete = Mock(return_value=1)
    mock_redis.expire = Mock(return_value=True)
    mock_redis.exists = Mock(return_value=0)
    return mock_redis


@pytest.fixture
def session_store(redis_client, encryption_service):
    """Create session store instance."""
    return SessionStore(redis_client, encryption_service, ttl_hours=24)


@pytest.fixture
def sample_session_data():
    """Create sample session data."""
    now = datetime.utcnow()
    return {
        "session_id": "test-session-123",
        "user_id": "user-456",
        "username": "testuser",
        "roles": ["farmer"],
        "created_at": now,
        "expires_at": now + timedelta(hours=24),
        "last_accessed": now,
        "ip_address": "192.168.1.1",
        "user_agent": "Mozilla/5.0"
    }


class TestSessionStore:
    """Test suite for SessionStore class."""
    
    def test_initialization(self, redis_client, encryption_service):
        """Test session store initialization."""
        store = SessionStore(redis_client, encryption_service, ttl_hours=24)
        
        assert store.redis == redis_client
        assert store.encryption == encryption_service
        assert store.ttl_seconds == 24 * 3600
    
    def test_custom_ttl(self, redis_client, encryption_service):
        """Test session store with custom TTL."""
        store = SessionStore(redis_client, encryption_service, ttl_hours=12)
        
        assert store.ttl_seconds == 12 * 3600
    
    def test_make_key(self, session_store):
        """Test Redis key generation."""
        token = "abc123xyz"
        key = session_store._make_key(token)
        
        assert key == "session:abc123xyz"
    
    def test_serialize_deserialize_round_trip(self, session_store, sample_session_data):
        """Test that serialization and deserialization preserve data."""
        # Serialize
        encrypted_data = session_store._serialize_session(sample_session_data)
        
        # Verify it's encrypted (should be bytes)
        assert isinstance(encrypted_data, bytes)
        assert len(encrypted_data) > 0
        
        # Deserialize
        recovered_data = session_store._deserialize_session(encrypted_data)
        
        # Verify all fields match
        assert recovered_data["session_id"] == sample_session_data["session_id"]
        assert recovered_data["user_id"] == sample_session_data["user_id"]
        assert recovered_data["username"] == sample_session_data["username"]
        assert recovered_data["roles"] == sample_session_data["roles"]
        assert recovered_data["ip_address"] == sample_session_data["ip_address"]
        assert recovered_data["user_agent"] == sample_session_data["user_agent"]
        
        # Verify datetime fields are preserved (within 1 second tolerance)
        assert abs((recovered_data["created_at"] - sample_session_data["created_at"]).total_seconds()) < 1
        assert abs((recovered_data["expires_at"] - sample_session_data["expires_at"]).total_seconds()) < 1
        assert abs((recovered_data["last_accessed"] - sample_session_data["last_accessed"]).total_seconds()) < 1
    
    def test_store_session_success(self, session_store, sample_session_data):
        """Test storing session data successfully."""
        token = "test-token-123"
        
        result = session_store.store(token, sample_session_data)
        
        assert result is True
        session_store.redis.setex.assert_called_once()
        
        # Verify the key format
        call_args = session_store.redis.setex.call_args
        assert call_args[0][0] == "session:test-token-123"
        assert call_args[0][1] == 24 * 3600  # TTL in seconds
        assert isinstance(call_args[0][2], bytes)  # Encrypted data
    
    def test_store_session_with_encryption(self, session_store, sample_session_data):
        """Test that stored data is encrypted."""
        token = "test-token-456"
        
        session_store.store(token, sample_session_data)
        
        # Get the encrypted data that was stored
        call_args = session_store.redis.setex.call_args
        encrypted_data = call_args[0][2]
        
        # Verify it doesn't contain plaintext username
        assert b"testuser" not in encrypted_data
        assert b"farmer" not in encrypted_data
    
    def test_retrieve_session_success(self, session_store, sample_session_data):
        """Test retrieving session data successfully."""
        token = "test-token-789"
        
        # First store the session
        encrypted_data = session_store._serialize_session(sample_session_data)
        session_store.redis.get = Mock(return_value=encrypted_data)
        
        # Retrieve the session
        retrieved_data = session_store.retrieve(token)
        
        assert retrieved_data is not None
        assert retrieved_data["user_id"] == sample_session_data["user_id"]
        assert retrieved_data["username"] == sample_session_data["username"]
        session_store.redis.get.assert_called_once_with("session:test-token-789")
    
    def test_retrieve_session_not_found(self, session_store):
        """Test retrieving non-existent session."""
        token = "nonexistent-token"
        session_store.redis.get = Mock(return_value=None)
        
        result = session_store.retrieve(token)
        
        assert result is None
    
    def test_retrieve_session_decryption_error(self, session_store):
        """Test handling decryption errors."""
        token = "corrupted-token"
        session_store.redis.get = Mock(return_value=b"corrupted data")
        
        result = session_store.retrieve(token)
        
        assert result is None
    
    def test_delete_session_success(self, session_store):
        """Test deleting session successfully."""
        token = "test-token-delete"
        session_store.redis.delete = Mock(return_value=1)
        
        result = session_store.delete(token)
        
        assert result is True
        session_store.redis.delete.assert_called_once_with("session:test-token-delete")
    
    def test_delete_session_not_found(self, session_store):
        """Test deleting non-existent session."""
        token = "nonexistent-token"
        session_store.redis.delete = Mock(return_value=0)
        
        result = session_store.delete(token)
        
        assert result is False
    
    def test_delete_session_error(self, session_store):
        """Test handling delete errors."""
        token = "error-token"
        session_store.redis.delete = Mock(side_effect=Exception("Redis error"))
        
        result = session_store.delete(token)
        
        assert result is False
    
    def test_refresh_session_success(self, session_store):
        """Test refreshing session TTL successfully."""
        token = "test-token-refresh"
        session_store.redis.expire = Mock(return_value=True)
        
        result = session_store.refresh(token)
        
        assert result is True
        session_store.redis.expire.assert_called_once_with("session:test-token-refresh", 24 * 3600)
    
    def test_refresh_session_not_found(self, session_store):
        """Test refreshing non-existent session."""
        token = "nonexistent-token"
        session_store.redis.expire = Mock(return_value=False)
        
        result = session_store.refresh(token)
        
        assert result is False
    
    def test_refresh_session_error(self, session_store):
        """Test handling refresh errors."""
        token = "error-token"
        session_store.redis.expire = Mock(side_effect=Exception("Redis error"))
        
        result = session_store.refresh(token)
        
        assert result is False
    
    def test_exists_session_found(self, session_store):
        """Test checking if session exists."""
        token = "existing-token"
        session_store.redis.exists = Mock(return_value=1)
        
        result = session_store.exists(token)
        
        assert result is True
        session_store.redis.exists.assert_called_once_with("session:existing-token")
    
    def test_exists_session_not_found(self, session_store):
        """Test checking if non-existent session exists."""
        token = "nonexistent-token"
        session_store.redis.exists = Mock(return_value=0)
        
        result = session_store.exists(token)
        
        assert result is False
    
    def test_exists_session_error(self, session_store):
        """Test handling exists check errors."""
        token = "error-token"
        session_store.redis.exists = Mock(side_effect=Exception("Redis error"))
        
        result = session_store.exists(token)
        
        assert result is False
    
    def test_multiple_sessions(self, session_store, sample_session_data):
        """Test storing and retrieving multiple sessions."""
        tokens = ["token1", "token2", "token3"]
        
        # Store multiple sessions
        for token in tokens:
            session_data = sample_session_data.copy()
            session_data["session_id"] = f"session-{token}"
            result = session_store.store(token, session_data)
            assert result is True
        
        # Verify all were stored
        assert session_store.redis.setex.call_count == 3
    
    def test_session_data_with_special_characters(self, session_store):
        """Test session data with special characters."""
        token = "special-token"
        session_data = {
            "user_id": "user-123",
            "username": "test@user.com",
            "metadata": {
                "special": "chars: !@#$%^&*()",
                "unicode": "こんにちは世界"
            },
            "created_at": datetime.utcnow()
        }
        
        # Store and retrieve
        encrypted_data = session_store._serialize_session(session_data)
        recovered_data = session_store._deserialize_session(encrypted_data)
        
        assert recovered_data["username"] == session_data["username"]
        assert recovered_data["metadata"]["special"] == session_data["metadata"]["special"]
        assert recovered_data["metadata"]["unicode"] == session_data["metadata"]["unicode"]
    
    def test_session_data_with_empty_values(self, session_store):
        """Test session data with empty values."""
        token = "empty-token"
        session_data = {
            "user_id": "user-123",
            "username": "",
            "roles": [],
            "metadata": {},
            "created_at": datetime.utcnow()
        }
        
        # Store and retrieve
        encrypted_data = session_store._serialize_session(session_data)
        recovered_data = session_store._deserialize_session(encrypted_data)
        
        assert recovered_data["username"] == ""
        assert recovered_data["roles"] == []
        assert recovered_data["metadata"] == {}
    
    def test_ttl_configuration(self, redis_client, encryption_service):
        """Test different TTL configurations."""
        # Test 12-hour TTL
        store_12h = SessionStore(redis_client, encryption_service, ttl_hours=12)
        assert store_12h.ttl_seconds == 12 * 3600
        
        # Test 48-hour TTL
        store_48h = SessionStore(redis_client, encryption_service, ttl_hours=48)
        assert store_48h.ttl_seconds == 48 * 3600
        
        # Test 1-hour TTL
        store_1h = SessionStore(redis_client, encryption_service, ttl_hours=1)
        assert store_1h.ttl_seconds == 3600


class TestSessionStoreIntegration:
    """Integration tests with real encryption (but mocked Redis)."""
    
    def test_full_session_lifecycle(self, session_store, sample_session_data):
        """Test complete session lifecycle: store, retrieve, refresh, delete."""
        token = "lifecycle-token"
        
        # Mock Redis to store data in memory
        storage = {}
        
        def mock_setex(key, ttl, value):
            storage[key] = value
            return True
        
        def mock_get(key):
            return storage.get(key)
        
        def mock_delete(key):
            if key in storage:
                del storage[key]
                return 1
            return 0
        
        def mock_expire(key, ttl):
            return key in storage
        
        def mock_exists(key):
            return 1 if key in storage else 0
        
        session_store.redis.setex = mock_setex
        session_store.redis.get = mock_get
        session_store.redis.delete = mock_delete
        session_store.redis.expire = mock_expire
        session_store.redis.exists = mock_exists
        
        # 1. Store session
        assert session_store.store(token, sample_session_data) is True
        assert session_store.exists(token) is True
        
        # 2. Retrieve session
        retrieved = session_store.retrieve(token)
        assert retrieved is not None
        assert retrieved["user_id"] == sample_session_data["user_id"]
        
        # 3. Refresh session
        assert session_store.refresh(token) is True
        
        # 4. Delete session
        assert session_store.delete(token) is True
        assert session_store.exists(token) is False
        
        # 5. Verify session is gone
        assert session_store.retrieve(token) is None
    
    def test_encryption_prevents_plaintext_leakage(self, session_store, sample_session_data):
        """Test that sensitive data is not stored in plaintext."""
        token = "secure-token"
        
        # Capture the encrypted data
        encrypted_data = None
        
        def mock_setex(key, ttl, value):
            nonlocal encrypted_data
            encrypted_data = value
            return True
        
        session_store.redis.setex = mock_setex
        
        # Store session
        session_store.store(token, sample_session_data)
        
        # Verify sensitive data is not in plaintext
        assert encrypted_data is not None
        assert sample_session_data["username"].encode() not in encrypted_data
        assert sample_session_data["user_id"].encode() not in encrypted_data
        assert sample_session_data["ip_address"].encode() not in encrypted_data
        
        # Verify it's actually encrypted (contains nonce + ciphertext)
        assert len(encrypted_data) > 12  # At least nonce size
