"""
Middleware for Flask application.

Provides request/response middleware for compression, logging,
security headers, and HSTS.
"""

import gzip
import time
import uuid
import logging
from functools import wraps
from flask import request, g, make_response


logger = logging.getLogger(__name__)

# Global auth service instance (will be set by init_auth_service)
_auth_service = None


def init_auth_service(auth_service):
    """
    Initialize the authentication service for middleware.
    
    Args:
        auth_service: AuthenticationService instance
    """
    global _auth_service
    _auth_service = auth_service
    logger.info("Authentication service initialized for middleware")


def get_auth_service():
    """
    Get the authentication service instance.
    
    Returns:
        AuthenticationService instance or None if not initialized
    """
    return _auth_service


def setup_middleware(app):
    """
    Set up all middleware for the Flask application.
    
    Args:
        app: Flask application instance
    """
    
    @app.before_request
    def before_request():
        """Execute before each request."""
        # Generate unique request ID
        g.request_id = str(uuid.uuid4())
        g.start_time = time.time()
        
        # Log incoming request
        logger.info(
            f"Request started: {request.method} {request.path}",
            extra={
                'request_id': g.request_id,
                'method': request.method,
                'path': request.path,
                'remote_addr': request.remote_addr,
                'user_agent': request.headers.get('User-Agent', '')
            }
        )
    
    @app.after_request
    def after_request(response):
        """Execute after each request."""
        # Add security headers
        response.headers['X-Content-Type-Options'] = 'nosniff'
        response.headers['X-Frame-Options'] = 'DENY'
        response.headers['X-XSS-Protection'] = '1; mode=block'
        response.headers['Content-Security-Policy'] = (
            "default-src 'self'; "
            "script-src 'self'; "
            "style-src 'self' 'unsafe-inline'; "
            "img-src 'self' data: https:; "
            "font-src 'self'; "
            "connect-src 'self'; "
            "frame-ancestors 'none'"
        )
        
        # Add HSTS header (HTTP Strict Transport Security)
        # Only add in production with HTTPS
        if not app.debug:
            response.headers['Strict-Transport-Security'] = (
                'max-age=31536000; includeSubDomains'
            )
        
        # Add request ID to response
        response.headers['X-Request-ID'] = g.get('request_id', '')
        
        # Compress response if applicable
        response = compress_response(response)
        
        # Log response
        duration_ms = (time.time() - g.get('start_time', time.time())) * 1000
        logger.info(
            f"Request completed: {request.method} {request.path} - "
            f"Status: {response.status_code} - Duration: {duration_ms:.2f}ms",
            extra={
                'request_id': g.get('request_id', ''),
                'method': request.method,
                'path': request.path,
                'status_code': response.status_code,
                'duration_ms': duration_ms,
                'response_size': len(response.get_data())
            }
        )
        
        return response
    
    @app.errorhandler(Exception)
    def handle_exception(error):
        """Handle uncaught exceptions."""
        logger.error(
            f"Unhandled exception: {str(error)}",
            extra={
                'request_id': g.get('request_id', ''),
                'error_type': type(error).__name__,
                'error_message': str(error)
            },
            exc_info=True
        )
        
        response = {
            'error': 'Internal server error',
            'request_id': g.get('request_id', '')
        }
        
        return make_response(response, 500)


def compress_response(response):
    """
    Compress response using gzip if applicable.
    
    Args:
        response: Flask response object
        
    Returns:
        Compressed response if applicable, otherwise original response
    """
    # Check if client accepts gzip
    accept_encoding = request.headers.get('Accept-Encoding', '')
    if 'gzip' not in accept_encoding.lower():
        return response
    
    # Don't compress small responses (< 1KB)
    if len(response.get_data()) < 1024:
        return response
    
    # Don't compress if already compressed
    if response.headers.get('Content-Encoding'):
        return response
    
    # Compress the response
    try:
        compressed_data = gzip.compress(response.get_data(), compresslevel=6)
        
        # Only use compression if it reduces size by at least 10%
        if len(compressed_data) < len(response.get_data()) * 0.9:
            response.set_data(compressed_data)
            response.headers['Content-Encoding'] = 'gzip'
            response.headers['Content-Length'] = len(compressed_data)
            
            logger.debug(
                f"Response compressed: {len(response.get_data())} -> {len(compressed_data)} bytes",
                extra={'request_id': g.get('request_id', '')}
            )
    except Exception as e:
        logger.warning(
            f"Failed to compress response: {str(e)}",
            extra={'request_id': g.get('request_id', '')}
        )
    
    return response


