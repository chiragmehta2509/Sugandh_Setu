"""
Standalone test script for authentication endpoints.

This script tests the authentication endpoints without pytest dependencies.
"""

import sys
import json
import redis
from datetime import datetime, timedelta

from core_module.api import create_app
from core_module.api.blueprints.auth import init_auth_service as init_blueprint_auth_service
from core_module.api.middleware import init_auth_service as init_middleware_auth_service
from core_module.auth.service import AuthenticationService
from core_module.auth.session_store import SessionStore
from core_module.auth.password import hash_password
from core_module.database.manager import DatabaseManager
from config import TestingConfig


def setup_test_environment():
    """Set up test environment with database and auth service."""
    print("Setting up test environment...")
    
    # Create Flask config
    flask_config = TestingConfig()
    
    # Create database config
    from core_module.database.config import DatabaseConfig
    db_config = DatabaseConfig(
        host=flask_config.DB_HOST,
        port=flask_config.DB_PORT,
        database=flask_config.DB_NAME,
        username=flask_config.DB_USER,
        password=flask_config.DB_PASSWORD,
        min_connections=flask_config.DB_MIN_CONNECTIONS,
        max_connections=flask_config.DB_MAX_CONNECTIONS
    )
    
    # Create database manager
    db_manager = DatabaseManager(db_config)
    
    # Initialize auth schema
    print("Initializing database schema...")
    with open('core_module/auth/schema.sql', 'r') as f:
        schema = f.read()
    
    # Execute schema
    for statement in schema.split(';'):
        if statement.strip():
            try:
                db_manager.execute_query(statement)
            except Exception as e:
                # Ignore errors for already existing tables
                pass
    
    # Create Redis client
    redis_client = redis.Redis(host='localhost', port=6379, db=1, decode_responses=True)
    redis_client.flushdb()
    
    # Create session store
    session_store = SessionStore(redis_client)
    
    # Create auth service
    auth_service = AuthenticationService(db_manager, session_store, redis_client)
    
    # Create Flask app
    app = create_app(flask_config)
    
    # Initialize auth service in blueprint and middleware
    init_blueprint_auth_service(auth_service)
    init_middleware_auth_service(auth_service)
    
    client = app.test_client()
    
    return client, db_manager, redis_client, auth_service


def create_test_user(db_manager):
    """Create a test user in the database."""
    print("Creating test user...")
    
    user_id = 'test-user-123'
    username = 'testuser'
    password = 'TestPassword123!'
    password_hash = hash_password(password)
    
    query = """
        INSERT INTO users (user_id, username, email, password_hash, roles, created_at)
        VALUES (%(user_id)s, %(username)s, %(email)s, %(password_hash)s, %(roles)s, %(created_at)s)
        ON CONFLICT (username) DO NOTHING
    """
    
    db_manager.execute_query(query, {
        'user_id': user_id,
        'username': username,
        'email': 'test@example.com',
        'password_hash': password_hash,
        'roles': ['farmer'],
        'created_at': datetime.utcnow()
    })
    
    return {
        'user_id': user_id,
        'username': username,
        'password': password,
        'roles': ['farmer']
    }


def test_successful_login(client, test_user):
    """Test successful login with valid credentials."""
    print("\n[TEST] Successful login...")
    
    response = client.post('/api/v1/auth/login',
                          json={
                              'username': test_user['username'],
                              'password': test_user['password']
                          })
    
    assert response.status_code == 200, f"Expected 200, got {response.status_code}"
    
    data = json.loads(response.data)
    assert data['success'] is True, "Login should succeed"
    assert 'session_token' in data, "Should return session token"
    assert data['user_id'] == test_user['user_id'], "Should return correct user_id"
    assert data['roles'] == test_user['roles'], "Should return correct roles"
    
    print(f"✓ Login successful, token: {data['session_token'][:20]}...")
    return data['session_token']


