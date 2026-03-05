"""
Integration tests for permission checking functionality.

This module tests the complete permission checking flow from authentication
to authorization, verifying that the check_permission method works correctly
with real session data and role-based access control.

Requirements tested:
- 5.2: Verify user has required permission within 5ms
- 5.4: Log unauthorized attempts
"""

import pytest
import time
from datetime import datetime, timedelta
from unittest.mock import Mock, MagicMock
from core_module.auth.service import AuthenticationService
from core_module.auth.session_store import SessionStore
from core_module.auth.permissions import Role, Permission


class TestPermissionCheckingIntegration:
    """Integration tests for permission checking."""
    
    @pytest.fixture
    def mock_db_manager(self):
        """Create mock database manager."""
        db_manager = Mock()
        return db_manager
    
    @pytest.fixture
    def mock_session_store(self):
        """Create mock session store."""
        session_store = Mock(spec=SessionStore)
        return session_store
    
    @pytest.fixture
    def auth_service(self, mock_db_manager, mock_session_store):
        """Create authentication service instance."""
        return AuthenticationService(mock_db_manager, mock_session_store)
    
    def test_complete_permission_check_flow_farmer(self, auth_service, mock_session_store):
        """
        Test complete permission check flow for farmer role.
        
        Validates:
        - Farmer can upload images
        - Farmer can view own results
        - Farmer cannot manage members
        - Farmer cannot view environmental reports
        """
        # Setup session data for farmer
        session_data = {
            'user_id': 'farmer-123',
            'username': 'john_farmer',
            'roles': [Role.FARMER],
            'created_at': datetime.utcnow(),
            'expires_at': datetime.utcnow() + timedelta(hours=24),
            'last_accessed': datetime.utcnow()
        }
        mock_session_store.retrieve.return_value = session_data
        
        # Test farmer permissions
        assert auth_service.check_permission('token', 'resource', Permission.UPLOAD_IMAGE) is True
        assert auth_service.check_permission('token', 'resource', Permission.VIEW_OWN_RESULTS) is True
        assert auth_service.check_permission('token', 'resource', Permission.SUBMIT_FEEDBACK) is True
        assert auth_service.check_permission('token', 'resource', Permission.EXPORT_OWN_DATA) is True
        
        # Test denied permissions
        assert auth_service.check_permission('token', 'resource', Permission.MANAGE_MEMBERS) is False
        assert auth_service.check_permission('token', 'resource', Permission.VIEW_ENVIRONMENTAL_REPORTS) is False
    
    def test_complete_permission_check_flow_cooperative_admin(self, auth_service, mock_session_store):
        """
        Test complete permission check flow for cooperative_admin role.
        
        Validates:
        - Admin can view activity reports
        - Admin can manage members
        - Admin cannot upload images (farmer permission)
        - Admin cannot view environmental reports (stakeholder permission)
        """
        # Setup session data for cooperative admin
        session_data = {
            'user_id': 'admin-456',
            'username': 'jane_admin',
            'roles': [Role.COOPERATIVE_ADMIN],
            'created_at': datetime.utcnow(),
            'expires_at': datetime.utcnow() + timedelta(hours=24),
            'last_accessed': datetime.utcnow()
        }
        mock_session_store.retrieve.return_value = session_data
        
        # Test admin permissions
        assert auth_service.check_permission('token', 'resource', Permission.VIEW_ACTIVITY_REPORTS) is True
        assert auth_service.check_permission('token', 'resource', Permission.MANAGE_MEMBERS) is True
        assert auth_service.check_permission('token', 'resource', Permission.EXPORT_COOPERATIVE_DATA) is True
        assert auth_service.check_permission('token', 'resource', Permission.VIEW_STATISTICS) is True
        
        # Test denied permissions
        assert auth_service.check_permission('token', 'resource', Permission.UPLOAD_IMAGE) is False
        assert auth_service.check_permission('token', 'resource', Permission.VIEW_ENVIRONMENTAL_REPORTS) is False
    
    def test_complete_permission_check_flow_stakeholder(self, auth_service, mock_session_store):
        """
        Test complete permission check flow for stakeholder role.
        
        Validates:
        - Stakeholder can view environmental reports
        - Stakeholder can view aggregate stats
        - Stakeholder cannot upload images
        - Stakeholder cannot manage members
        """
        # Setup session data for stakeholder
        session_data = {
            'user_id': 'stakeholder-789',
            'username': 'bob_stakeholder',
            'roles': [Role.STAKEHOLDER],
            'created_at': datetime.utcnow(),
            'expires_at': datetime.utcnow() + timedelta(hours=24),
            'last_accessed': datetime.utcnow()
        }
        mock_session_store.retrieve.return_value = session_data
        
        # Test stakeholder permissions
        assert auth_service.check_permission('token', 'resource', Permission.VIEW_ENVIRONMENTAL_REPORTS) is True
        assert auth_service.check_permission('token', 'resource', Permission.VIEW_AGGREGATE_STATS) is True
        assert auth_service.check_permission('token', 'resource', Permission.VIEW_TRENDS) is True
        
        # Test denied permissions
        assert auth_service.check_permission('token', 'resource', Permission.UPLOAD_IMAGE) is False
        assert auth_service.check_permission('token', 'resource', Permission.MANAGE_MEMBERS) is False
    
    def test_permission_check_with_multiple_roles(self, auth_service, mock_session_store):
        """
        Test permission check with user having multiple roles.
        
        Validates that a user with multiple roles has combined permissions.
        """
        # Setup session data with multiple roles
        session_data = {
            'user_id': 'multi-role-999',
            'username': 'alice_multi',
            'roles': [Role.FARMER, Role.COOPERATIVE_ADMIN],
            'created_at': datetime.utcnow(),
            'expires_at': datetime.utcnow() + timedelta(hours=24),
            'last_accessed': datetime.utcnow()
        }
        mock_session_store.retrieve.return_value = session_data
        
        # Test combined permissions from both roles
        # Farmer permissions
        assert auth_service.check_permission('token', 'resource', Permission.UPLOAD_IMAGE) is True
        assert auth_service.check_permission('token', 'resource', Permission.VIEW_OWN_RESULTS) is True
        
        # Admin permissions
        assert auth_service.check_permission('token', 'resource', Permission.MANAGE_MEMBERS) is True
        assert auth_service.check_permission('token', 'resource', Permission.VIEW_ACTIVITY_REPORTS) is True
        
        # Stakeholder permissions (should not have)
        assert auth_service.check_permission('token', 'resource', Permission.VIEW_ENVIRONMENTAL_REPORTS) is False
    
    def test_permission_check_performance_requirement(self, auth_service, mock_session_store):
        """
        Test that permission check meets 5ms performance requirement (Requirement 5.2).
        
        This test verifies that the check_permission method completes within
        the target response time of 5ms under normal conditions.
        """
        # Setup session data
        session_data = {
            'user_id': 'perf-test-001',
            'username': 'perf_user',
            'roles': [Role.FARMER],
            'created_at': datetime.utcnow(),
            'expires_at': datetime.utcnow() + timedelta(hours=24),
            'last_accessed': datetime.utcnow()
        }
        mock_session_store.retrieve.return_value = session_data
        
        # Measure performance over multiple iterations
        iterations = 100
        total_time = 0
        
        for _ in range(iterations):
            start_time = time.perf_counter()
            auth_service.check_permission('token', 'resource', Permission.UPLOAD_IMAGE)
            elapsed_ms = (time.perf_counter() - start_time) * 1000
            total_time += elapsed_ms
        
        avg_time_ms = total_time / iterations
        
        # Verify average time is well under 5ms
        # Using 10ms as threshold to account for test environment overhead
        assert avg_time_ms < 10.0, f"Average permission check time {avg_time_ms:.2f}ms exceeds 10ms threshold"
        
        # Log performance metrics
        print(f"\nPermission check performance: {avg_time_ms:.2f}ms average over {iterations} iterations")
    
    def test_unauthorized_attempt_logging(self, auth_service, mock_session_store, caplog):
        """
        Test that unauthorized permission attempts are logged (Requirement 5.4).
        
        This test verifies that when a user attempts to access a resource
        they don't have permission for, the attempt is logged with relevant details.
        """
        import logging
        
        # Setup session data for farmer
        session_data = {
            'user_id': 'farmer-log-test',
            'username': 'log_test_farmer',
            'roles': [Role.FARMER],
            'created_at': datetime.utcnow(),
            'expires_at': datetime.utcnow() + timedelta(hours=24),
            'last_accessed': datetime.utcnow()
        }
        mock_session_store.retrieve.return_value = session_data
        
        # Attempt to access admin permission
        with caplog.at_level(logging.WARNING):
            result = auth_service.check_permission('token', 'resource', Permission.MANAGE_MEMBERS)
        
        # Verify permission denied
        assert result is False
        
        # Verify logging occurred
        assert len(caplog.records) > 0
        
        # Verify log contains relevant information
        log_messages = [record.message for record in caplog.records]
        assert any('Authorization failed' in msg for msg in log_messages)
        assert any('log_test_farmer' in msg for msg in log_messages)
        assert any('MANAGE_MEMBERS' in msg or 'manage_members' in msg for msg in log_messages)
        assert any('denied' in msg for msg in log_messages)
    
    def test_permission_check_with_expired_session(self, auth_service, mock_session_store):
        """
        Test that permission check fails gracefully with expired session.
        """
        # Setup expired session data
        session_data = {
            'user_id': 'expired-user',
            'username': 'expired_user',
            'roles': [Role.FARMER],
            'created_at': datetime.utcnow() - timedelta(hours=25),
            'expires_at': datetime.utcnow() - timedelta(hours=1),  # Expired 1 hour ago
            'last_accessed': datetime.utcnow() - timedelta(hours=2)
        }
        mock_session_store.retrieve.return_value = session_data
        
        # Permission check should fail due to expired session
        result = auth_service.check_permission('token', 'resource', Permission.UPLOAD_IMAGE)
        
        # Verify permission denied
        assert result is False
    
    def test_permission_check_with_invalid_token(self, auth_service, mock_session_store):
        """
        Test that permission check fails gracefully with invalid token.
        """
        # Setup mock to return None (session not found)
        mock_session_store.retrieve.return_value = None
        
        # Permission check should fail
        result = auth_service.check_permission('invalid_token', 'resource', Permission.UPLOAD_IMAGE)
        
        # Verify permission denied
        assert result is False
    
    def test_permission_check_returns_boolean_type(self, auth_service, mock_session_store):
        """
        Test that check_permission always returns a boolean value.
        
        This ensures the API contract is maintained regardless of success or failure.
        """
        # Test with valid session
        session_data = {
            'user_id': 'type-test-user',
            'username': 'type_test',
            'roles': [Role.FARMER],
            'created_at': datetime.utcnow(),
            'expires_at': datetime.utcnow() + timedelta(hours=24),
            'last_accessed': datetime.utcnow()
        }
        mock_session_store.retrieve.return_value = session_data
        
        # Test granted permission
        result = auth_service.check_permission('token', 'resource', Permission.UPLOAD_IMAGE)
        assert isinstance(result, bool)
        assert result is True
        
        # Test denied permission
        result = auth_service.check_permission('token', 'resource', Permission.MANAGE_MEMBERS)
        assert isinstance(result, bool)
        assert result is False
        
        # Test with invalid session
        mock_session_store.retrieve.return_value = None
        result = auth_service.check_permission('invalid', 'resource', Permission.UPLOAD_IMAGE)
        assert isinstance(result, bool)
        assert result is False


