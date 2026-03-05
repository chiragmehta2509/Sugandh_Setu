"""
Integration tests for AuthenticationService with real components.

Tests authentication with actual database, Redis, and encryption.
"""

import pytest
import time
import os
from datetime import datetime, timedelta

from core_module.auth.service import AuthenticationService
from core_module.auth.session_store import SessionStore
from core_module.auth.password import hash_password
from core_module.auth.models import SessionInvalidError, SessionExpiredError
from core_module.database.manager import DatabaseManager
from core_module.database.config import DatabaseConfig
from core_module.database.encryption import EncryptionService

# Import Redis for session storage
try:
    import redis
    REDIS_AVAILABLE = True
except ImportError:
    REDIS_AVAILABLE = False


@pytest.mark.skipif(not REDIS_AVAILABLE, reason="Redis not available")
class TestAuthenticationIntegration:
    """Integration tests for AuthenticationService."""
    
    @pytest.fixture(scope="class")
    def db_config(self):
        """Create database configuration for testing."""
        return DatabaseConfig(
            host=os.getenv('DB_HOST', 'localhost'),
            port=int(os.getenv('DB_PORT', 5432)),
            database=os.getenv('DB_NAME', 'sugandhsetu_test'),
            username=os.getenv('DB_USER', 'postgres'),
            password=os.getenv('DB_PASSWORD', 'postgres'),
            min_connections=2,
            max_connections=10
        )
    
    @pytest.fixture(scope="class")
    def redis_client(self):
        """Create Redis client for testing."""
        try:
            client = redis.Redis(
                host=os.getenv('REDIS_HOST', 'localhost'),
                port=int(os.getenv('REDIS_PORT', 6379)),
                db=int(os.getenv('REDIS_DB', 1)),  # Use DB 1 for testing
                decode_responses=False
            )
            # Test connection
            client.ping()
            yield client
            # Cleanup
            client.flushdb()
            client.close()
        except redis.ConnectionError:
            pytest.skip("Redis not available")
    
    @pytest.fixture(scope="class")
    def encryption_service(self):
        """Create encryption service for testing."""
        # Use a test encryption key (32 bytes)
        test_key = b'test_encryption_key_32_bytes!!'
        return EncryptionService(test_key)
    
    @pytest.fixture
    def session_store(self, redis_client, encryption_service):
        """Create session store for testing."""
        return SessionStore(redis_client, encryption_service, ttl_hours=24)
    
    @pytest.fixture
    def db_manager(self, db_config):
        """Create database manager for testing."""
        try:
            manager = DatabaseManager(db_config)
            yield manager
            manager.close()
        except Exception as e:
            pytest.skip(f"Database not available: {e}")
    
    @pytest.fixture
    def auth_service(self, db_manager, session_store):
        """Create authentication service for testing."""
        return AuthenticationService(db_manager, session_store)
    
    @pytest.fixture
    def test_user(self, db_manager):
        """Create a test user in the database."""
        # Create test user
        user_id = 'test-user-' + str(int(time.time()))
        username = 'integration_test_user'
        password = 'test_password_123'
        password_hash = hash_password(password)
        
        # Insert user into database
        query = """
            INSERT INTO users (user_id, username, email, password_hash, roles, created_at, updated_at)
            VALUES (%(user_id)s, %(username)s, %(email)s, %(password_hash)s, %(roles)s, %(created_at)s, %(updated_at)s)
            ON CONFLICT (username) DO UPDATE
            SET password_hash = %(password_hash)s,
                failed_login_attempts = 0,
                account_locked_until = NULL
        """
        
        try:
            db_manager.execute_query(query, {
                'user_id': user_id,
                'username': username,
                'email': 'integration_test@example.com',
                'password_hash': password_hash,
                'roles': ['farmer'],
                'created_at': datetime.utcnow(),
                'updated_at': datetime.utcnow()
            })
        except Exception as e:
            pytest.skip(f"Failed to create test user: {e}")
        
        yield {
            'user_id': user_id,
            'username': username,
            'password': password
        }
        
        # Cleanup: delete test user
        try:
            delete_query = "DELETE FROM users WHERE username = %(username)s"
            db_manager.execute_query(delete_query, {'username': username})
        except Exception:
            pass
    
    def test_full_authentication_flow(self, auth_service, test_user):
        """Test complete authentication flow with real components."""
        # Authenticate
        result = auth_service.authenticate(test_user['username'], test_user['password'])
        
        # Verify authentication success
        assert result.success is True
        assert result.session_token is not None
        assert len(result.session_token) == 43
        assert result.user_id == test_user['user_id']
        assert result.roles == ['farmer']
        
        # Validate session
        session_info = auth_service.validate_session(result.session_token)
        assert session_info.user_id == test_user['user_id']
        assert session_info.username == test_user['username']
        assert session_info.is_valid is True
        
        # Logout
        auth_service.logout(result.session_token)
        
        # Verify session is invalidated
        with pytest.raises(SessionInvalidError):
            auth_service.validate_session(result.session_token)
    
    def test_authentication_timing_attack_prevention(self, auth_service, test_user):
        """Test that authentication has minimum delay on failure."""
        # Test with invalid username
        start_time = time.time()
        result = auth_service.authenticate('nonexistent_user', 'password')
        elapsed_ms = (time.time() - start_time) * 1000
        
        assert result.success is False
        assert elapsed_ms >= 100  # Minimum 100ms delay
        
        # Test with invalid password
        start_time = time.time()
        result = auth_service.authenticate(test_user['username'], 'wrong_password')
        elapsed_ms = (time.time() - start_time) * 1000
        
        assert result.success is False
        assert elapsed_ms >= 100  # Minimum 100ms delay
    
    def test_session_refresh(self, auth_service, test_user):
        """Test session refresh extends expiration."""
        # Authenticate
        result = auth_service.authenticate(test_user['username'], test_user['password'])
        assert result.success is True
        
        original_token = result.session_token
        
        # Wait a moment
        time.sleep(0.1)
        
        # Refresh session
        new_token = auth_service.refresh_session(original_token)
        
        # Verify new token is different
        assert new_token != original_token
        
        # Verify old token is invalid
        with pytest.raises(SessionInvalidError):
            auth_service.validate_session(original_token)
        
        # Verify new token is valid
        session_info = auth_service.validate_session(new_token)
        assert session_info.is_valid is True
        
        # Cleanup
        auth_service.logout(new_token)
    
    def test_session_expiration(self, auth_service, test_user, session_store):
        """Test that session expiration is set correctly."""
        # Authenticate
        result = auth_service.authenticate(test_user['username'], test_user['password'])
        assert result.success is True
        
        # Retrieve session data
        session_data = session_store.retrieve(result.session_token)
        assert session_data is not None
        
        # Verify expiration is 24 hours from creation
        created_at = session_data['created_at']
        expires_at = session_data['expires_at']
        
        expected_expiration = created_at + timedelta(hours=24)
        time_diff = abs((expires_at - expected_expiration).total_seconds())
        
        assert time_diff < 1  # Within 1 second
        
        # Cleanup
        auth_service.logout(result.session_token)
    
    def test_concurrent_sessions(self, auth_service, test_user):
        """Test that multiple sessions can exist for the same user."""
        # Create multiple sessions
        tokens = []
        for _ in range(3):
            result = auth_service.authenticate(test_user['username'], test_user['password'])
            assert result.success is True
            tokens.append(result.session_token)
        
        # Verify all sessions are valid
        for token in tokens:
            session_info = auth_service.validate_session(token)
            assert session_info.is_valid is True
        
        # Logout all sessions
        for token in tokens:
            auth_service.logout(token)
        
        # Verify all sessions are invalidated
        for token in tokens:
            with pytest.raises(SessionInvalidError):
                auth_service.validate_session(token)
    
    def test_role_loading_during_authentication(self, auth_service, test_user):
        """
        Test that user roles are loaded during authentication.
        
        Validates Requirement 5.1: WHEN a user authenticates, THE Authentication_Service
        SHALL load the user's assigned roles and permissions
        """
        # Authenticate
        result = auth_service.authenticate(test_user['username'], test_user['password'])
        
        # Verify authentication success
        assert result.success is True
        assert result.session_token is not None
        
        # Verify roles are loaded
        assert result.roles is not None
        assert isinstance(result.roles, list)
        assert 'farmer' in result.roles
        
        # Validate session and verify roles are in session info
        session_info = auth_service.validate_session(result.session_token)
        assert session_info.roles is not None
        assert isinstance(session_info.roles, list)
        assert 'farmer' in session_info.roles
        
        # Cleanup
        auth_service.logout(result.session_token)


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