def test_invalid_credentials(client, test_user):
    """Test login with invalid password."""
    print("\n[TEST] Invalid credentials...")
    
    response = client.post('/api/v1/auth/login',
                          json={
                              'username': test_user['username'],
                              'password': 'WrongPassword123!'
                          })
    
    assert response.status_code == 401, f"Expected 401, got {response.status_code}"
    
    data = json.loads(response.data)
    assert data['success'] is False, "Login should fail"
    assert data['error_code'] == 'INVALID_CREDENTIALS', "Should return INVALID_CREDENTIALS error"
    
    print("✓ Invalid credentials correctly rejected")


def test_validate_session(client, token, test_user):
    """Test session validation."""
    print("\n[TEST] Validate session...")
    
    response = client.get('/api/v1/auth/validate',
                         headers={'Authorization': f'Bearer {token}'})
    
    assert response.status_code == 200, f"Expected 200, got {response.status_code}"
    
    data = json.loads(response.data)
    assert data['valid'] is True, "Session should be valid"
    assert data['user_id'] == test_user['user_id'], "Should return correct user_id"
    assert data['username'] == test_user['username'], "Should return correct username"
    
    print("✓ Session validation successful")


def test_logout(client, token):
    """Test logout."""
    print("\n[TEST] Logout...")
    
    response = client.post('/api/v1/auth/logout',
                          headers={'Authorization': f'Bearer {token}'})
    
    assert response.status_code == 200, f"Expected 200, got {response.status_code}"
    
    data = json.loads(response.data)
    assert data['success'] is True, "Logout should succeed"
    
    print("✓ Logout successful")


def test_validate_after_logout(client, token):
    """Test that session is invalid after logout."""
    print("\n[TEST] Validate after logout...")
    
    response = client.get('/api/v1/auth/validate',
                         headers={'Authorization': f'Bearer {token}'})
    
    assert response.status_code == 401, f"Expected 401, got {response.status_code}"
    
    data = json.loads(response.data)
    assert data['valid'] is False, "Session should be invalid after logout"
    
    print("✓ Session correctly invalidated after logout")


def test_account_lockout(client, test_user):
    """Test account lockout after 5 failed attempts."""
    print("\n[TEST] Account lockout...")
    
    # Make 5 failed login attempts
    for i in range(5):
        response = client.post('/api/v1/auth/login',
                              json={
                                  'username': test_user['username'],
                                  'password': 'WrongPassword123!'
                              })
        print(f"  Attempt {i+1}/5: {response.status_code}")
        assert response.status_code == 401, f"Expected 401 on attempt {i+1}"
    
    # 6th attempt should return 423 (locked)
    response = client.post('/api/v1/auth/login',
                          json={
                              'username': test_user['username'],
                              'password': 'WrongPassword123!'
                          })
    
    assert response.status_code == 423, f"Expected 423 (locked), got {response.status_code}"
    
    data = json.loads(response.data)
    assert data['error_code'] == 'ACCOUNT_LOCKED', "Should return ACCOUNT_LOCKED error"
    
    print("✓ Account correctly locked after 5 failed attempts")


def cleanup(db_manager, redis_client):
    """Clean up test environment."""
    print("\nCleaning up...")
    try:
        redis_client.flushdb()
        redis_client.close()
        db_manager.close()
        print("✓ Cleanup complete")
    except Exception as e:
        print(f"Warning: Cleanup error: {e}")


def main():
    """Run all tests."""
    print("=" * 60)
    print("Authentication Endpoints Test Suite")
    print("=" * 60)
    
    try:
        # Setup
        client, db_manager, redis_client, auth_service = setup_test_environment()
        test_user = create_test_user(db_manager)
        
        # Run tests
        test_invalid_credentials(client, test_user)
        
        token = test_successful_login(client, test_user)
        test_validate_session(client, token, test_user)
        test_logout(client, token)
        test_validate_after_logout(client, token)
        
        # Test account lockout (creates a new user scenario)
        test_account_lockout(client, test_user)
        
        # Cleanup
        cleanup(db_manager, redis_client)
        
        print("\n" + "=" * 60)
        print("✓ ALL TESTS PASSED")
        print("=" * 60)
        return 0
        
    except AssertionError as e:
        print(f"\n✗ TEST FAILED: {e}")
        return 1
    except Exception as e:
        print(f"\n✗ ERROR: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == '__main__':
    sys.exit(main())
