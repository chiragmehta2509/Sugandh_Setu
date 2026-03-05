"""
Unit tests for authentication data models.
"""

import pytest
from datetime import datetime, timedelta
from core_module.auth.models import User, Session, AuthResult, SessionInfo


class TestUserModel:
    """Tests for User dataclass."""
    
    def test_user_creation_with_all_fields(self):
        """Test creating a User with all fields."""
        now = datetime.utcnow()
        user = User(
            user_id="123e4567-e89b-12d3-a456-426614174000",
            username="testuser",
            email="test@example.com",
            password_hash="$2b$12$hashedpassword",
            roles=["farmer"],
            created_at=now,
            updated_at=now,
            last_login=now,
            account_locked_until=None,
            failed_login_attempts=0
        )
        
        assert user.user_id == "123e4567-e89b-12d3-a456-426614174000"
        assert user.username == "testuser"
        assert user.email == "test@example.com"
        assert user.password_hash == "$2b$12$hashedpassword"
        assert user.roles == ["farmer"]
        assert user.created_at == now
        assert user.updated_at == now
        assert user.last_login == now
        assert user.account_locked_until is None
        assert user.failed_login_attempts == 0
    
    def test_user_creation_with_minimal_fields(self):
        """Test creating a User with minimal required fields."""
        now = datetime.utcnow()
        user = User(
            user_id="123e4567-e89b-12d3-a456-426614174000",
            username="testuser",
            email="test@example.com",
            password_hash="$2b$12$hashedpassword",
            roles=["farmer"],
            created_at=now,
            updated_at=now
        )
        
        assert user.last_login is None
        assert user.account_locked_until is None
        assert user.failed_login_attempts == 0
    
    def test_user_with_multiple_roles(self):
        """Test User with multiple roles."""
        now = datetime.utcnow()
        user = User(
            user_id="123e4567-e89b-12d3-a456-426614174000",
            username="admin",
            email="admin@example.com",
            password_hash="$2b$12$hashedpassword",
            roles=["farmer", "cooperative_admin"],
            created_at=now,
            updated_at=now
        )
        
        assert len(user.roles) == 2
        assert "farmer" in user.roles
        assert "cooperative_admin" in user.roles
    
    def test_user_with_lockout(self):
        """Test User with account lockout."""
        now = datetime.utcnow()
        lockout_time = now + timedelta(minutes=30)
        user = User(
            user_id="123e4567-e89b-12d3-a456-426614174000",
            username="lockeduser",
            email="locked@example.com",
            password_hash="$2b$12$hashedpassword",
            roles=["farmer"],
            created_at=now,
            updated_at=now,
            account_locked_until=lockout_time,
            failed_login_attempts=5
        )
        
        assert user.account_locked_until == lockout_time
        assert user.failed_login_attempts == 5


class TestSessionModel:
    """Tests for Session dataclass."""
    
    def test_session_creation(self):
        """Test creating a Session with all fields."""
        now = datetime.utcnow()
        expires = now + timedelta(hours=24)
        session = Session(
            session_id="session-123",
            user_id="user-456",
            token="secure_token_256_bits",
            created_at=now,
            expires_at=expires,
            last_accessed=now,
            ip_address="192.168.1.1",
            user_agent="Mozilla/5.0"
        )
        
        assert session.session_id == "session-123"
        assert session.user_id == "user-456"
        assert session.token == "secure_token_256_bits"
        assert session.created_at == now
        assert session.expires_at == expires
        assert session.last_accessed == now
        assert session.ip_address == "192.168.1.1"
        assert session.user_agent == "Mozilla/5.0"
    
    def test_session_expiration_24_hours(self):
        """Test that session expiration is 24 hours from creation."""
        now = datetime.utcnow()
        expires = now + timedelta(hours=24)
        session = Session(
            session_id="session-123",
            user_id="user-456",
            token="secure_token",
            created_at=now,
            expires_at=expires,
            last_accessed=now,
            ip_address="192.168.1.1",
            user_agent="Mozilla/5.0"
        )
        
        time_diff = session.expires_at - session.created_at
        assert time_diff == timedelta(hours=24)


class TestAuthResultModel:
    """Tests for AuthResult dataclass."""
    
    def test_auth_result_success(self):
        """Test successful authentication result."""
        result = AuthResult(
            success=True,
            session_token="token123",
            user_id="user456",
            roles=["farmer"],
            error_code=None
        )
        
        assert result.success is True
        assert result.session_token == "token123"
        assert result.user_id == "user456"
        assert result.roles == ["farmer"]
        assert result.error_code is None
    
    def test_auth_result_failure(self):
        """Test failed authentication result."""
        result = AuthResult(
            success=False,
            session_token=None,
            user_id=None,
            roles=[],
            error_code="AUTH-001"
        )
        
        assert result.success is False
        assert result.session_token is None
        assert result.user_id is None
        assert result.roles == []
        assert result.error_code == "AUTH-001"
    
    def test_auth_result_with_defaults(self):
        """Test AuthResult with default values."""
        result = AuthResult(success=False, error_code="AUTH-002")
        
        assert result.success is False
        assert result.session_token is None
        assert result.user_id is None
        assert result.roles == []
        assert result.error_code == "AUTH-002"


class TestSessionInfoModel:
    """Tests for SessionInfo dataclass."""
    
    def test_session_info_valid(self):
        """Test valid session info."""
        now = datetime.utcnow()
        expires = now + timedelta(hours=24)
        info = SessionInfo(
            user_id="user123",
            username="testuser",
            roles=["farmer"],
            created_at=now,
            expires_at=expires,
            is_valid=True
        )
        
        assert info.user_id == "user123"
        assert info.username == "testuser"
        assert info.roles == ["farmer"]
        assert info.created_at == now
        assert info.expires_at == expires
        assert info.is_valid is True
    
    def test_session_info_invalid(self):
        """Test invalid session info."""
        now = datetime.utcnow()
        expires = now - timedelta(hours=1)  # Expired
        info = SessionInfo(
            user_id="user123",
            username="testuser",
            roles=["farmer"],
            created_at=now - timedelta(hours=25),
            expires_at=expires,
            is_valid=False
        )
        
        assert info.is_valid is False
        assert info.expires_at < now
    
    def test_session_info_multiple_roles(self):
        """Test session info with multiple roles."""
        now = datetime.utcnow()
        expires = now + timedelta(hours=24)
        info = SessionInfo(
            user_id="admin123",
            username="admin",
            roles=["farmer", "cooperative_admin", "stakeholder"],
            created_at=now,
            expires_at=expires,
            is_valid=True
        )
        
        assert len(info.roles) == 3
        assert "farmer" in info.roles
        assert "cooperative_admin" in info.roles
        assert "stakeholder" in info.roles
