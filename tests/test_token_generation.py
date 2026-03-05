"""
Unit tests for session token generation.

Tests verify that session tokens have correct entropy, length, uniqueness,
and URL-safe encoding as specified in Requirements 3.5.
"""

import pytest
from core_module.auth.token import generate_session_token


class TestSessionTokenGeneration:
    """Test suite for session token generation."""
    
    def test_token_length(self):
        """Test that generated tokens are exactly 43 characters long."""
        token = generate_session_token()
        assert len(token) == 43, f"Expected token length 43, got {len(token)}"
    
    def test_token_is_string(self):
        """Test that generated tokens are strings."""
        token = generate_session_token()
        assert isinstance(token, str), f"Expected str, got {type(token)}"
    
    def test_token_is_url_safe(self):
        """Test that tokens contain only URL-safe characters."""
        token = generate_session_token()
        # base64url uses: A-Z, a-z, 0-9, -, _
        allowed_chars = set('ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_')
        token_chars = set(token)
        assert token_chars.issubset(allowed_chars), \
            f"Token contains non-URL-safe characters: {token_chars - allowed_chars}"
    
    def test_token_uniqueness(self):
        """Test that generated tokens are unique."""
        # Generate 1000 tokens and verify they're all unique
        tokens = [generate_session_token() for _ in range(1000)]
        unique_tokens = set(tokens)
        assert len(unique_tokens) == 1000, \
            f"Expected 1000 unique tokens, got {len(unique_tokens)}"
    
    def test_token_entropy(self):
        """Test that tokens have sufficient entropy (256 bits)."""
        # 32 bytes = 256 bits
        # base64url encoding: 4 chars per 3 bytes
        # 32 bytes -> 43 chars (with padding removed)
        token = generate_session_token()
        
        # Verify length corresponds to 256 bits of entropy
        # 32 bytes * 8 bits/byte = 256 bits
        # base64url: ceil(32 * 4/3) = 43 characters
        assert len(token) == 43, "Token length doesn't match 256-bit entropy encoding"
    
    def test_token_no_padding(self):
        """Test that tokens don't contain base64 padding characters."""
        token = generate_session_token()
        assert '=' not in token, "Token should not contain padding characters"
    
    def test_multiple_calls_different_tokens(self):
        """Test that consecutive calls produce different tokens."""
        token1 = generate_session_token()
        token2 = generate_session_token()
        token3 = generate_session_token()
        
        assert token1 != token2, "Consecutive tokens should be different"
        assert token2 != token3, "Consecutive tokens should be different"
        assert token1 != token3, "Consecutive tokens should be different"
    
    def test_token_distribution(self):
        """Test that tokens have good character distribution."""
        # Generate multiple tokens and check character distribution
        tokens = [generate_session_token() for _ in range(100)]
        all_chars = ''.join(tokens)
        
        # Check that we see a variety of characters (not just a few)
        unique_chars = set(all_chars)
        # With 100 tokens (4300 chars), we should see most base64url chars
        assert len(unique_chars) >= 40, \
            f"Expected diverse character set, got only {len(unique_chars)} unique chars"
    
    def test_token_not_empty(self):
        """Test that tokens are never empty."""
        for _ in range(100):
            token = generate_session_token()
            assert token, "Token should not be empty"
            assert len(token) > 0, "Token should have positive length"


class TestTokenSecurityProperties:
    """Test security properties of generated tokens."""
    
    def test_collision_resistance(self):
        """Test that collision probability is negligible."""
        # Generate a large number of tokens and verify no collisions
        num_tokens = 10000
        tokens = [generate_session_token() for _ in range(num_tokens)]
        unique_tokens = set(tokens)
        
        # With 256 bits of entropy, collision probability is negligible
        # Even with 10,000 tokens, we should see no collisions
        assert len(unique_tokens) == num_tokens, \
            f"Collision detected: {num_tokens - len(unique_tokens)} duplicates"
    
    def test_unpredictability(self):
        """Test that tokens are unpredictable (no obvious patterns)."""
        tokens = [generate_session_token() for _ in range(100)]
        
        # Check that tokens don't share common prefixes
        prefixes = [token[:10] for token in tokens]
        unique_prefixes = set(prefixes)
        # Most prefixes should be unique
        assert len(unique_prefixes) >= 95, \
            "Tokens show predictable patterns in prefixes"
        
        # Check that tokens don't share common suffixes
        suffixes = [token[-10:] for token in tokens]
        unique_suffixes = set(suffixes)
        assert len(unique_suffixes) >= 95, \
            "Tokens show predictable patterns in suffixes"
    
    def test_no_sequential_patterns(self):
        """Test that tokens don't contain obvious sequential patterns."""
        token = generate_session_token()
        
        # Check for sequential characters (e.g., "abc", "123")
        sequential_count = 0
        for i in range(len(token) - 2):
            chars = token[i:i+3]
            # Check if three consecutive chars are sequential
            if (chars.isalpha() and 
                ord(chars[1]) == ord(chars[0]) + 1 and 
                ord(chars[2]) == ord(chars[1]) + 1):
                sequential_count += 1
            elif (chars.isdigit() and 
                  int(chars[1]) == int(chars[0]) + 1 and 
                  int(chars[2]) == int(chars[1]) + 1):
                sequential_count += 1
        
        # Allow a few sequential patterns by chance, but not many
        assert sequential_count <= 2, \
            f"Token contains too many sequential patterns: {sequential_count}"


class TestTokenIntegration:
    """Integration tests for token usage in authentication context."""
    
    def test_token_suitable_for_session_storage(self):
        """Test that tokens can be used as dictionary keys."""
        tokens = [generate_session_token() for _ in range(100)]
        session_store = {token: f"session_{i}" for i, token in enumerate(tokens)}
        
        # Verify all tokens are stored
        assert len(session_store) == 100
        
        # Verify tokens can be retrieved
        for i, token in enumerate(tokens):
            assert session_store[token] == f"session_{i}"
    
    def test_token_suitable_for_url_transmission(self):
        """Test that tokens are safe for URL transmission."""
        token = generate_session_token()
        
        # Verify no characters that need URL encoding
        import urllib.parse
        encoded = urllib.parse.quote(token, safe='')
        # If token is URL-safe, encoding shouldn't change it
        # (except possibly for '-' and '_' which are safe)
        assert encoded.replace('%2D', '-').replace('%5F', '_') == token or encoded == token
    
    def test_token_suitable_for_http_headers(self):
        """Test that tokens are safe for HTTP headers."""
        token = generate_session_token()
        
        # HTTP headers should not contain control characters or spaces
        assert ' ' not in token
        assert '\n' not in token
        assert '\r' not in token
        assert '\t' not in token
        
        # Verify all characters are ASCII printable
        assert all(32 <= ord(c) <= 126 for c in token)