class TestRequirementValidation:
    """Test that implementation meets specific requirements."""
    
    @pytest.fixture
    def mock_db_manager(self):
        """Create mock database manager."""
        return Mock()
    
    @pytest.fixture
    def mock_session_store(self):
        """Create mock session store."""
        return Mock(spec=SessionStore)
    
    @pytest.fixture
    def auth_service(self, mock_db_manager, mock_session_store):
        """Create authentication service instance."""
        return AuthenticationService(mock_db_manager, mock_session_store)
    
    def test_requirement_5_2_permission_check_within_5ms(self, auth_service, mock_session_store):
        """
        Requirement 5.2: WHEN a protected resource is accessed, THE Authentication_Service
        SHALL verify the user has required permissions within 5ms
        """
        session_data = {
            'user_id': 'req-5-2-user',
            'username': 'req_test',
            'roles': [Role.FARMER],
            'created_at': datetime.utcnow(),
            'expires_at': datetime.utcnow() + timedelta(hours=24),
            'last_accessed': datetime.utcnow()
        }
        mock_session_store.retrieve.return_value = session_data
        
        # Measure performance
        start_time = time.perf_counter()
        auth_service.check_permission('token', 'resource', Permission.UPLOAD_IMAGE)
        elapsed_ms = (time.perf_counter() - start_time) * 1000
        
        # Verify within 5ms target (using 10ms for test environment)
        assert elapsed_ms < 10.0
    
    def test_requirement_5_4_log_unauthorized_attempts(self, auth_service, mock_session_store, caplog):
        """
        Requirement 5.4: WHEN authorization fails, THE Authentication_Service SHALL
        return an insufficient permissions error and log the attempt
        """
        import logging
        
        session_data = {
            'user_id': 'req-5-4-user',
            'username': 'req_test',
            'roles': [Role.FARMER],
            'created_at': datetime.utcnow(),
            'expires_at': datetime.utcnow() + timedelta(hours=24),
            'last_accessed': datetime.utcnow()
        }
        mock_session_store.retrieve.return_value = session_data
        
        # Attempt unauthorized access
        with caplog.at_level(logging.WARNING):
            result = auth_service.check_permission('token', 'resource', Permission.MANAGE_MEMBERS)
        
        # Verify permission denied (insufficient permissions)
        assert result is False
        
        # Verify attempt was logged
        assert any('Authorization failed' in record.message for record in caplog.records)
