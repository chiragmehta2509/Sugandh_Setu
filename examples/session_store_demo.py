"""
Demonstration of Redis session store with encryption.

This example shows how to use the SessionStore class to:
1. Store encrypted session data in Redis
2. Retrieve and decrypt session data
3. Refresh session TTL
4. Delete sessions

Requirements:
- Redis server running on localhost:6379
- Run: redis-server (or use Docker: docker run -d -p 6379:6379 redis)
"""

import redis
from datetime import datetime, timedelta

from core_module.auth.session_store import SessionStore
from core_module.database.encryption import EncryptionService


def main():
    """Demonstrate session store functionality."""
    
    print("=" * 60)
    print("Redis Session Store Demo")
    print("=" * 60)
    
    # 1. Initialize components
    print("\n1. Initializing components...")
    
    # Create Redis client
    redis_client = redis.Redis(
        host='localhost',
        port=6379,
        db=0,
        decode_responses=False  # We need bytes for encryption
    )
    
    # Test Redis connection
    try:
        redis_client.ping()
        print("   ✓ Connected to Redis")
    except redis.ConnectionError:
        print("   ✗ Failed to connect to Redis")
        print("   Please start Redis server: redis-server")
        return
    
    # Create encryption service
    encryption_key = EncryptionService.generate_key()
    encryption_service = EncryptionService(encryption_key)
    print("   ✓ Encryption service initialized")
    
    # Create session store with 24-hour TTL
    session_store = SessionStore(
        redis_client=redis_client,
        encryption_service=encryption_service,
        ttl_hours=24
    )
    print("   ✓ Session store initialized (24h TTL)")
    
    # 2. Create and store a session
    print("\n2. Creating and storing session...")
    
    session_token = "demo-token-abc123xyz789"
    now = datetime.utcnow()
    
    session_data = {
        "session_id": "session-12345",
        "user_id": "user-67890",
        "username": "demo_user",
        "email": "demo@example.com",
        "roles": ["farmer", "cooperative_admin"],
        "created_at": now,
        "expires_at": now + timedelta(hours=24),
        "last_accessed": now,
        "ip_address": "192.168.1.100",
        "user_agent": "Mozilla/5.0 (Demo Browser)"
    }
    
    success = session_store.store(session_token, session_data)
    if success:
        print(f"   ✓ Session stored with token: {session_token[:20]}...")
        print(f"   ✓ User: {session_data['username']}")
        print(f"   ✓ Roles: {', '.join(session_data['roles'])}")
    else:
        print("   ✗ Failed to store session")
        return
    
    # 3. Check if session exists
    print("\n3. Checking session existence...")
    
    exists = session_store.exists(session_token)
    print(f"   ✓ Session exists: {exists}")
    
    # 4. Retrieve and decrypt session
    print("\n4. Retrieving session...")
    
    retrieved_data = session_store.retrieve(session_token)
    if retrieved_data:
        print("   ✓ Session retrieved and decrypted successfully")
        print(f"   ✓ User ID: {retrieved_data['user_id']}")
        print(f"   ✓ Username: {retrieved_data['username']}")
        print(f"   ✓ Email: {retrieved_data['email']}")
        print(f"   ✓ Roles: {', '.join(retrieved_data['roles'])}")
        print(f"   ✓ Created: {retrieved_data['created_at']}")
        print(f"   ✓ Expires: {retrieved_data['expires_at']}")
    else:
        print("   ✗ Failed to retrieve session")
        return
    
    # 5. Verify encryption
    print("\n5. Verifying encryption...")
    
    # Get raw encrypted data from Redis
    raw_data = redis_client.get(f"session:{session_token}")
    if raw_data:
        print(f"   ✓ Raw encrypted data size: {len(raw_data)} bytes")
        
        # Verify sensitive data is not in plaintext
        plaintext_checks = [
            (b"demo_user", "username"),
            (b"demo@example.com", "email"),
            (b"user-67890", "user_id"),
            (b"192.168.1.100", "ip_address")
        ]
        
        all_encrypted = True
        for plaintext, field_name in plaintext_checks:
            if plaintext in raw_data:
                print(f"   ✗ WARNING: {field_name} found in plaintext!")
                all_encrypted = False
        
        if all_encrypted:
            print("   ✓ All sensitive data is encrypted")
    
    # 6. Refresh session TTL
    print("\n6. Refreshing session TTL...")
    
    refreshed = session_store.refresh(session_token)
    if refreshed:
        print("   ✓ Session TTL refreshed to 24 hours")
    else:
        print("   ✗ Failed to refresh session")
    
    # 7. Store multiple sessions
    print("\n7. Storing multiple sessions...")
    
    for i in range(3):
        token = f"demo-token-{i}"
        data = session_data.copy()
        data["session_id"] = f"session-{i}"
        data["user_id"] = f"user-{i}"
        data["username"] = f"user_{i}"
        
        session_store.store(token, data)
        print(f"   ✓ Stored session {i+1}/3")
    
    # 8. Delete a session
    print("\n8. Deleting session...")
    
    deleted = session_store.delete(session_token)
    if deleted:
        print(f"   ✓ Session deleted: {session_token[:20]}...")
    else:
        print("   ✗ Failed to delete session")
    
    # Verify deletion
    exists_after_delete = session_store.exists(session_token)
    print(f"   ✓ Session exists after deletion: {exists_after_delete}")
    
    # 9. Cleanup - delete demo sessions
    print("\n9. Cleaning up demo sessions...")
    
    for i in range(3):
        token = f"demo-token-{i}"
        session_store.delete(token)
    
    print("   ✓ All demo sessions cleaned up")
    
    print("\n" + "=" * 60)
    print("Demo completed successfully!")
    print("=" * 60)


if __name__ == "__main__":
    main()
