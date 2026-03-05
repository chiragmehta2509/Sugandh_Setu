"""
Data models for authentication and session management.
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional, List


# Custom exceptions for session validation
class SessionInvalidError(Exception):
    """Raised when a session token is invalid or not found."""
    pass


class SessionExpiredError(Exception):
    """Raised when a session token has expired."""
    pass


@dataclass
class User:
    """
    User model representing a platform user.
    
    Attributes:
        user_id: Unique user identifier (UUID)
        username: User's username (max 100 chars)
        email: User's email address (RFC 5322 compliant)
        password_hash: bcrypt hashed password with work factor 12
        roles: List of assigned roles (farmer, cooperative_admin, stakeholder)
        created_at: Account creation timestamp
        updated_at: Last update timestamp
        last_login: Last successful login timestamp
        account_locked_until: Account lockout expiration timestamp
        failed_login_attempts: Count of consecutive failed login attempts
    """
    user_id: str
    username: str
    email: str
    password_hash: str
    roles: List[str]
    created_at: datetime
    updated_at: datetime
    last_login: Optional[datetime] = None
    account_locked_until: Optional[datetime] = None
    failed_login_attempts: int = 0


@dataclass
class Session:
    """
    Session model representing an active user session.
    
    Attributes:
        session_id: Unique session identifier (UUID)
        user_id: Associated user identifier
        token: Cryptographically secure session token (256 bits)
        created_at: Session creation timestamp
        expires_at: Session expiration timestamp (24 hours from creation)
        last_accessed: Last activity timestamp
        ip_address: Client IP address
        user_agent: Client user agent string
    """
    session_id: str
    user_id: str
    token: str
    created_at: datetime
    expires_at: datetime
    last_accessed: datetime
    ip_address: str
    user_agent: str


@dataclass
class AuthResult:
    """
    Result of an authentication attempt.
    
    Attributes:
        success: Whether authentication succeeded
        session_token: Session token if successful
        user_id: User identifier if successful
        roles: List of user roles if successful
        error_code: Error code if failed (e.g., AUTH-001, AUTH-002)
    """
    success: bool
    session_token: Optional[str] = None
    user_id: Optional[str] = None
    roles: List[str] = field(default_factory=list)
    error_code: Optional[str] = None


@dataclass
class SessionInfo:
    """
    Information about a validated session.
    
    Attributes:
        user_id: Associated user identifier
        username: User's username
        roles: List of user roles
        created_at: Session creation timestamp
        expires_at: Session expiration timestamp
        is_valid: Whether the session is currently valid
    """
    user_id: str
    username: str
    roles: List[str]
    created_at: datetime
    expires_at: datetime
    is_valid: bool
