"""
Authentication service for user authentication and session management.
"""

import time
import logging
import uuid
from datetime import datetime, timedelta
from typing import Optional

from core_module.auth.models import AuthResult, SessionInfo, User, SessionInvalidError, SessionExpiredError
from core_module.auth.password import verify_password
from core_module.auth.token import generate_session_token
from core_module.auth.permissions import has_permission


logger = logging.getLogger(__name__)


class AuthenticationService:
    """
    Handles user authentication, session management, and authorization.
    
    Provides bcrypt password verification, session token generation,
    account lockout, and role-based access control.
    """
    
    def __init__(self, db_manager, session_store, redis_client=None):
        """
        Initialize authentication service.
        
        Args:
            db_manager: DatabaseManager instance
            session_store: SessionStore instance for session storage
            redis_client: Redis client for failed login tracking (optional, uses session_store's redis if not provided)
        """
        self.db_manager = db_manager
        self.session_store = session_store
        # Use provided redis_client or extract from session_store
        self.redis = redis_client if redis_client else getattr(session_store, 'redis', None)
        logger.info("AuthenticationService initialized")
    
    def _get_failed_attempts_key(self, username: str) -> str:
        """
        Generate Redis key for failed login attempts tracking.
        
        Args:
            username: Username to track
            
        Returns:
            Redis key string
        """
        return f"failed_attempts:{username}"
    
    def _get_failed_attempts(self, username: str) -> int:
        """
        Get count of failed login attempts within 15-minute window.
        
        Args:
            username: Username to check
            
        Returns:
            Number of failed attempts in the last 15 minutes
        """
        if not self.redis:
            return 0
        
        try:
            key = self._get_failed_attempts_key(username)
            count = self.redis.get(key)
            return int(count) if count else 0
        except Exception as e:
            logger.error(f"Failed to get failed attempts count: {e}")
            return 0
    
    def _increment_failed_attempts(self, username: str) -> int:
        """
        Increment failed login attempts counter with 15-minute window.
        
        Args:
            username: Username to track
            
        Returns:
            New count of failed attempts
        """
        if not self.redis:
            return 0
        
        try:
            key = self._get_failed_attempts_key(username)
            # Increment counter
            count = self.redis.incr(key)
            
            # Set expiration to 15 minutes if this is the first attempt
            if count == 1:
                self.redis.expire(key, 15 * 60)  # 15 minutes in seconds
            
            return count
        except Exception as e:
            logger.error(f"Failed to increment failed attempts: {e}")
            return 0
    
    def _clear_failed_attempts(self, username: str) -> None:
        """
        Clear failed login attempts counter.
        
        Args:
            username: Username to clear
        """
        if not self.redis:
            return
        
        try:
            key = self._get_failed_attempts_key(username)
            self.redis.delete(key)
        except Exception as e:
            logger.error(f"Failed to clear failed attempts: {e}")
    
    def _lock_account(self, user_id: str, username: str) -> None:
        """
        Lock account for 30 minutes after exceeding failed login attempts.
        
        Args:
            user_id: User ID to lock
            username: Username for logging
        """
        try:
            locked_until = datetime.utcnow() + timedelta(minutes=30)
            
            update_query = """
                UPDATE users
                SET account_locked_until = %(locked_until)s,
                    failed_login_attempts = %(failed_attempts)s
                WHERE user_id = %(user_id)s
            """
            self.db_manager.execute_query(update_query, {
                'locked_until': locked_until,
                'failed_attempts': 5,
                'user_id': user_id
            })
            
            logger.warning(f"Account locked for 30 minutes: {username} (until {locked_until})")
        except Exception as e:
            logger.error(f"Failed to lock account: {e}")
    
    def authenticate(self, username: str, password: str) -> AuthResult:
        """
        Authenticate user and create session.
        
        Implements:
        - Credential verification with bcrypt
        - Account lockout after 5 failed attempts within 15 minutes
        - 30-minute lockout duration
        - Minimum 100ms delay on authentication failure (timing attack prevention)
        - Session creation with 24-hour expiration
        - Target 200ms response time for valid credentials
        
        Args:
            username: User's username
            password: User's password
            
        Returns:
            AuthResult with session token if successful, error code if failed
            - AUTH-001: Invalid credentials
            - AUTH-002: Account locked
            - AUTH-003: System error
        """
        start_time = time.time()
        
        try:
            # Check failed login attempts in Redis (15-minute window)
            failed_attempts = self._get_failed_attempts(username)
            if failed_attempts >= 5:
                logger.warning(f"Authentication blocked: too many failed attempts - {username}")
                return AuthResult(
                    success=False,
                    error_code="AUTH-002"
                )
            
            # Query user from database
            query = """
                SELECT user_id, username, email, password_hash, roles,
                       account_locked_until, failed_login_attempts
                FROM users
                WHERE username = %(username)s
            """
            result = self.db_manager.execute_query(query, {'username': username})
            
            # User not found
            if not result.rows:
                # Increment failed attempts counter
                self._increment_failed_attempts(username)
                
                # Ensure minimum 100ms delay for timing attack prevention
                elapsed_ms = (time.time() - start_time) * 1000
                if elapsed_ms < 100:
                    time.sleep((100 - elapsed_ms) / 1000)
                
                logger.warning(f"Authentication failed: user not found - {username}")
                return AuthResult(
                    success=False,
                    error_code="AUTH-001"
                )
            
            user_data = result.rows[0]
            user_id = user_data['user_id']
            
            # Check if account is locked in database
            if user_data['account_locked_until']:
                locked_until = user_data['account_locked_until']
                if isinstance(locked_until, str):
                    locked_until = datetime.fromisoformat(locked_until)
                
                if locked_until > datetime.utcnow():
                    logger.warning(f"Authentication failed: account locked - {username}")
                    return AuthResult(
                        success=False,
                        error_code="AUTH-002"
                    )
            
            # Verify password
            password_valid = verify_password(password, user_data['password_hash'])
            
            if not password_valid:
                # Increment failed attempts counter
                new_count = self._increment_failed_attempts(username)
                
                # Lock account if reached 5 failed attempts
                if new_count >= 5:
                    self._lock_account(user_id, username)
                
                # Ensure minimum 100ms delay for timing attack prevention
                elapsed_ms = (time.time() - start_time) * 1000
                if elapsed_ms < 100:
                    time.sleep((100 - elapsed_ms) / 1000)
                
                logger.warning(f"Authentication failed: invalid password - {username} (attempt {new_count}/5)")
                return AuthResult(
                    success=False,
                    error_code="AUTH-001"
                )
            
            # Authentication successful - clear failed attempts
            self._clear_failed_attempts(username)
            
            # Create session
            session_token = generate_session_token()
            session_id = str(uuid.uuid4())
            roles = user_data['roles']
            
            # Create session data
            now = datetime.utcnow()
            expires_at = now + timedelta(hours=24)
            
            session_data = {
                'session_id': session_id,
                'user_id': user_id,
                'username': username,
                'roles': roles,
                'created_at': now,
                'expires_at': expires_at,
                'last_accessed': now
            }
            
            # Store session in Redis
            if not self.session_store.store(session_token, session_data):
                logger.error(f"Failed to store session for user {username}")
                return AuthResult(
                    success=False,
                    error_code="AUTH-003"
                )
            
            # Update user's last login timestamp and clear lockout
            update_query = """
                UPDATE users
                SET last_login = %(last_login)s,
                    failed_login_attempts = 0,
                    account_locked_until = NULL
                WHERE user_id = %(user_id)s
            """
            self.db_manager.execute_query(update_query, {
                'last_login': now,
                'user_id': user_id
            })
            
            elapsed_ms = (time.time() - start_time) * 1000
            logger.info(f"Authentication successful for {username} ({elapsed_ms:.2f}ms)")
            
            return AuthResult(
                success=True,
                session_token=session_token,
                user_id=user_id,
                roles=roles
            )
            
        except Exception as e:
            logger.error(f"Authentication error: {e}")
            return AuthResult(
                success=False,
                error_code="AUTH-003"
            )
    
    def validate_session(self, token: str) -> SessionInfo:
        """
        Validate session token.
        
        Target: 10ms response time
        
        Updates last_accessed timestamp and refreshes session expiration
        by 24 hours on each authenticated request (Requirement 4.4).
        
        Args:
            token: Session token to validate
            
        Returns:
            SessionInfo if valid
            
        Raises:
            SessionInvalidError: If session is invalid or not found
            SessionExpiredError: If session has expired
        """
        try:
            # Retrieve session from Redis
            session_data = self.session_store.retrieve(token)
            
            if session_data is None:
                raise SessionInvalidError("Session not found")
            
            # Check expiration
            expires_at = session_data['expires_at']
            if expires_at < datetime.utcnow():
                # Clean up expired session
                self.session_store.delete(token)
                raise SessionExpiredError("Session expired")
            
            # Update last_accessed and refresh expiration (Requirement 4.4)
            now = datetime.utcnow()
            session_data['last_accessed'] = now
            session_data['expires_at'] = now + timedelta(hours=24)
            
            # Store updated session data
            if not self.session_store.store(token, session_data):
                logger.warning(f"Failed to update session timestamps for {token[:8]}...")
            
            return SessionInfo(
                user_id=session_data['user_id'],
                username=session_data['username'],
                roles=session_data['roles'],
                created_at=session_data['created_at'],
                expires_at=session_data['expires_at'],
                is_valid=True
            )
            
        except (SessionInvalidError, SessionExpiredError):
            # Re-raise our custom exceptions
            raise
        except Exception as e:
            logger.debug(f"Session validation failed: {e}")
            raise SessionInvalidError(f"Invalid session: {e}")
    
    def logout(self, token: str) -> None:
        """
        Invalidate session immediately.
        
        Args:
            token: Session token to invalidate
        """
        try:
            self.session_store.delete(token)
            logger.info(f"Session logged out: {token[:8]}...")
        except Exception as e:
            logger.error(f"Logout error: {e}")
            raise
    
    def check_permission(self, token: str, resource: str, action: str) -> bool:
        """
        Verify user has required permission.
        
        Target: 5ms response time
        
        Args:
            token: Session token
            resource: Resource being accessed (deprecated, use permission instead)
            action: Permission to check (e.g., 'upload_image', 'view_activity_reports')
            
        Returns:
            True if user has permission, False otherwise
            
        Requirements:
            - 5.2: Verify user has required permission within 5ms
            - 5.4: Log unauthorized attempts
        """
        import time
        start_time = time.perf_counter()
        
        try:
            # Validate session and get user info
            session_info = self.validate_session(token)
            
            # Check if user has required permission based on roles
            # The 'action' parameter contains the permission name
            has_perm = has_permission(session_info.roles, action)
            
            # Log unauthorized attempts (Requirement 5.4)
            if not has_perm:
                logger.warning(
                    f"Authorization failed: user_id={session_info.user_id} "
                    f"username={session_info.username} roles={session_info.roles} "
                    f"attempted_permission={action} result=denied"
                )
            
            # Log performance metrics for monitoring
            elapsed_ms = (time.perf_counter() - start_time) * 1000
            if elapsed_ms > 5.0:
                logger.warning(
                    f"Permission check exceeded 5ms target: {elapsed_ms:.2f}ms "
                    f"for user {session_info.username}"
                )
            
            return has_perm
            
        except Exception as e:
            elapsed_ms = (time.perf_counter() - start_time) * 1000
            logger.warning(
                f"Permission check failed: {e} (elapsed: {elapsed_ms:.2f}ms)"
            )
            return False
    
    def refresh_session(self, token: str) -> str:
        """
        Refresh session expiration and return new token.
        
        Args:
            token: Current session token
            
        Returns:
            New session token with extended expiration
            
        Raises:
            ValueError: If session is invalid
        """
        try:
            # Retrieve current session
            session_data = self.session_store.retrieve(token)
            
            if session_data is None:
                raise ValueError("Session not found")
            
            # Generate new token
            new_token = generate_session_token()
            
            # Update expiration and last accessed
            now = datetime.utcnow()
            session_data['expires_at'] = now + timedelta(hours=24)
            session_data['last_accessed'] = now
            
            # Store with new token
            if not self.session_store.store(new_token, session_data):
                raise ValueError("Failed to store refreshed session")
            
            # Delete old token
            self.session_store.delete(token)
            
            logger.info(f"Session refreshed: {token[:8]}... -> {new_token[:8]}...")
            return new_token
            
        except Exception as e:
            logger.error(f"Session refresh error: {e}")
            raise ValueError(f"Failed to refresh session: {e}")
