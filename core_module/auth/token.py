"""
Session token generation utilities.

This module provides cryptographically secure session token generation
with 256 bits of entropy for authentication sessions.
"""

import secrets


def generate_session_token() -> str:
    """
    Generate a cryptographically secure session token with 256 bits of entropy.
    
    Uses secrets.token_urlsafe(32) which generates 32 random bytes (256 bits)
    and encodes them as a base64url string. The resulting string is 43 characters
    long and URL-safe (contains only alphanumeric characters, hyphens, and underscores).
    
    The secrets module uses the operating system's cryptographically secure
    random number generator (e.g., /dev/urandom on Unix, CryptGenRandom on Windows).
    
    Returns:
        str: A 43-character base64url-encoded string with 256 bits of entropy
        
    Example:
        >>> token = generate_session_token()
        >>> len(token)
        43
        >>> token1 = generate_session_token()
        >>> token2 = generate_session_token()
        >>> token1 != token2  # Tokens should be unique
        True
        
    Security Notes:
        - 256 bits of entropy provides sufficient security against brute force attacks
        - The probability of collision is negligible (2^-256)
        - Tokens are suitable for session management and authentication
        - Tokens should be transmitted only over HTTPS
        - Tokens should be stored securely (encrypted in Redis)
    """
    # Generate 32 random bytes (256 bits) and encode as base64url
    # This produces a 43-character URL-safe string
    return secrets.token_urlsafe(32)
