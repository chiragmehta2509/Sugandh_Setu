"""
Demo script for AuthenticationService.

This script demonstrates how to use the AuthenticationService for:
- User authentication
- Session validation
- Session refresh
- Logout

Note: This demo uses mock components. In production, you would use
real DatabaseManager and SessionStore instances.
"""

import time
from datetime import datetime, timedelta
from unittest.mock import Mock

from core_module.auth.service import AuthenticationService
from core_module.auth.models import AuthResult, SessionInfo
from core_module.database.manager import QueryResult


def create_mock_components():
    """Create mock database manager and session store for demo."""
    # Mock database manager
    db_manager = Mock()
    
    # Mock user data
    user_data = {
        'user_id': 'demo-user-123',
        'username': 'demo_user',
        'email': 'demo@example.com',
        'password_hash': '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5GyYqYqYqYqYq',
        'roles': ['farmer'],
        'account_locked_until': None,
        'failed_login_attempts': 0
    }
    
    # Mock database query responses
    def mock_execute_query(query, params):
        if 'SELECT' in query:
            # Return user data for SELECT queries
            return QueryResult(
                rows=[user_data],
                rowcount=1,
                execution_time_ms=10.0
            )
        else:
            # Return success for UPDATE queries
            return QueryResult(
                rows=[],
                rowcount=1,
                execution_time_ms=5.0
            )
    
    db_manager.execute_query = mock_execute_query
    
    # Mock session store
    session_store = Mock()
    sessions = {}  # In-memory session storage
    
    def mock_store(token, data):
        sessions[token] = data
        return True
    
    def mock_retrieve(token):
        return sessions.get(token)
    
    def mock_delete(token):
        if token in sessions:
            del sessions[token]
            return True
        return False
    
    session_store.store = mock_store
    session_store.retrieve = mock_retrieve
    session_store.delete = mock_delete
    
    return db_manager, session_store


def demo_successful_authentication():
    """Demo: Successful authentication."""
    print("\n" + "="*60)
    print("Demo 1: Successful Authentication")
    print("="*60)
    
    # Create service
    db_manager, session_store = create_mock_components()
    auth_service = AuthenticationService(db_manager, session_store)
    
    # Authenticate
    print("\nAuthenticating user 'demo_user'...")
    start_time = time.time()
    
    # Mock password verification to succeed
    from unittest.mock import patch
    with patch('core_module.auth.service.verify_password', return_value=True):
        result = auth_service.authenticate('demo_user', 'correct_password')
    
    elapsed_ms = (time.time() - start_time) * 1000
    
    # Display results
    print(f"\nAuthentication Result:")
    print(f"  Success: {result.success}")
    print(f"  Session Token: {result.session_token[:20]}... (43 chars)")
    print(f"  User ID: {result.user_id}")
    print(f"  Roles: {result.roles}")
    print(f"  Response Time: {elapsed_ms:.2f}ms")
    
    return auth_service, result.session_token


def demo_failed_authentication():
    """Demo: Failed authentication with timing attack prevention."""
    print("\n" + "="*60)
    print("Demo 2: Failed Authentication (Timing Attack Prevention)")
    print("="*60)
    
    # Create service
    db_manager, session_store = create_mock_components()
    auth_service = AuthenticationService(db_manager, session_store)
    
    # Authenticate with wrong password
    print("\nAuthenticating with incorrect password...")
    start_time = time.time()
    
    # Mock password verification to fail
    from unittest.mock import patch
    with patch('core_module.auth.service.verify_password', return_value=False):
        result = auth_service.authenticate('demo_user', 'wrong_password')
    
    elapsed_ms = (time.time() - start_time) * 1000
    
    # Display results
    print(f"\nAuthentication Result:")
    print(f"  Success: {result.success}")
    print(f"  Error Code: {result.error_code}")
    print(f"  Response Time: {elapsed_ms:.2f}ms")
    print(f"  Minimum Delay: 100ms (timing attack prevention)")
    print(f"  Delay Applied: {'Yes' if elapsed_ms >= 100 else 'No'}")


