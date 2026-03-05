"""
Password hashing and verification utilities using bcrypt.

This module provides secure password hashing with bcrypt work factor 12,
ensuring minimum 100ms computation time for timing attack prevention.
"""

import bcrypt


def hash_password(password: str) -> str:
    """
    Hash a password using bcrypt with work factor 12.
    
    The bcrypt algorithm automatically generates a unique salt for each password
    and includes it in the returned hash. Work factor 12 ensures a minimum
    computation time of approximately 100ms to prevent timing attacks and
    brute force attempts.
    
    Note: bcrypt has a 72-byte limit. Passwords longer than 72 bytes will be
    automatically truncated.
    
    Args:
        password: Plain text password to hash
        
    Returns:
        str: bcrypt hash string in the format $2b$12$[salt][hash]
        
    Raises:
        ValueError: If password is empty or None
        
    Example:
        >>> password_hash = hash_password("my_secure_password")
        >>> password_hash.startswith('$2b$12$')
        True
    """
    if not password:
        raise ValueError("Password cannot be empty")
    
    # Generate salt with work factor 12 (2^12 = 4096 iterations)
    salt = bcrypt.gensalt(rounds=12)
    
    # bcrypt has a 72-byte limit, truncate if necessary
    password_bytes = password.encode('utf-8')[:72]
    
    # Hash the password with the generated salt
    password_hash = bcrypt.hashpw(password_bytes, salt)
    
    # Return as string for database storage
    return password_hash.decode('utf-8')


def verify_password(password: str, password_hash: str) -> bool:
    """
    Verify a password against a bcrypt hash.
    
    This function uses constant-time comparison to prevent timing attacks.
    The bcrypt library handles extracting the salt from the hash and
    comparing the result securely.
    
    Note: bcrypt has a 72-byte limit. Passwords longer than 72 bytes will be
    automatically truncated to match the hashing behavior.
    
    Args:
        password: Plain text password to verify
        password_hash: bcrypt hash string to verify against
        
    Returns:
        bool: True if password matches the hash, False otherwise
        
    Raises:
        ValueError: If password or password_hash is empty or None
        
    Example:
        >>> password_hash = hash_password("my_secure_password")
        >>> verify_password("my_secure_password", password_hash)
        True
        >>> verify_password("wrong_password", password_hash)
        False
    """
    if not password:
        raise ValueError("Password cannot be empty")
    if not password_hash:
        raise ValueError("Password hash cannot be empty")
    
    try:
        # bcrypt has a 72-byte limit, truncate if necessary
        password_bytes = password.encode('utf-8')[:72]
        
        # bcrypt.checkpw performs constant-time comparison
        return bcrypt.checkpw(
            password_bytes,
            password_hash.encode('utf-8')
        )
    except Exception:
        # If hash is invalid or corrupted, return False
        return False
