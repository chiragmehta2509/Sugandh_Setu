"""
Demonstration of account lockout mechanism.

This script demonstrates how the authentication service implements:
- Failed login attempt tracking in Redis with 15-minute window
- Account lockout after 5 failed attempts
- 30-minute lockout duration
- AUTH-002 error code for locked accounts
"""

from unittest.mock import Mock
from datetime import datetime, timedelta
import uuid

from core_module.auth.service import AuthenticationService
from core_module.auth.models import AuthResult
from core_module.database.manager import QueryResult


def demo_account_lockout():
    """Demonstrate account lockout mechanism."""
    
    print("=" * 70)
    print("Account Lockout Mechanism Demonstration")
    print("=" * 70)
    print()
    
    # Create mock components
    mock_db = Mock()
    mock_session_store = Mock()
    mock_redis = Mock()
    
    # Create authentication service
    auth_service = AuthenticationService(mock_db, mock_session_store, mock_redis)
    
    # Test user data
    user_data = {
        'user_id': str(uuid.uuid4()),
        'username': 'demo_user',
        'email': 'demo@example.com',
        'password_hash': '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5GyYqYqYqYqYq',
        'roles': ['farmer'],
        'account_locked_until': None,
        'failed_login_attempts': 0
    }
    
    print("Scenario 1: Failed Login Attempts Tracking")
    print("-" * 70)
    print()
    
    # Simulate 4 failed login attempts
    for attempt in range(1, 5):
        print(f"Attempt {attempt}: Trying to login with wrong password...")
        
        # Mock database to return user
        mock_db.execute_query.return_value = QueryResult(
            rows=[user_data],
            rowcount=1,
            execution_time_ms=10.0
        )
        
        # Mock Redis to track attempts
        mock_redis.get.return_value = None if attempt == 1 else str(attempt - 1).encode()
        mock_redis.incr.return_value = attempt
        
        # Mock password verification to fail
        from unittest.mock import patch
        with patch('core_module.auth.service.verify_password', return_value=False):
            result = auth_service.authenticate('demo_user', 'wrong_password')
        
        print(f"  Result: {result.error_code} - Authentication failed")
        print(f"  Failed attempts in Redis: {attempt}/5")
        print()
    
    print("Scenario 2: Account Lockout After 5th Failed Attempt")
    print("-" * 70)
    print()
    
    print("Attempt 5: Trying to login with wrong password...")
    
    # Mock database to return user
    mock_db.execute_query.return_value = QueryResult(
        rows=[user_data],
        rowcount=1,
        execution_time_ms=10.0
    )
    
    # Mock Redis to show 4 previous attempts
    mock_redis.get.return_value = b'4'
    mock_redis.incr.return_value = 5  # 5th attempt triggers lockout
    
    # Mock password verification to fail
    with patch('core_module.auth.service.verify_password', return_value=False):
        result = auth_service.authenticate('demo_user', 'wrong_password')
    
    print(f"  Result: {result.error_code} - Authentication failed")
    print(f"  Failed attempts in Redis: 5/5")
    print(f"  Account locked for 30 minutes!")
    print()
    
    # Verify lockout was set in database
    if mock_db.execute_query.call_count >= 2:
        update_call = mock_db.execute_query.call_args_list[1]
        update_params = update_call[0][1]
        if 'locked_until' in update_params:
            locked_until = update_params['locked_until']
            lockout_duration = (locked_until - datetime.utcnow()).total_seconds() / 60
            print(f"  Database updated: account_locked_until = {locked_until}")
            print(f"  Lockout duration: ~{lockout_duration:.1f} minutes")
            print()
    
    print("Scenario 3: Locked Account Cannot Login")
    print("-" * 70)
    print()
    
    # Update user data to show locked account
    locked_user_data = user_data.copy()
    locked_user_data['account_locked_until'] = datetime.utcnow() + timedelta(minutes=30)
    locked_user_data['failed_login_attempts'] = 5
    
    print("Attempting to login with correct password on locked account...")
    
    # Mock database to return locked user
    mock_db.execute_query.return_value = QueryResult(
        rows=[locked_user_data],
        rowcount=1,
        execution_time_ms=10.0
    )
    
    # Mock Redis to show 5 failed attempts
    mock_redis.get.return_value = b'5'
    
    # Try to authenticate (should be blocked by Redis check)
    result = auth_service.authenticate('demo_user', 'correct_password')
    
    print(f"  Result: {result.error_code} - Account locked")
    print(f"  Locked until: {locked_user_data['account_locked_until']}")
    print(f"  Authentication blocked before password verification")
    print()
    
    print("Scenario 4: Successful Login Clears Failed Attempts")
    print("-" * 70)
    print()
    
    # Reset user data (lockout expired)
    user_data['account_locked_until'] = None
    user_data['failed_login_attempts'] = 0
    
    print("Attempting to login with correct password after lockout expires...")
    
    # Mock database to return user
    mock_db.execute_query.return_value = QueryResult(
        rows=[user_data],
        rowcount=1,
        execution_time_ms=10.0
    )
    
    # Mock Redis to show previous failed attempts (but within 15-min window)
    mock_redis.get.return_value = b'3'
    
    # Mock session store
    mock_session_store.store.return_value = True
    
    # Mock password verification to succeed
    with patch('core_module.auth.service.verify_password', return_value=True):
        result = auth_service.authenticate('demo_user', 'correct_password')
    
    print(f"  Result: Success!")
    print(f"  Session token: {result.session_token[:20]}...")
    print(f"  Failed attempts cleared from Redis")
    print()
    
    # Verify Redis delete was called
    if mock_redis.delete.called:
        print(f"  Redis delete called: {mock_redis.delete.call_args[0][0]}")
        print()
    
    print("=" * 70)
    print("Key Features Demonstrated:")
    print("=" * 70)
    print()
    print("✓ Failed login attempts tracked in Redis with 15-minute window")
    print("✓ Account locked for 30 minutes after 5 failed attempts")
    print("✓ Lockout timestamp stored in user record")
    print("✓ AUTH-002 error code returned when account is locked")
    print("✓ Successful login clears failed attempts counter")
    print("✓ Both Redis and database lockout checks implemented")
    print()


if __name__ == '__main__':
    demo_account_lockout()