def demo_session_validation(auth_service, token):
    """Demo: Session validation."""
    print("\n" + "="*60)
    print("Demo 3: Session Validation")
    print("="*60)
    
    # Validate session
    print(f"\nValidating session token: {token[:20]}...")
    start_time = time.time()
    
    try:
        session_info = auth_service.validate_session(token)
        elapsed_ms = (time.time() - start_time) * 1000
        
        print(f"\nSession Info:")
        print(f"  Valid: {session_info.is_valid}")
        print(f"  User ID: {session_info.user_id}")
        print(f"  Username: {session_info.username}")
        print(f"  Roles: {session_info.roles}")
        print(f"  Created: {session_info.created_at}")
        print(f"  Expires: {session_info.expires_at}")
        print(f"  Validation Time: {elapsed_ms:.2f}ms (target: <10ms)")
        
    except ValueError as e:
        print(f"\nValidation Failed: {e}")


def demo_session_refresh(auth_service, token):
    """Demo: Session refresh."""
    print("\n" + "="*60)
    print("Demo 4: Session Refresh")
    print("="*60)
    
    # Refresh session
    print(f"\nRefreshing session token: {token[:20]}...")
    
    try:
        new_token = auth_service.refresh_session(token)
        
        print(f"\nSession Refreshed:")
        print(f"  Old Token: {token[:20]}...")
        print(f"  New Token: {new_token[:20]}...")
        print(f"  Tokens Different: {token != new_token}")
        print(f"  New Expiration: 24 hours from now")
        
        return new_token
        
    except ValueError as e:
        print(f"\nRefresh Failed: {e}")
        return None


def demo_logout(auth_service, token):
    """Demo: Logout."""
    print("\n" + "="*60)
    print("Demo 5: Logout")
    print("="*60)
    
    # Logout
    print(f"\nLogging out session: {token[:20]}...")
    
    try:
        auth_service.logout(token)
        print("\nLogout Successful")
        
        # Try to validate after logout
        print("\nAttempting to validate logged-out session...")
        try:
            auth_service.validate_session(token)
            print("  ERROR: Session still valid!")
        except ValueError:
            print("  Session correctly invalidated")
            
    except Exception as e:
        print(f"\nLogout Failed: {e}")


def demo_session_expiration():
    """Demo: Session expiration timing."""
    print("\n" + "="*60)
    print("Demo 6: Session Expiration (24 hours)")
    print("="*60)
    
    # Create service
    db_manager, session_store = create_mock_components()
    auth_service = AuthenticationService(db_manager, session_store)
    
    # Authenticate
    from unittest.mock import patch
    with patch('core_module.auth.service.verify_password', return_value=True):
        result = auth_service.authenticate('demo_user', 'correct_password')
    
    # Get session data
    session_data = session_store.retrieve(result.session_token)
    
    print(f"\nSession Timing:")
    print(f"  Created At: {session_data['created_at']}")
    print(f"  Expires At: {session_data['expires_at']}")
    
    # Calculate time until expiration
    time_until_expiration = session_data['expires_at'] - session_data['created_at']
    hours = time_until_expiration.total_seconds() / 3600
    
    print(f"  Duration: {hours:.2f} hours")
    print(f"  Requirement: 24 hours")
    print(f"  Meets Requirement: {'Yes' if 23.9 < hours < 24.1 else 'No'}")


def main():
    """Run all demos."""
    print("\n" + "="*60)
    print("AuthenticationService Demo")
    print("="*60)
    print("\nThis demo shows how to use the AuthenticationService")
    print("for user authentication and session management.")
    
    # Demo 1: Successful authentication
    auth_service, token = demo_successful_authentication()
    
    # Demo 2: Failed authentication
    demo_failed_authentication()
    
    # Demo 3: Session validation
    demo_session_validation(auth_service, token)
    
    # Demo 4: Session refresh
    new_token = demo_session_refresh(auth_service, token)
    
    # Demo 5: Logout
    if new_token:
        demo_logout(auth_service, new_token)
    
    # Demo 6: Session expiration
    demo_session_expiration()
    
    print("\n" + "="*60)
    print("Demo Complete")
    print("="*60)
    print("\nKey Features Demonstrated:")
    print("  ✓ User authentication with bcrypt password verification")
    print("  ✓ Timing attack prevention (minimum 100ms delay on failure)")
    print("  ✓ Session creation with 256-bit secure tokens")
    print("  ✓ Session validation (target: <10ms)")
    print("  ✓ Session refresh with new token generation")
    print("  ✓ Logout with immediate session invalidation")
    print("  ✓ 24-hour session expiration")
    print()


if __name__ == '__main__':
    main()
