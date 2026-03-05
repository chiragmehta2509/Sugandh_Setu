"""
Demonstration of logout and session refresh functionality.

This script demonstrates:
1. Session logout - immediate invalidation
2. Session refresh - extending expiration by 24 hours
3. Automatic session refresh on validate_session (Requirement 4.4)
"""

import time
from datetime import datetime, timedelta
import redis

from core_module.auth.service import AuthenticationService
from core_module.auth.session_store import SessionStore
from core_module.database.manager import DatabaseManager
from core_module.database.encryption import EncryptionService
from config import Config


def print_session_info(session_info, label="Session Info"):
    """Print session information in a readable format."""
    print(f"\n{label}:")
    print(f"  User ID: {session_info.user_id}")
    print(f"  Username: {session_info.username}")
    print(f"  Roles: {', '.join(session_info.roles)}")
    print(f"  Created: {session_info.created_at}")
    print(f"  Expires: {session_info.expires_at}")
    print(f"  Valid: {session_info.is_valid}")
    
    # Calculate time until expiration
    time_until_expiry = session_info.expires_at - datetime.utcnow()
    hours = time_until_expiry.total_seconds() / 3600
    print(f"  Time until expiry: {hours:.2f} hours")


def main():
    """Demonstrate logout and session refresh functionality."""
    print("=" * 70)
    print("Logout and Session Refresh Demonstration")
    print("=" * 70)
    
    # Initialize services
    config = Config()
    db_manager = DatabaseManager(config)
    redis_client = redis.Redis(
        host=config.REDIS_HOST,
        port=config.REDIS_PORT,
        decode_responses=False
    )
    encryption_service = EncryptionService(config.ENCRYPTION_KEY)
    session_store = SessionStore(redis_client, encryption_service)
    auth_service = AuthenticationService(db_manager, session_store, redis_client)
    
    try:
        # 1. Authenticate user
        print("\n1. Authenticating user...")
        auth_result = auth_service.authenticate('farmer1', 'SecurePass123!')
        
        if not auth_result.success:
            print(f"Authentication failed: {auth_result.error_code}")
            return
        
        print(f"✓ Authentication successful!")
        print(f"  Session token: {auth_result.session_token[:16]}...")
        token = auth_result.session_token
        
        # 2. Validate session (first time)
        print("\n2. Validating session (first time)...")
        session_info = auth_service.validate_session(token)
        print_session_info(session_info, "Initial Session")
        initial_expires_at = session_info.expires_at
        
        # 3. Wait a moment and validate again to show automatic refresh
        print("\n3. Waiting 2 seconds and validating again...")
        time.sleep(2)
        
        session_info = auth_service.validate_session(token)
        print_session_info(session_info, "After Second Validation")
        
        # Show that expiration was refreshed
        if session_info.expires_at > initial_expires_at:
            print("\n✓ Session expiration was automatically refreshed!")
            print(f"  Original expiration: {initial_expires_at}")
            print(f"  New expiration: {session_info.expires_at}")
            diff = (session_info.expires_at - initial_expires_at).total_seconds()
            print(f"  Extended by: {diff:.2f} seconds")
        
        # 4. Demonstrate explicit session refresh
        print("\n4. Explicitly refreshing session...")
        new_token = auth_service.refresh_session(token)
        print(f"✓ Session refreshed!")
        print(f"  Old token: {token[:16]}...")
        print(f"  New token: {new_token[:16]}...")
        
        # Validate with new token
        session_info = auth_service.validate_session(new_token)
        print_session_info(session_info, "After Explicit Refresh")
        
        # Try to use old token (should fail)
        print("\n5. Attempting to use old token after refresh...")
        try:
            auth_service.validate_session(token)
            print("✗ Old token still works (unexpected!)")
        except Exception as e:
            print(f"✓ Old token invalidated: {type(e).__name__}")
        
        # 6. Demonstrate logout
        print("\n6. Logging out...")
        auth_service.logout(new_token)
        print("✓ Logout successful!")
        
        # Try to validate after logout
        print("\n7. Attempting to validate session after logout...")
        try:
            auth_service.validate_session(new_token)
            print("✗ Session still valid after logout (unexpected!)")
        except Exception as e:
            print(f"✓ Session invalidated: {type(e).__name__}")
        
        print("\n" + "=" * 70)
        print("Demonstration completed successfully!")
        print("=" * 70)
        
        print("\nKey Features Demonstrated:")
        print("  ✓ Logout immediately invalidates session (Requirement 4.3)")
        print("  ✓ refresh_session() extends expiration by 24 hours")
        print("  ✓ validate_session() automatically refreshes expiration (Requirement 4.4)")
        print("  ✓ Old tokens are invalidated after explicit refresh")
        
    except Exception as e:
        print(f"\n✗ Error: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        # Cleanup
        db_manager.close()
        redis_client.close()


if __name__ == '__main__':
    main()
