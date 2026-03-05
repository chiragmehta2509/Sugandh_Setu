"""
Authentication API endpoints.

Provides endpoints for user authentication, session management,
and authorization.
"""

from flask import Blueprint, request, jsonify, make_response, g
from datetime import datetime
import logging

from core_module.api.middleware import require_auth
from core_module.auth.models import SessionInvalidError, SessionExpiredError


logger = logging.getLogger(__name__)
auth_bp = Blueprint('auth', __name__)

# Global auth service instance (will be set by init_auth_service)
_auth_service = None


def init_auth_service(auth_service):
    """
    Initialize the authentication service for this blueprint.
    
    Args:
        auth_service: AuthenticationService instance
    """
    global _auth_service
    _auth_service = auth_service
    logger.info("Authentication service initialized for auth blueprint")


def get_auth_service():
    """
    Get the authentication service instance.
    
    Returns:
        AuthenticationService instance
        
    Raises:
        RuntimeError: If auth service not initialized
    """
    if _auth_service is None:
        raise RuntimeError("Authentication service not initialized")
    return _auth_service


@auth_bp.route('/login', methods=['POST'])
def login():
    """
    Authenticate user and create session.
    
    Request:
        {
            "username": "string (max 100 chars)",
            "password": "string"
        }
    
    Response (200 OK):
        {
            "success": true,
            "session_token": "string (256-bit token)",
            "user_id": "uuid",
            "roles": ["farmer"],
            "expires_at": "2024-01-16T10:30:00Z"
        }
    
    Response (401 Unauthorized):
        {
            "success": false,
            "error_code": "INVALID_CREDENTIALS",
            "message": "Invalid username or password"
        }
    
    Response (423 Locked):
        {
            "success": false,
            "error_code": "ACCOUNT_LOCKED",
            "message": "Account locked due to too many failed login attempts"
        }
    """
    try:
        data = request.get_json()
        
        if not data:
            return make_response(jsonify({
                'success': False,
                'error_code': 'INVALID_REQUEST',
                'message': 'Request body must be JSON'
            }), 400)
        
        username = data.get('username')
        password = data.get('password')
        
        if not username or not password:
            return make_response(jsonify({
                'success': False,
                'error_code': 'MISSING_CREDENTIALS',
                'message': 'Username and password are required'
            }), 400)
        
        # Authenticate with AuthenticationService
        auth_service = get_auth_service()
        result = auth_service.authenticate(username, password)
        
        if result.success:
            # Calculate expires_at (24 hours from now)
            from datetime import datetime, timedelta
            expires_at = datetime.utcnow() + timedelta(hours=24)
            
            logger.info(f"Login successful for user: {username}")
            return make_response(jsonify({
                'success': True,
                'session_token': result.session_token,
                'user_id': result.user_id,
                'roles': result.roles,
                'expires_at': expires_at.isoformat() + 'Z'
            }), 200)
        else:
            # Handle authentication errors
            if result.error_code == 'AUTH-001':
                # Invalid credentials
                return make_response(jsonify({
                    'success': False,
                    'error_code': 'INVALID_CREDENTIALS',
                    'message': 'Invalid username or password'
                }), 401)
            elif result.error_code == 'AUTH-002':
                # Account locked
                return make_response(jsonify({
                    'success': False,
                    'error_code': 'ACCOUNT_LOCKED',
                    'message': 'Account locked due to too many failed login attempts'
                }), 423)
            else:
                # System error (AUTH-003 or other)
                logger.error(f"Authentication system error for user {username}: {result.error_code}")
                return make_response(jsonify({
                    'success': False,
                    'error_code': 'INTERNAL_ERROR',
                    'message': 'An error occurred during authentication'
                }), 500)
        
    except Exception as e:
        logger.error(f"Login error: {str(e)}", exc_info=True)
        return make_response(jsonify({
            'success': False,
            'error_code': 'INTERNAL_ERROR',
            'message': 'An error occurred during authentication'
        }), 500)


