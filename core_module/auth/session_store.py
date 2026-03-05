"""
Redis-based session storage with AES-256 encryption.
"""

import json
import logging
from typing import Optional, Dict, Any
from datetime import datetime, timedelta

import redis

from core_module.database.encryption import EncryptionService


logger = logging.getLogger(__name__)


class SessionStore:
    """
    Redis-based session storage with encrypted session data.
    
    Stores session data in Redis with:
    - AES-256-GCM encryption for session data
    - 24-hour TTL (configurable)
    - Key format: session:{token}
    """
    
    def __init__(
        self,
        redis_client: redis.Redis,
        encryption_service: EncryptionService,
        ttl_hours: int = 24
    ):
        """
        Initialize session store.
        
        Args:
            redis_client: Redis client instance
            encryption_service: Encryption service for session data
            ttl_hours: Session time-to-live in hours (default: 24)
        """
        self.redis = redis_client
        self.encryption = encryption_service
        self.ttl_seconds = ttl_hours * 3600
        logger.info(f"SessionStore initialized with {ttl_hours}h TTL")
    
    def _make_key(self, token: str) -> str:
        """
        Generate Redis key for session token.
        
        Args:
            token: Session token
            
        Returns:
            Redis key string
        """
        return f"session:{token}"
    
    def _serialize_session(self, session_data: Dict[str, Any]) -> bytes:
        """
        Serialize and encrypt session data.
        
        Args:
            session_data: Session data dictionary
            
        Returns:
            Encrypted session data
        """
        # Convert datetime objects to ISO format strings
        serializable_data = {}
        for key, value in session_data.items():
            if isinstance(value, datetime):
                serializable_data[key] = value.isoformat()
            else:
                serializable_data[key] = value
        
        # Serialize to JSON
        json_data = json.dumps(serializable_data)
        plaintext = json_data.encode('utf-8')
        
        # Encrypt
        nonce, ciphertext = self.encryption.encrypt(plaintext)
        
        # Combine nonce and ciphertext for storage
        # Format: nonce (12 bytes) + ciphertext
        encrypted_data = nonce + ciphertext
        
        return encrypted_data
    
    def _deserialize_session(self, encrypted_data: bytes) -> Dict[str, Any]:
        """
        Decrypt and deserialize session data.
        
        Args:
            encrypted_data: Encrypted session data
            
        Returns:
            Session data dictionary
            
        Raises:
            ValueError: If data is corrupted or invalid
        """
        # Split nonce and ciphertext
        nonce = encrypted_data[:12]
        ciphertext = encrypted_data[12:]
        
        # Decrypt
        plaintext = self.encryption.decrypt(nonce, ciphertext)
        
        # Deserialize from JSON
        json_data = plaintext.decode('utf-8')
        session_data = json.loads(json_data)
        
        # Convert ISO format strings back to datetime objects
        if 'created_at' in session_data:
            session_data['created_at'] = datetime.fromisoformat(session_data['created_at'])
        if 'expires_at' in session_data:
            session_data['expires_at'] = datetime.fromisoformat(session_data['expires_at'])
        if 'last_accessed' in session_data:
            session_data['last_accessed'] = datetime.fromisoformat(session_data['last_accessed'])
        
        return session_data
    
    def store(self, token: str, session_data: Dict[str, Any]) -> bool:
        """
        Store session data in Redis with encryption.
        
        Args:
            token: Session token
            session_data: Session data to store
            
        Returns:
            True if stored successfully, False otherwise
        """
        try:
            key = self._make_key(token)
            encrypted_data = self._serialize_session(session_data)
            
            # Store with TTL
            self.redis.setex(key, self.ttl_seconds, encrypted_data)
            
            logger.debug(f"Stored session for token {token[:8]}... with {self.ttl_seconds}s TTL")
            return True
            
        except Exception as e:
            logger.error(f"Failed to store session: {e}")
            return False
    
    def retrieve(self, token: str) -> Optional[Dict[str, Any]]:
        """
        Retrieve and decrypt session data from Redis.
        
        Args:
            token: Session token
            
        Returns:
            Session data dictionary if found and valid, None otherwise
        """
        try:
            key = self._make_key(token)
            encrypted_data = self.redis.get(key)
            
            if encrypted_data is None:
                logger.debug(f"Session not found for token {token[:8]}...")
                return None
            
            session_data = self._deserialize_session(encrypted_data)
            
            logger.debug(f"Retrieved session for token {token[:8]}...")
            return session_data
            
        except Exception as e:
            logger.error(f"Failed to retrieve session: {e}")
            return None
    
    def delete(self, token: str) -> bool:
        """
        Delete session from Redis.
        
        Args:
            token: Session token
            
        Returns:
            True if deleted successfully, False otherwise
        """
        try:
            key = self._make_key(token)
            result = self.redis.delete(key)
            
            if result > 0:
                logger.debug(f"Deleted session for token {token[:8]}...")
                return True
            else:
                logger.debug(f"Session not found for deletion: {token[:8]}...")
                return False
                
        except Exception as e:
            logger.error(f"Failed to delete session: {e}")
            return False
    
    def refresh(self, token: str) -> bool:
        """
        Refresh session TTL to extend expiration.
        
        Args:
            token: Session token
            
        Returns:
            True if refreshed successfully, False otherwise
        """
        try:
            key = self._make_key(token)
            result = self.redis.expire(key, self.ttl_seconds)
            
            if result:
                logger.debug(f"Refreshed session TTL for token {token[:8]}...")
                return True
            else:
                logger.debug(f"Session not found for refresh: {token[:8]}...")
                return False
                
        except Exception as e:
            logger.error(f"Failed to refresh session: {e}")
            return False
    
    def exists(self, token: str) -> bool:
        """
        Check if session exists in Redis.
        
        Args:
            token: Session token
            
        Returns:
            True if session exists, False otherwise
        """
        try:
            key = self._make_key(token)
            return self.redis.exists(key) > 0
            
        except Exception as e:
            logger.error(f"Failed to check session existence: {e}")
            return False
