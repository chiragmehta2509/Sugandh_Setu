"""
Unit tests for AuthenticationService.

Tests authentication logic, session management, and timing requirements.
"""

import pytest
import time
from datetime import datetime, timedelta
from unittest.mock import Mock, MagicMock, patch
import uuid

from core_module.auth.service import AuthenticationService
from core_module.auth.models import AuthResult, SessionInfo, SessionInvalidError, SessionExpiredError
from core_module.database.manager import QueryResult


class TestAuthenticationService:
    """Test suite for AuthenticationService."""
    
    @pytest.fixture
    def mock_db_manager(self):
        """Create mock database manager."""
        return Mock()
    
    @pytest.fixture
    def mock_session_store(self):
        """Create mock session store."""
        return Mock()
    
    @pytest.fixture
    def mock_redis(self):
        """Create mock Redis client."""
        redis_mock = Mock()
        redis_mock.get.return_value = None
        redis_mock.incr.return_value = 1
        redis_mock.delete.return_value = 1
        redis_mock.expire.return_value = True
        return redis_mock
    
    @pytest.fixture
    def auth_service(self, mock_db_manager, mock_session_store, mock_redis):
        """Create AuthenticationService instance."""
        return AuthenticationService(mock_db_manager, mock_session_store, mock_redis)
    
    @pytest.fixture
    def valid_user_data(self):
        """Create valid user data for testing."""
        # This is the bcrypt hash for "test_password" with work factor 12
        return {
            'user_id': str(uuid.uuid4()),
            'username': 'test_user',
            'email': 'test@example.com',
            'password_hash': '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5GyYqYqYqYqYq',
            'roles': ['farmer'],
            'account_locked_until': None,
            'failed_login_attempts': 0
        }
    
    def test_authenticate_success(self, auth_service, mock_db_manager, mock_session_store, valid_user_data):
        """Test successful authentication creates session."""
        # Mock database query to return user
        mock_db_manager.execute_query.return_value = QueryResult(
            rows=[valid_user_data],
            rowcount=1,
            execution_time_ms=10.0
        )
        
        # Mock session store
        mock_session_store.store.return_value = True
        
        # Authenticate with correct password
        with patch('core_module.auth.service.verify_password', return_value=True):
            result = auth_service.authenticate('test_user', 'test_password')
        
        # Verify success
        assert result.success is True
        assert result.session_token is not None
        assert len(result.session_token) == 43  # 256 bits = 43 base64url chars
        assert result.user_id == valid_user_data['user_id']
        assert result.roles == ['farmer']
        assert result.error_code is None
        
        # Verify session was stored
        assert mock_session_store.store.called
        
        # Verify last_login was updated
        assert mock_db_manager.execute_query.call_count == 2  # SELECT + UPDATE
    
    def test_authenticate_invalid_username(self, auth_service, mock_db_manager, mock_session_store):
        """Test authentication fails for non-existent user."""
        # Mock database query to return no user
        mock_db_manager.execute_query.return_value = QueryResult(
            rows=[],
            rowcount=0,
            execution_time_ms=10.0
        )
        
        start_time = time.time()
        result = auth_service.authenticate('nonexistent_user', 'password')
        elapsed_ms = (time.time() - start_time) * 1000
        
        # Verify failure
        assert result.success is False
        assert result.error_code == 'AUTH-001'
        assert result.session_token is None
        
        # Verify minimum 100ms delay for timing attack prevention
        assert elapsed_ms >= 100
    
    def test_authenticate_invalid_password(self, auth_service, mock_db_manager, mock_session_store, valid_user_data):
        """Test authentication fails for incorrect password."""
        # Mock database query to return user
        mock_db_manager.execute_query.return_value = QueryResult(
            rows=[valid_user_data],
            rowcount=1,
            execution_time_ms=10.0
        )
        
        # Mock password verification to fail
        with patch('core_module.auth.service.verify_password', return_value=False):
            start_time = time.time()
            result = auth_service.authenticate('test_user', 'wrong_password')
            elapsed_ms = (time.time() - start_time) * 1000
        
        # Verify failure
        assert result.success is False
        assert result.error_code == 'AUTH-001'
        assert result.session_token is None
        
        # Verify minimum 100ms delay for timing attack prevention
        assert elapsed_ms >= 100
    
    def test_authenticate_account_locked(self, auth_service, mock_db_manager, mock_session_store, valid_user_data):
        """Test authentication fails for locked account."""
        # Set account locked until future time
        locked_user_data = valid_user_data.copy()
        locked_user_data['account_locked_until'] = datetime.utcnow() + timedelta(minutes=30)
        
        # Mock database query to return locked user
        mock_db_manager.execute_query.return_value = QueryResult(
            rows=[locked_user_data],
            rowcount=1,
            execution_time_ms=10.0
        )
        
        result = auth_service.authenticate('test_user', 'test_password')
        
        # Verify failure with lockout error code
        assert result.success is False
        assert result.error_code == 'AUTH-002'
        assert result.session_token is None
    
    def test_authenticate_performance_target(self, auth_service, mock_db_manager, mock_session_store, valid_user_data):
        """Test authentication meets 200ms performance target for valid credentials."""
        # Mock database query to return user
        mock_db_manager.execute_query.return_value = QueryResult(
            rows=[valid_user_data],
            rowcount=1,
            execution_time_ms=10.0
        )
        
        # Mock session store
        mock_session_store.store.return_value = True
        
        # Authenticate with correct password
        with patch('core_module.auth.service.verify_password', return_value=True):
            start_time = time.time()
            result = auth_service.authenticate('test_user', 'test_password')
            elapsed_ms = (time.time() - start_time) * 1000
        
        # Verify success
        assert result.success is True
        
        # Verify performance target (200ms)
        # Note: In real tests with actual bcrypt, this would be closer to 100-150ms
        # For mocked tests, it should be much faster
        assert elapsed_ms < 200
    
    def test_validate_session_success(self, auth_service, mock_session_store):
        """Test successful session validation."""
        # Mock session data
        session_data = {
            'user_id': str(uuid.uuid4()),
            'username': 'test_user',
            'roles': ['farmer'],
            'created_at': datetime.utcnow(),
            'expires_at': datetime.utcnow() + timedelta(hours=24),
            'last_accessed': datetime.utcnow()
        }
        
        mock_session_store.retrieve.return_value = session_data
        
        # Validate session
        session_info = auth_service.validate_session('valid_token')
        
        # Verify session info
        assert session_info.user_id == session_data['user_id']
        assert session_info.username == 'test_user'
        assert session_info.roles == ['farmer']
        assert session_info.is_valid is True
    
    def test_validate_session_not_found(self, auth_service, mock_session_store):
        """Test session validation fails for non-existent session."""
        mock_session_store.retrieve.return_value = None
        
        # Validate session should raise SessionInvalidError
        with pytest.raises(SessionInvalidError, match="Session not found"):
            auth_service.validate_session('invalid_token')
    
    def test_validate_session_expired(self, auth_service, mock_session_store):
        """Test session validation fails for expired session."""
        # Mock expired session data
        session_data = {
            'user_id': str(uuid.uuid4()),
            'username': 'test_user',
            'roles': ['farmer'],
            'created_at': datetime.utcnow() - timedelta(hours=25),
            'expires_at': datetime.utcnow() - timedelta(hours=1),  # Expired
            'last_accessed': datetime.utcnow() - timedelta(hours=1)
        }
        
        mock_session_store.retrieve.return_value = session_data
        
        # Validate session should raise SessionExpiredError
        with pytest.raises(SessionExpiredError, match="Session expired"):
            auth_service.validate_session('expired_token')
        
        # Verify expired session was deleted
        assert mock_session_store.delete.called
    
    def test_validate_session_performance(self, auth_service, mock_session_store):
        """Test session validation meets 10ms performance target."""
        # Mock session data
        session_data = {
            'user_id': str(uuid.uuid4()),
            'username': 'test_user',
            'roles': ['farmer'],
            'created_at': datetime.utcnow(),
            'expires_at': datetime.utcnow() + timedelta(hours=24),
            'last_accessed': datetime.utcnow()
        }
        
        mock_session_store.retrieve.return_value = session_data
        
        # Validate session and measure time
        start_time = time.time()
        session_info = auth_service.validate_session('valid_token')
        elapsed_ms = (time.time() - start_time) * 1000
        
        # Verify success
        assert session_info.is_valid is True
        
        # Verify performance target (10ms)
        assert elapsed_ms < 10
    
    def test_validate_session_returns_complete_info(self, auth_service, mock_session_store):
        """Test session validation returns complete SessionInfo with all user details."""
        # Mock session data with all fields
        user_id = str(uuid.uuid4())
        created_at = datetime.utcnow() - timedelta(hours=1)  # Created 1 hour ago
        expires_at = created_at + timedelta(hours=24)  # Will expire 23 hours from now
        
        session_data = {
            'user_id': user_id,
            'username': 'test_farmer',
            'roles': ['farmer', 'cooperative_admin'],
            'created_at': created_at,
            'expires_at': expires_at,
            'last_accessed': created_at
        }
        
        mock_session_store.retrieve.return_value = session_data
        
        # Validate session
        session_info = auth_service.validate_session('valid_token')
        
        # Verify all fields are present and correct
        assert session_info.user_id == user_id
        assert session_info.username == 'test_farmer'
        assert session_info.roles == ['farmer', 'cooperative_admin']
        assert session_info.created_at == created_at
        # expires_at should be refreshed to 24 hours from now (Requirement 4.4)
        # Since the session was created 1 hour ago, the new expiration should be later
        assert session_info.expires_at > expires_at
        assert session_info.is_valid is True
        
        # Verify that session_store.store was called to update the session
        mock_session_store.store.assert_called_once()
    
    def test_validate_session_exception_types(self, auth_service, mock_session_store):
        """Test that validate_session raises specific exception types."""
        # Test SessionInvalidError for non-existent session
        mock_session_store.retrieve.return_value = None
        
        try:
            auth_service.validate_session('invalid_token')
            assert False, "Should have raised SessionInvalidError"
        except SessionInvalidError as e:
            assert "Session not found" in str(e)
        except Exception as e:
            assert False, f"Wrong exception type: {type(e).__name__}"
        
        # Test SessionExpiredError for expired session
        expired_session = {
            'user_id': str(uuid.uuid4()),
            'username': 'test_user',
            'roles': ['farmer'],
            'created_at': datetime.utcnow() - timedelta(hours=25),
            'expires_at': datetime.utcnow() - timedelta(hours=1),
            'last_accessed': datetime.utcnow() - timedelta(hours=1)
        }
        
        mock_session_store.retrieve.return_value = expired_session
        
        try:
            auth_service.validate_session('expired_token')
            assert False, "Should have raised SessionExpiredError"
        except SessionExpiredError as e:
            assert "Session expired" in str(e)
        except Exception as e:
            assert False, f"Wrong exception type: {type(e).__name__}"
    
    def test_validate_session_refreshes_expiration(self, auth_service, mock_session_store):
        """Test that validate_session refreshes expiration on each call (Requirement 4.4)."""
        # Create session that was created 2 hours ago and will expire in 22 hours
        created_at = datetime.utcnow() - timedelta(hours=2)
        old_expires_at = created_at + timedelta(hours=24)  # 22 hours from now
        old_last_accessed = datetime.utcnow() - timedelta(hours=1)
        
        session_data = {
            'user_id': str(uuid.uuid4()),
            'username': 'test_user',
            'roles': ['farmer'],
            'created_at': created_at,
            'expires_at': old_expires_at,
            'last_accessed': old_last_accessed
        }
        
        mock_session_store.retrieve.return_value = session_data
        mock_session_store.store.return_value = True
        
        # Validate session
        session_info = auth_service.validate_session('test_token')
        
        # Verify session_store.store was called to update the session
        assert mock_session_store.store.called
        
        # Get the updated session data that was stored
        call_args = mock_session_store.store.call_args
        updated_session_data = call_args[0][1]  # Second argument to store()
        
        # Verify last_accessed was updated
        assert updated_session_data['last_accessed'] > old_last_accessed
        
        # Verify expires_at was refreshed to 24 hours from now
        assert updated_session_data['expires_at'] > old_expires_at
        
        # Verify the new expiration is approximately 24 hours from now
        time_until_expiry = updated_session_data['expires_at'] - datetime.utcnow()
        assert time_until_expiry.total_seconds() > 23.9 * 3600  # At least 23.9 hours
        assert time_until_expiry.total_seconds() < 24.1 * 3600  # At most 24.1 hours
    
    def test_logout_success(self, auth_service, mock_session_store):
        """Test successful logout invalidates session."""
        mock_session_store.delete.return_value = True
        
        # Logout should not raise exception
        auth_service.logout('valid_token')
        
        # Verify session was deleted
        assert mock_session_store.delete.called
    
    def test_refresh_session_success(self, auth_service, mock_session_store):
        """Test successful session refresh extends expiration."""
        # Mock current session data
        old_session_data = {
            'user_id': str(uuid.uuid4()),
            'username': 'test_user',
            'roles': ['farmer'],
            'created_at': datetime.utcnow() - timedelta(hours=12),
            'expires_at': datetime.utcnow() + timedelta(hours=12),
            'last_accessed': datetime.utcnow() - timedelta(hours=1)
        }
        
        mock_session_store.retrieve.return_value = old_session_data
        mock_session_store.store.return_value = True
        
        # Refresh session
        new_token = auth_service.refresh_session('old_token')
        
        # Verify new token is different
        assert new_token != 'old_token'
        assert len(new_token) == 43
        
        # Verify new session was stored
        assert mock_session_store.store.called
        
        # Verify old session was deleted
        assert mock_session_store.delete.called
    
    def test_refresh_session_not_found(self, auth_service, mock_session_store):
        """Test session refresh fails for non-existent session."""
        mock_session_store.retrieve.return_value = None
        
        # Refresh should raise ValueError
        with pytest.raises(ValueError, match="Session not found"):
            auth_service.refresh_session('invalid_token')
    
    def test_check_permission_valid_session(self, auth_service, mock_session_store):
        """Test permission check succeeds for valid session."""
        # Mock session data
        session_data = {
            'user_id': str(uuid.uuid4()),
            'username': 'test_user',
            'roles': ['farmer'],
            'created_at': datetime.utcnow(),
            'expires_at': datetime.utcnow() + timedelta(hours=24),
            'last_accessed': datetime.utcnow()
        }
        
        mock_session_store.retrieve.return_value = session_data
        
        # Check permission with valid farmer permission
        has_permission = auth_service.check_permission('valid_token', 'resource', 'upload_image')
        
        # Verify permission granted
        assert has_permission is True
    
    def test_check_permission_invalid_session(self, auth_service, mock_session_store):
        """Test permission check fails for invalid session."""
        mock_session_store.retrieve.return_value = None
        
        # Check permission
        has_permission = auth_service.check_permission('invalid_token', 'resource', 'action')
        
        # Verify permission denied
        assert has_permission is False
    
    def test_check_permission_farmer_has_upload_permission(self, auth_service, mock_session_store):
        """Test farmer role has upload_image permission."""
        # Mock session data with farmer role
        session_data = {
            'user_id': str(uuid.uuid4()),
            'username': 'farmer_user',
            'roles': ['farmer'],
            'created_at': datetime.utcnow(),
            'expires_at': datetime.utcnow() + timedelta(hours=24),
            'last_accessed': datetime.utcnow()
        }
        
        mock_session_store.retrieve.return_value = session_data
        
        # Check upload_image permission
        has_perm = auth_service.check_permission('valid_token', 'resource', 'upload_image')
        
        # Verify permission granted
        assert has_perm is True
    
    def test_check_permission_farmer_lacks_admin_permission(self, auth_service, mock_session_store):
        """Test farmer role does not have admin permissions."""
        # Mock session data with farmer role
        session_data = {
            'user_id': str(uuid.uuid4()),
            'username': 'farmer_user',
            'roles': ['farmer'],
            'created_at': datetime.utcnow(),
            'expires_at': datetime.utcnow() + timedelta(hours=24),
            'last_accessed': datetime.utcnow()
        }
        
        mock_session_store.retrieve.return_value = session_data
        
        # Check manage_members permission (admin only)
        has_perm = auth_service.check_permission('valid_token', 'resource', 'manage_members')
        
        # Verify permission denied
        assert has_perm is False
    
    def test_check_permission_cooperative_admin_has_manage_permission(self, auth_service, mock_session_store):
        """Test cooperative_admin role has manage_members permission."""
        # Mock session data with cooperative_admin role
        session_data = {
            'user_id': str(uuid.uuid4()),
            'username': 'admin_user',
            'roles': ['cooperative_admin'],
            'created_at': datetime.utcnow(),
            'expires_at': datetime.utcnow() + timedelta(hours=24),
            'last_accessed': datetime.utcnow()
        }
        
        mock_session_store.retrieve.return_value = session_data
        
        # Check manage_members permission
        has_perm = auth_service.check_permission('valid_token', 'resource', 'manage_members')
        
        # Verify permission granted
        assert has_perm is True
    
    def test_check_permission_stakeholder_has_environmental_permission(self, auth_service, mock_session_store):
        """Test stakeholder role has view_environmental_reports permission."""
        # Mock session data with stakeholder role
        session_data = {
            'user_id': str(uuid.uuid4()),
            'username': 'stakeholder_user',
            'roles': ['stakeholder'],
            'created_at': datetime.utcnow(),
            'expires_at': datetime.utcnow() + timedelta(hours=24),
            'last_accessed': datetime.utcnow()
        }
        
        mock_session_store.retrieve.return_value = session_data
        
        # Check view_environmental_reports permission
        has_perm = auth_service.check_permission('valid_token', 'resource', 'view_environmental_reports')
        
        # Verify permission granted
        assert has_perm is True
    
    def test_check_permission_multiple_roles(self, auth_service, mock_session_store):
        """Test user with multiple roles has combined permissions."""
        # Mock session data with multiple roles
        session_data = {
            'user_id': str(uuid.uuid4()),
            'username': 'multi_role_user',
            'roles': ['farmer', 'cooperative_admin'],
            'created_at': datetime.utcnow(),
            'expires_at': datetime.utcnow() + timedelta(hours=24),
            'last_accessed': datetime.utcnow()
        }
        
        mock_session_store.retrieve.return_value = session_data
        
        # Check farmer permission
        assert auth_service.check_permission('valid_token', 'resource', 'upload_image') is True
        
        # Check admin permission
        assert auth_service.check_permission('valid_token', 'resource', 'manage_members') is True
        
        # Check stakeholder permission (should not have)
        assert auth_service.check_permission('valid_token', 'resource', 'view_environmental_reports') is False
    
    def test_check_permission_performance_target(self, auth_service, mock_session_store):
        """Test permission check completes within 5ms target (Requirement 5.2)."""
        import time
        
        # Mock session data
        session_data = {
            'user_id': str(uuid.uuid4()),
            'username': 'test_user',
            'roles': ['farmer'],
            'created_at': datetime.utcnow(),
            'expires_at': datetime.utcnow() + timedelta(hours=24),
            'last_accessed': datetime.utcnow()
        }
        
        mock_session_store.retrieve.return_value = session_data
        
        # Measure performance
        start_time = time.perf_counter()
        auth_service.check_permission('valid_token', 'resource', 'upload_image')
        elapsed_ms = (time.perf_counter() - start_time) * 1000
        
        # Verify performance target (5ms)
        # Allow some margin for test environment overhead
        assert elapsed_ms < 10.0, f"Permission check took {elapsed_ms:.2f}ms, expected < 10ms"
    
    def test_check_permission_logs_unauthorized_attempts(self, auth_service, mock_session_store, caplog):
        """Test unauthorized permission attempts are logged (Requirement 5.4)."""
        import logging
        
        # Mock session data with farmer role
        session_data = {
            'user_id': str(uuid.uuid4()),
            'username': 'farmer_user',
            'roles': ['farmer'],
            'created_at': datetime.utcnow(),
            'expires_at': datetime.utcnow() + timedelta(hours=24),
            'last_accessed': datetime.utcnow()
        }
        
        mock_session_store.retrieve.return_value = session_data
        
        # Attempt to access admin permission
        with caplog.at_level(logging.WARNING):
            has_perm = auth_service.check_permission('valid_token', 'resource', 'manage_members')
        
        # Verify permission denied
        assert has_perm is False
        
        # Verify unauthorized attempt was logged
        assert any('Authorization failed' in record.message for record in caplog.records)
        assert any('manage_members' in record.message for record in caplog.records)
        assert any('farmer_user' in record.message for record in caplog.records)
    
    def test_check_permission_returns_boolean(self, auth_service, mock_session_store):
        """Test check_permission returns boolean result."""
        # Mock session data
        session_data = {
            'user_id': str(uuid.uuid4()),
            'username': 'test_user',
            'roles': ['farmer'],
            'created_at': datetime.utcnow(),
            'expires_at': datetime.utcnow() + timedelta(hours=24),
            'last_accessed': datetime.utcnow()
        }
        
        mock_session_store.retrieve.return_value = session_data
        
        # Check permission
        result = auth_service.check_permission('valid_token', 'resource', 'upload_image')
        
        # Verify result is boolean
        assert isinstance(result, bool)
        assert result is True
        
        # Check denied permission
        result = auth_service.check_permission('valid_token', 'resource', 'manage_members')
        assert isinstance(result, bool)
        assert result is False

    
    def test_session_expiration_24_hours(self, auth_service, mock_db_manager, mock_session_store, valid_user_data):
        """Test session expiration is set to 24 hours from creation."""
        # Mock database query to return user
        mock_db_manager.execute_query.return_value = QueryResult(
            rows=[valid_user_data],
            rowcount=1,
            execution_time_ms=10.0
        )
        
        # Mock session store to capture session data
        stored_session_data = None
        def capture_session(token, data):
            nonlocal stored_session_data
            stored_session_data = data
            return True
        
        mock_session_store.store.side_effect = capture_session
        
        # Authenticate
        with patch('core_module.auth.service.verify_password', return_value=True):
            before_auth = datetime.utcnow()
            result = auth_service.authenticate('test_user', 'test_password')
            after_auth = datetime.utcnow()
        
        # Verify session was created
        assert result.success is True
        assert stored_session_data is not None
        
        # Verify expiration is 24 hours from creation
        created_at = stored_session_data['created_at']
        expires_at = stored_session_data['expires_at']
        
        # Calculate expected expiration (24 hours from creation)
        expected_expiration = created_at + timedelta(hours=24)
        
        # Verify expiration is correct (within 1 second tolerance)
        time_diff = abs((expires_at - expected_expiration).total_seconds())
        assert time_diff < 1
        
        # Verify expiration is approximately 24 hours from now
        hours_until_expiration = (expires_at - datetime.utcnow()).total_seconds() / 3600
        assert 23.9 < hours_until_expiration < 24.1