@auth_bp.route('/logout', methods=['POST'])
@require_auth
def logout():
    """
    Invalidate session token.
    
    Request Headers:
        Authorization: Bearer {session_token}
    
    Response (200 OK):
        {
            "success": true,
            "message": "Session invalidated"
        }
    """
    try:
        token = g.get('session_token')
        
        if not token:
            return make_response(jsonify({
                'success': False,
                'error_code': 'MISSING_TOKEN',
                'message': 'Session token not found'
            }), 401)
        
        # Logout with AuthenticationService
        auth_service = get_auth_service()
        auth_service.logout(token)
        
        logger.info(f"Logout successful for token: {token[:10]}...")
        return make_response(jsonify({
            'success': True,
            'message': 'Session invalidated'
        }), 200)
        
    except Exception as e:
        logger.error(f"Logout error: {str(e)}", exc_info=True)
        return make_response(jsonify({
            'success': False,
            'error_code': 'INTERNAL_ERROR',
            'message': 'An error occurred during logout'
        }), 500)


@auth_bp.route('/validate', methods=['GET'])
@require_auth
def validate():
    """
    Validate session token.
    
    Request Headers:
        Authorization: Bearer {session_token}
    
    Response (200 OK):
        {
            "valid": true,
            "user_id": "uuid",
            "username": "string",
            "roles": ["farmer"],
            "expires_at": "2024-01-16T10:30:00Z"
        }
    
    Response (401 Unauthorized):
        {
            "valid": false,
            "error_code": "SESSION_EXPIRED",
            "message": "Session has expired"
        }
    """
    try:
        token = g.get('session_token')
        
        if not token:
            return make_response(jsonify({
                'valid': False,
                'error_code': 'MISSING_TOKEN',
                'message': 'Session token not found'
            }), 401)
        
        # Validate session with AuthenticationService
        auth_service = get_auth_service()
        
        try:
            session_info = auth_service.validate_session(token)
            
            logger.info(f"Session validation successful for user: {session_info.username}")
            return make_response(jsonify({
                'valid': True,
                'user_id': session_info.user_id,
                'username': session_info.username,
                'roles': session_info.roles,
                'expires_at': session_info.expires_at.isoformat() + 'Z'
            }), 200)
            
        except SessionExpiredError:
            return make_response(jsonify({
                'valid': False,
                'error_code': 'SESSION_EXPIRED',
                'message': 'Session has expired'
            }), 401)
        except SessionInvalidError:
            return make_response(jsonify({
                'valid': False,
                'error_code': 'SESSION_INVALID',
                'message': 'Session is invalid'
            }), 401)
        
    except Exception as e:
        logger.error(f"Validation error: {str(e)}", exc_info=True)
        return make_response(jsonify({
            'valid': False,
            'error_code': 'INTERNAL_ERROR',
            'message': 'An error occurred during validation'
        }), 500)


@auth_bp.route('/refresh', methods=['POST'])
@require_auth
def refresh():
    """
    Refresh session token expiration.
    
    Request Headers:
        Authorization: Bearer {session_token}
    
    Response (200 OK):
        {
            "success": true,
            "session_token": "string (new token)",
            "expires_at": "2024-01-16T10:30:00Z"
        }
    """
    try:
        token = g.get('session_token')
        
        # TODO: Integrate with AuthenticationService
        logger.info(f"Refresh request for token: {token[:10]}...")
        
        return make_response(jsonify({
            'success': False,
            'error_code': 'NOT_IMPLEMENTED',
            'message': 'Authentication service not yet integrated'
        }), 501)
        
    except Exception as e:
        logger.error(f"Refresh error: {str(e)}", exc_info=True)
        return make_response(jsonify({
            'success': False,
            'error_code': 'INTERNAL_ERROR',
            'message': 'An error occurred during refresh'
        }), 500)