def require_auth(f):
    """
    Decorator to require authentication for endpoints.
    
    Validates session token and stores session info in g.
    
    Usage:
        @require_auth
        def protected_endpoint():
            # Access session info via g.session_info
            # Access user_id via g.user_id
            # Access session_token via g.session_token
            pass
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        # Get token from Authorization header
        auth_header = request.headers.get('Authorization', '')
        
        if not auth_header.startswith('Bearer '):
            return make_response({
                'error': 'Missing or invalid authorization header',
                'error_code': 'AUTH-004'
            }, 401)
        
        token = auth_header[7:]  # Remove 'Bearer ' prefix
        g.session_token = token
        
        # Validate session if auth service is available
        auth_service = get_auth_service()
        if auth_service:
            try:
                from core_module.auth.models import SessionInvalidError, SessionExpiredError
                
                session_info = auth_service.validate_session(token)
                g.session_info = session_info
                g.user_id = session_info.user_id
                g.username = session_info.username
                g.roles = session_info.roles
                
            except SessionExpiredError:
                return make_response({
                    'error': 'Session has expired',
                    'error_code': 'SESSION_EXPIRED'
                }, 401)
            except SessionInvalidError:
                return make_response({
                    'error': 'Invalid session token',
                    'error_code': 'SESSION_INVALID'
                }, 401)
            except Exception as e:
                logger.error(f"Session validation error: {e}")
                return make_response({
                    'error': 'Authentication failed',
                    'error_code': 'AUTH-003'
                }, 401)
        
        return f(*args, **kwargs)
    
    return decorated_function


def require_admin(f):
    """
    Decorator to require admin role for endpoints.
    
    Must be used after @require_auth decorator.
    Enforces 30-minute session timeout and logs all admin actions.
    
    Usage:
        @require_auth
        @require_admin
        def admin_endpoint():
            # Access user_id via g.user_id
            # Access roles via g.roles
            pass
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        roles = g.get('roles', [])
        user_id = g.get('user_id')
        
        if 'admin' not in roles:
            logger.warning(
                f"User {user_id} attempted to access admin endpoint without admin role",
                extra={
                    'user_id': user_id,
                    'endpoint': request.endpoint,
                    'method': request.method,
                    'ip_address': request.remote_addr
                }
            )
            return make_response({
                'error': 'Admin access required',
                'error_code': 'ADMIN-001'
            }, 403)
        
        # Check session timeout (30 minutes for admin operations)
        session_info = g.get('session_info')
        if session_info:
            from datetime import datetime, timedelta
            
            # Get session creation time
            auth_service = get_auth_service()
            if auth_service:
                try:
                    session_data = auth_service.session_store.get_session(g.session_token)
                    if session_data:
                        created_at = session_data.get('created_at')
                        if created_at:
                            # Check if session is older than 30 minutes
                            session_age = datetime.utcnow() - created_at
                            if session_age > timedelta(minutes=30):
                                logger.warning(
                                    f"Admin session timeout for user {user_id}",
                                    extra={
                                        'user_id': user_id,
                                        'session_age_minutes': session_age.total_seconds() / 60
                                    }
                                )
                                return make_response({
                                    'error': 'Admin session has expired. Please re-authenticate.',
                                    'error_code': 'ADMIN_SESSION_TIMEOUT'
                                }, 401)
                except Exception as e:
                    logger.error(f"Session timeout check error: {e}")
        
        # Log admin action for audit trail
        logger.info(
            f"Admin action: {request.method} {request.path}",
            extra={
                'user_id': user_id,
                'endpoint': request.endpoint,
                'method': request.method,
                'ip_address': request.remote_addr,
                'user_agent': request.headers.get('User-Agent', '')
            }
        )
        
        return f(*args, **kwargs)
    
    return decorated_function
