"""
Authentication module for user authentication and session management.
"""

from core_module.auth.service import AuthenticationService
from core_module.auth.session_store import SessionStore
from core_module.auth.models import User, Session, AuthResult, SessionInfo
from core_module.auth.password import hash_password, verify_password
from core_module.auth.token import generate_session_token
from core_module.auth.permissions import (
    Role,
    Permission,
    PERMISSIONS,
    get_permissions_for_role,
    get_permissions_for_roles,
    has_permission,
    validate_role,
    get_all_roles,
)

__all__ = [
    "AuthenticationService",
    "SessionStore",
    "User",
    "Session",
    "AuthResult",
    "SessionInfo",
    "hash_password",
    "verify_password",
    "generate_session_token",
    "Role",
    "Permission",
    "PERMISSIONS",
    "get_permissions_for_role",
    "get_permissions_for_roles",
    "has_permission",
    "validate_role",
    "get_all_roles",
]
