"""
Tests for authentication API endpoints.

Tests the authentication endpoints including login, logout, and validate
with integration to AuthenticationService.
"""

import pytest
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


@pytest.fixture
def db_manager():
    """Create database manager for testing."""
    config = TestingConfig()
    manager = DatabaseManager(config)
    
    # Initialize auth schema
    with open('core_module/auth/schema.sql', 'r') as f:
        schema = f.read()
    
    # Execute schema
    for statement in schema.split(';'):
        if statement.strip():
            manager.execute_query(statement)
    
    yield manager
    
    # Cleanup
    manager.close()


@pytest.fixture
def redis_client():
    """Create Redis client for testing."""
    client = redis.Redis(host='localhost', port=6379, db=1, decode_responses=True)
    
    # Clear test database
    client.flushdb()
    
    yield client
    
    # Cleanup
    client.flushdb()
    client.close()


@pytest.fixture
def session_store(redis_client):
    """Create session store for testing."""
    return SessionStore(redis_client)


@pytest.fixture
def auth_service(db_manager, session_store, redis_client):
    """Create authentication service for testing."""
    return AuthenticationService(db_manager, session_store, redis_client)


@pytest.fixture
def app(auth_service):
    """Create Flask application with auth service."""
    config = TestingConfig()
    app = create_app(config)
    
    # Initialize auth service in blueprint and middleware
    init_blueprint_auth_service(auth_service)
    init_middleware_auth_service(auth_service)
    
    return app


@pytest.fixture
def client(app):
    """Create test client."""
    return app.test_client()