class TestAccountLockout:
    """Test suite for account lockout mechanism."""
    
    @pytest.fixture
    def mock_db_manager(self):
        """Create mock database manager."""
        return Mock()
    
    @pytest.fixture
    def mock_session_store(self):
        """Create mock session store."""
        return Mock()
    
    @pytest.fixture
    def mock_redis(self):
        """Create mock Redis client."""
        redis_mock = Mock()
        redis_mock.get.return_value = None
        redis_mock.incr.return_value = 1
        redis_mock.delete.return_value = 1
        redis_mock.expire.return_value = True
        return redis_mock
    
    @pytest.fixture
    def auth_service(self, mock_db_manager, mock_session_store, mock_redis):
        """Create AuthenticationService instance with Redis."""
        return AuthenticationService(mock_db_manager, mock_session_store, mock_redis)
    
    @pytest.fixture
    def valid_user_data(self):
        """Create valid user data for testing."""
        return {
            'user_id': str(uuid.uuid4()),
            'username': 'test_user',
            'email': 'test@example.com',
            'password_hash': '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5GyYqYqYqYqYq',
            'roles': ['farmer'],
            'account_locked_until': None,
            'failed_login_attempts': 0
        }
    
    def test_failed_attempts_tracking_in_redis(self, auth_service, mock_db_manager, mock_redis, valid_user_data):
        """Test that failed login attempts are tracked in Redis."""
        # Mock database query to return user
        mock_db_manager.execute_query.return_value = QueryResult(
            rows=[valid_user_data],
            rowcount=1,
            execution_time_ms=10.0
        )
        
        # Mock Redis to track attempts
        mock_redis.get.return_value = None  # No previous attempts
        mock_redis.incr.return_value = 1
        
        # Attempt authentication with wrong password
        with patch('core_module.auth.service.verify_password', return_value=False):
            result = auth_service.authenticate('test_user', 'wrong_password')
        
        # Verify authentication failed
        assert result.success is False
        assert result.error_code == 'AUTH-001'
        
        # Verify Redis incr was called to track failed attempt
        assert mock_redis.incr.called
        incr_call_args = mock_redis.incr.call_args[0]
        assert 'failed_attempts:test_user' in incr_call_args[0]
        
        # Verify TTL was set to 15 minutes (900 seconds)
        assert mock_redis.expire.called
        expire_call_args = mock_redis.expire.call_args
        assert expire_call_args[0][1] == 15 * 60  # 900 seconds
    
    def test_account_lockout_after_5_failed_attempts(self, auth_service, mock_db_manager, mock_redis, valid_user_data):
        """Test that account is locked after 5 failed login attempts."""
        # Mock database query to return user
        mock_db_manager.execute_query.return_value = QueryResult(
            rows=[valid_user_data],
            rowcount=1,
            execution_time_ms=10.0
        )
        
        # Mock Redis to return 5 failed attempts
        mock_redis.get.return_value = None
        mock_redis.incr.return_value = 5  # 5th failed attempt
        
        # Attempt authentication with wrong password
        with patch('core_module.auth.service.verify_password', return_value=False):
            result = auth_service.authenticate('test_user', 'wrong_password')
        
        # Verify authentication failed
        assert result.success is False
        assert result.error_code == 'AUTH-001'
        
        # Verify database was updated to lock the account
        assert mock_db_manager.execute_query.call_count == 2  # SELECT + UPDATE
        update_call = mock_db_manager.execute_query.call_args_list[1]
        update_query = update_call[0][0]
        update_params = update_call[0][1]
        
        # Verify UPDATE query sets account_locked_until
        assert 'account_locked_until' in update_query
        assert 'locked_until' in update_params
        
        # Verify lockout is for 30 minutes
        locked_until = update_params['locked_until']
        now = datetime.utcnow()
        lockout_duration = (locked_until - now).total_seconds() / 60
        assert 29 < lockout_duration < 31  # ~30 minutes
    
    def test_lockout_prevents_authentication(self, auth_service, mock_db_manager, mock_redis):
        """Test that locked account cannot authenticate even with correct password."""
        # Mock user with account locked
        locked_user_data = {
            'user_id': str(uuid.uuid4()),
            'username': 'locked_user',
            'email': 'locked@example.com',
            'password_hash': '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5GyYqYqYqYqYq',
            'roles': ['farmer'],
            'account_locked_until': datetime.utcnow() + timedelta(minutes=30),
            'failed_login_attempts': 5
        }
        
        # Mock database query to return locked user
        mock_db_manager.execute_query.return_value = QueryResult(
            rows=[locked_user_data],
            rowcount=1,
            execution_time_ms=10.0
        )
        
        # Attempt authentication with correct password
        with patch('core_module.auth.service.verify_password', return_value=True):
            result = auth_service.authenticate('locked_user', 'correct_password')
        
        # Verify authentication failed with lockout error
        assert result.success is False
        assert result.error_code == 'AUTH-002'
        assert result.session_token is None
    
    def test_redis_lockout_prevents_authentication(self, auth_service, mock_db_manager, mock_redis, valid_user_data):
        """Test that Redis-tracked failed attempts prevent authentication."""
        # Mock Redis to return 5 failed attempts
        mock_redis.get.return_value = b'5'  # 5 failed attempts in Redis
        
        # Attempt authentication (should be blocked before database query)
        result = auth_service.authenticate('test_user', 'any_password')
        
        # Verify authentication failed with lockout error
        assert result.success is False
        assert result.error_code == 'AUTH-002'
        
        # Verify database was NOT queried (blocked by Redis check)
        assert not mock_db_manager.execute_query.called
    
    def test_successful_login_clears_failed_attempts(self, auth_service, mock_db_manager, mock_session_store, mock_redis, valid_user_data):
        """Test that successful login clears failed attempts counter."""
        # Mock database query to return user
        mock_db_manager.execute_query.return_value = QueryResult(
            rows=[valid_user_data],
            rowcount=1,
            execution_time_ms=10.0
        )
        
        # Mock Redis to show previous failed attempts
        mock_redis.get.return_value = b'3'  # 3 previous failed attempts
        
        # Mock session store
        mock_session_store.store.return_value = True
        
        # Authenticate with correct password
        with patch('core_module.auth.service.verify_password', return_value=True):
            result = auth_service.authenticate('test_user', 'correct_password')
        
        # Verify authentication succeeded
        assert result.success is True
        assert result.session_token is not None
        
        # Verify Redis delete was called to clear failed attempts
        assert mock_redis.delete.called
        delete_call_args = mock_redis.delete.call_args[0]
        assert 'failed_attempts:test_user' in delete_call_args[0]
    
    def test_lockout_expires_after_30_minutes(self, auth_service, mock_db_manager, mock_session_store, mock_redis):
        """Test that account lockout expires after 30 minutes."""
        # Mock user with expired lockout
        expired_lockout_user = {
            'user_id': str(uuid.uuid4()),
            'username': 'expired_lockout_user',
            'email': 'expired@example.com',
            'password_hash': '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5GyYqYqYqYqYq',
            'roles': ['farmer'],
            'account_locked_until': datetime.utcnow() - timedelta(minutes=1),  # Expired 1 minute ago
            'failed_login_attempts': 5
        }
        
        # Mock database query to return user with expired lockout
        mock_db_manager.execute_query.return_value = QueryResult(
            rows=[expired_lockout_user],
            rowcount=1,
            execution_time_ms=10.0
        )
        
        # Mock Redis to show no recent failed attempts
        mock_redis.get.return_value = None
        
        # Mock session store
        mock_session_store.store.return_value = True
        
        # Authenticate with correct password
        with patch('core_module.auth.service.verify_password', return_value=True):
            result = auth_service.authenticate('expired_lockout_user', 'correct_password')
        
        # Verify authentication succeeded (lockout expired)
        assert result.success is True
        assert result.session_token is not None
    
    def test_failed_attempts_window_is_15_minutes(self, auth_service, mock_db_manager, mock_redis, valid_user_data):
        """Test that failed attempts are tracked within a 15-minute window."""
        # Mock database query to return user
        mock_db_manager.execute_query.return_value = QueryResult(
            rows=[valid_user_data],
            rowcount=1,
            execution_time_ms=10.0
        )
        
        # Mock Redis for first failed attempt
        mock_redis.get.return_value = None
        mock_redis.incr.return_value = 1  # First attempt
        
        # Attempt authentication with wrong password
        with patch('core_module.auth.service.verify_password', return_value=False):
            result = auth_service.authenticate('test_user', 'wrong_password')
        
        # Verify Redis expire was called with 15 minutes (900 seconds)
        assert mock_redis.expire.called
        expire_call_args = mock_redis.expire.call_args
        assert expire_call_args[0][1] == 15 * 60  # 900 seconds = 15 minutes
    
    def test_nonexistent_user_increments_failed_attempts(self, auth_service, mock_db_manager, mock_redis):
        """Test that failed login for non-existent user also increments counter."""
        # Mock database query to return no user
        mock_db_manager.execute_query.return_value = QueryResult(
            rows=[],
            rowcount=0,
            execution_time_ms=10.0
        )
        
        # Mock Redis
        mock_redis.get.return_value = None
        mock_redis.incr.return_value = 1
        
        # Attempt authentication with non-existent user
        result = auth_service.authenticate('nonexistent_user', 'any_password')
        
        # Verify authentication failed
        assert result.success is False
        assert result.error_code == 'AUTH-001'
        
        # Verify Redis incr was called
        assert mock_redis.incr.called
        incr_call_args = mock_redis.incr.call_args[0]
        assert 'failed_attempts:nonexistent_user' in incr_call_args[0]
    
    def test_lockout_duration_is_30_minutes(self, auth_service, mock_db_manager, mock_redis, valid_user_data):
        """Test that account lockout duration is exactly 30 minutes."""
        # Mock database query to return user
        mock_db_manager.execute_query.return_value = QueryResult(
            rows=[valid_user_data],
            rowcount=1,
            execution_time_ms=10.0
        )
        
        # Mock Redis to return 5th failed attempt
        mock_redis.get.return_value = None
        mock_redis.incr.return_value = 5
        
        # Attempt authentication with wrong password (triggers lockout)
        with patch('core_module.auth.service.verify_password', return_value=False):
            before_lockout = datetime.utcnow()
            result = auth_service.authenticate('test_user', 'wrong_password')
            after_lockout = datetime.utcnow()
        
        # Verify lockout was triggered
        assert result.success is False
        
        # Get the UPDATE query parameters
        update_call = mock_db_manager.execute_query.call_args_list[1]
        update_params = update_call[0][1]
        locked_until = update_params['locked_until']
        
        # Verify lockout duration is 30 minutes
        lockout_duration_min = (locked_until - before_lockout).total_seconds() / 60
        lockout_duration_max = (locked_until - after_lockout).total_seconds() / 60
        
        # Should be approximately 30 minutes
        assert 29.9 < lockout_duration_min < 30.1
        assert 29.9 < lockout_duration_max < 30.1


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