@pytest.fixture
def test_user(db_manager):
    """Create a test user in the database."""
    user_id = 'test-user-123'
    username = 'testuser'
    password = 'TestPassword123!'
    password_hash = hash_password(password)
    
    query = """
        INSERT INTO users (user_id, username, email, password_hash, roles, created_at)
        VALUES (%(user_id)s, %(username)s, %(email)s, %(password_hash)s, %(roles)s, %(created_at)s)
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


class TestLoginEndpoint:
    """Test POST /api/v1/auth/login endpoint."""
    
    def test_successful_login(self, client, test_user):
        """Test successful login with valid credentials."""
        response = client.post('/api/v1/auth/login',
                              json={
                                  'username': test_user['username'],
                                  'password': test_user['password']
                              })
        
        assert response.status_code == 200
        
        data = json.loads(response.data)
        assert data['success'] is True
        assert 'session_token' in data
        assert data['user_id'] == test_user['user_id']
        assert data['roles'] == test_user['roles']
        assert 'expires_at' in data
        
        # Verify token is valid format (should be long hex string)
        assert len(data['session_token']) > 32
    
    def test_login_invalid_credentials(self, client, test_user):
        """Test login with invalid password."""
        response = client.post('/api/v1/auth/login',
                              json={
                                  'username': test_user['username'],
                                  'password': 'WrongPassword123!'
                              })
        
        assert response.status_code == 401
        
        data = json.loads(response.data)
        assert data['success'] is False
        assert data['error_code'] == 'INVALID_CREDENTIALS'
    
    def test_login_nonexistent_user(self, client):
        """Test login with non-existent username."""
        response = client.post('/api/v1/auth/login',
                              json={
                                  'username': 'nonexistent',
                                  'password': 'SomePassword123!'
                              })
        
        assert response.status_code == 401
        
        data = json.loads(response.data)
        assert data['success'] is False
        assert data['error_code'] == 'INVALID_CREDENTIALS'
    
    def test_login_missing_username(self, client):
        """Test login without username."""
        response = client.post('/api/v1/auth/login',
                              json={'password': 'TestPassword123!'})
        
        assert response.status_code == 400
        
        data = json.loads(response.data)
        assert data['error_code'] == 'MISSING_CREDENTIALS'
    
    def test_login_missing_password(self, client):
        """Test login without password."""
        response = client.post('/api/v1/auth/login',
                              json={'username': 'testuser'})
        
        assert response.status_code == 400
        
        data = json.loads(response.data)
        assert data['error_code'] == 'MISSING_CREDENTIALS'
    
    def test_login_no_json_body(self, client):
        """Test login without JSON body."""
        response = client.post('/api/v1/auth/login')
        
        assert response.status_code == 400
        
        data = json.loads(response.data)
        assert data['error_code'] == 'INVALID_REQUEST'
    
    def test_login_account_lockout(self, client, test_user):
        """Test account lockout after 5 failed attempts."""
        # Make 5 failed login attempts
        for i in range(5):
            response = client.post('/api/v1/auth/login',
                                  json={
                                      'username': test_user['username'],
                                      'password': 'WrongPassword123!'
                                  })
            assert response.status_code == 401
        
        # 6th attempt should return 423 (locked)
        response = client.post('/api/v1/auth/login',
                              json={
                                  'username': test_user['username'],
                                  'password': 'WrongPassword123!'
                              })
        
        assert response.status_code == 423
        
        data = json.loads(response.data)
        assert data['success'] is False
        assert data['error_code'] == 'ACCOUNT_LOCKED'
        
        # Even correct password should be locked
        response = client.post('/api/v1/auth/login',
                              json={
                                  'username': test_user['username'],
                                  'password': test_user['password']
                              })
        
        assert response.status_code == 423


class TestLogoutEndpoint:
    """Test POST /api/v1/auth/logout endpoint."""
    
    def test_successful_logout(self, client, test_user):
        """Test successful logout with valid session."""
        # First login to get a session token
        login_response = client.post('/api/v1/auth/login',
                                    json={
                                        'username': test_user['username'],
                                        'password': test_user['password']
                                    })
        
        assert login_response.status_code == 200
        login_data = json.loads(login_response.data)
        token = login_data['session_token']
        
        # Now logout
        response = client.post('/api/v1/auth/logout',
                              headers={'Authorization': f'Bearer {token}'})
        
        assert response.status_code == 200
        
        data = json.loads(response.data)
        assert data['success'] is True
        assert 'message' in data
    
    def test_logout_invalidates_session(self, client, test_user):
        """Test that logout invalidates the session token."""
        # Login
        login_response = client.post('/api/v1/auth/login',
                                    json={
                                        'username': test_user['username'],
                                        'password': test_user['password']
                                    })
        
        token = json.loads(login_response.data)['session_token']
        
        # Logout
        client.post('/api/v1/auth/logout',
                   headers={'Authorization': f'Bearer {token}'})
        
        # Try to validate the logged-out session
        validate_response = client.get('/api/v1/auth/validate',
                                      headers={'Authorization': f'Bearer {token}'})
        
        assert validate_response.status_code == 401
        
        data = json.loads(validate_response.data)
        assert data['valid'] is False
    
    def test_logout_missing_auth_header(self, client):
        """Test logout without Authorization header."""
        response = client.post('/api/v1/auth/logout')
        
        assert response.status_code == 401
        
        data = json.loads(response.data)
        assert data['error_code'] == 'AUTH-004'
    
    def test_logout_invalid_token(self, client):
        """Test logout with invalid session token."""
        response = client.post('/api/v1/auth/logout',
                              headers={'Authorization': 'Bearer invalid-token-123'})
        
        assert response.status_code == 401


class TestValidateEndpoint:
    """Test GET /api/v1/auth/validate endpoint."""
    
    def test_validate_valid_session(self, client, test_user):
        """Test validation of valid session."""
        # Login to get a session token
        login_response = client.post('/api/v1/auth/login',
                                    json={
                                        'username': test_user['username'],
                                        'password': test_user['password']
                                    })
        
        token = json.loads(login_response.data)['session_token']
        
        # Validate the session
        response = client.get('/api/v1/auth/validate',
                             headers={'Authorization': f'Bearer {token}'})
        
        assert response.status_code == 200
        
        data = json.loads(response.data)
        assert data['valid'] is True
        assert data['user_id'] == test_user['user_id']
        assert data['username'] == test_user['username']
        assert data['roles'] == test_user['roles']
        assert 'expires_at' in data
    
    def test_validate_invalid_token(self, client):
        """Test validation with invalid token."""
        response = client.get('/api/v1/auth/validate',
                             headers={'Authorization': 'Bearer invalid-token-123'})
        
        assert response.status_code == 401
        
        data = json.loads(response.data)
        assert data['valid'] is False
        assert data['error_code'] == 'SESSION_INVALID'
    
    def test_validate_missing_auth_header(self, client):
        """Test validation without Authorization header."""
        response = client.get('/api/v1/auth/validate')
        
        assert response.status_code == 401
        
        data = json.loads(response.data)
        assert data['error_code'] == 'AUTH-004'
    
    def test_validate_expired_session(self, client, test_user, session_store):
        """Test validation of expired session."""
        # Login to get a session token
        login_response = client.post('/api/v1/auth/login',
                                    json={
                                        'username': test_user['username'],
                                        'password': test_user['password']
                                    })
        
        token = json.loads(login_response.data)['session_token']
        
        # Manually expire the session by modifying it in Redis
        session_data = session_store.retrieve(token)
        session_data['expires_at'] = datetime.utcnow() - timedelta(hours=1)
        session_store.store(token, session_data)
        
        # Try to validate the expired session
        response = client.get('/api/v1/auth/validate',
                             headers={'Authorization': f'Bearer {token}'})
        
        assert response.status_code == 401
        
        data = json.loads(response.data)
        assert data['valid'] is False
        assert data['error_code'] == 'SESSION_EXPIRED'


class TestAuthenticationFlow:
    """Test complete authentication flow."""
    
    def test_login_validate_logout_flow(self, client, test_user):
        """Test complete flow: login -> validate -> logout -> validate."""
        # Step 1: Login
        login_response = client.post('/api/v1/auth/login',
                                    json={
                                        'username': test_user['username'],
                                        'password': test_user['password']
                                    })
        
        assert login_response.status_code == 200
        token = json.loads(login_response.data)['session_token']
        
        # Step 2: Validate (should succeed)
        validate_response = client.get('/api/v1/auth/validate',
                                      headers={'Authorization': f'Bearer {token}'})
        
        assert validate_response.status_code == 200
        assert json.loads(validate_response.data)['valid'] is True
        
        # Step 3: Logout
        logout_response = client.post('/api/v1/auth/logout',
                                     headers={'Authorization': f'Bearer {token}'})
        
        assert logout_response.status_code == 200
        
        # Step 4: Validate again (should fail)
        validate_response2 = client.get('/api/v1/auth/validate',
                                       headers={'Authorization': f'Bearer {token}'})
        
        assert validate_response2.status_code == 401
        assert json.loads(validate_response2.data)['valid'] is False
    
    def test_multiple_concurrent_sessions(self, client, test_user):
        """Test that user can have multiple concurrent sessions."""
        # Login twice to create two sessions
        login1 = client.post('/api/v1/auth/login',
                            json={
                                'username': test_user['username'],
                                'password': test_user['password']
                            })
        
        login2 = client.post('/api/v1/auth/login',
                            json={
                                'username': test_user['username'],
                                'password': test_user['password']
                            })
        
        token1 = json.loads(login1.data)['session_token']
        token2 = json.loads(login2.data)['session_token']
        
        # Both tokens should be different
        assert token1 != token2
        
        # Both sessions should be valid
        validate1 = client.get('/api/v1/auth/validate',
                              headers={'Authorization': f'Bearer {token1}'})
        validate2 = client.get('/api/v1/auth/validate',
                              headers={'Authorization': f'Bearer {token2}'})
        
        assert validate1.status_code == 200
        assert validate2.status_code == 200
        
        # Logout one session
        client.post('/api/v1/auth/logout',
                   headers={'Authorization': f'Bearer {token1}'})
        
        # First session should be invalid
        validate1_after = client.get('/api/v1/auth/validate',
                                    headers={'Authorization': f'Bearer {token1}'})
        assert validate1_after.status_code == 401
        
        # Second session should still be valid
        validate2_after = client.get('/api/v1/auth/validate',
                                    headers={'Authorization': f'Bearer {token2}'})
        assert validate2_after.status_code == 200
