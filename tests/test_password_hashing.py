"""
Unit tests for password hashing and verification.

Tests cover:
- Basic password hashing and verification
- Hash format validation (bcrypt with work factor 12)
- Timing attack prevention (minimum 100ms computation time)
- Error handling for invalid inputs
- Security properties (wrong password rejection, hash uniqueness)
"""

import pytest
import time
import re
from core_module.auth.password import hash_password, verify_password


class TestPasswordHashing:
    """Test suite for password hashing functionality."""
    
    def test_hash_password_basic(self):
        """Test basic password hashing produces valid bcrypt hash."""
        password = "test_password_123"
        password_hash = hash_password(password)
        
        # Verify hash is a string
        assert isinstance(password_hash, str)
        
        # Verify hash is not empty
        assert len(password_hash) > 0
        
        # Verify hash is not the same as the password
        assert password_hash != password
    
    def test_hash_format_bcrypt_work_factor_12(self):
        """Test that hash uses bcrypt format with work factor 12."""
        password = "secure_password"
        password_hash = hash_password(password)
        
        # bcrypt format: $2b$12$[22 char salt][31 char hash]
        # Total length should be 60 characters
        assert len(password_hash) == 60
        
        # Verify it starts with $2b$12$ (bcrypt version 2b, work factor 12)
        assert password_hash.startswith('$2b$12$')
        
        # Verify the format matches bcrypt pattern
        bcrypt_pattern = r'^\$2b\$12\$[./A-Za-z0-9]{53}$'
        assert re.match(bcrypt_pattern, password_hash)
    
    def test_verify_password_correct(self):
        """Test that correct password verification succeeds."""
        password = "my_secure_password"
        password_hash = hash_password(password)
        
        # Verify the correct password
        assert verify_password(password, password_hash) is True
    
    def test_verify_password_incorrect(self):
        """Test that incorrect password verification fails."""
        password = "correct_password"
        password_hash = hash_password(password)
        
        # Verify wrong passwords fail
        assert verify_password("wrong_password", password_hash) is False
        assert verify_password("correct_password_typo", password_hash) is False
    
    def test_hash_uniqueness(self):
        """Test that same password produces different hashes (unique salts)."""
        password = "same_password"
        
        hash1 = hash_password(password)
        hash2 = hash_password(password)
        hash3 = hash_password(password)
        
        # All hashes should be different due to unique salts
        assert hash1 != hash2
        assert hash2 != hash3
        assert hash1 != hash3
        
        # But all should verify correctly
        assert verify_password(password, hash1)
        assert verify_password(password, hash2)
        assert verify_password(password, hash3)
    
    def test_minimum_computation_time(self):
        """Test that hashing takes at least 100ms (timing attack prevention)."""
        password = "test_password_for_timing"
        
        start_time = time.time()
        hash_password(password)
        elapsed_ms = (time.time() - start_time) * 1000
        
        # Work factor 12 should ensure at least 100ms computation time
        # This prevents brute force attacks and timing attacks
        assert elapsed_ms >= 100, \
            f"Hashing too fast ({elapsed_ms:.2f}ms), may be vulnerable to brute force"
    
    def test_hash_password_empty_string(self):
        """Test that empty password raises ValueError."""
        with pytest.raises(ValueError, match="Password cannot be empty"):
            hash_password("")
    
    def test_hash_password_none(self):
        """Test that None password raises ValueError."""
        with pytest.raises(ValueError, match="Password cannot be empty"):
            hash_password(None)
    
    def test_verify_password_empty_password(self):
        """Test that empty password in verification raises ValueError."""
        password_hash = hash_password("valid_password")
        
        with pytest.raises(ValueError, match="Password cannot be empty"):
            verify_password("", password_hash)
    
    def test_verify_password_none_password(self):
        """Test that None password in verification raises ValueError."""
        password_hash = hash_password("valid_password")
        
        with pytest.raises(ValueError, match="Password cannot be empty"):
            verify_password(None, password_hash)
    
    def test_verify_password_empty_hash(self):
        """Test that empty hash in verification raises ValueError."""
        with pytest.raises(ValueError, match="Password hash cannot be empty"):
            verify_password("password", "")
    
    def test_verify_password_none_hash(self):
        """Test that None hash in verification raises ValueError."""
        with pytest.raises(ValueError, match="Password hash cannot be empty"):
            verify_password("password", None)
    
    def test_verify_password_invalid_hash(self):
        """Test that invalid hash format returns False instead of raising."""
        password = "test_password"
        
        # Invalid hash formats should return False, not raise exceptions
        assert verify_password(password, "invalid_hash") is False
        assert verify_password(password, "$2b$10$invalid") is False
        assert verify_password(password, "not_a_bcrypt_hash") is False
    
    def test_special_characters_in_password(self):
        """Test that passwords with special characters work correctly."""
        special_passwords = [
            "p@ssw0rd!",
            "test#123$%^",
            "unicode_密码_test",
            "spaces in password",
            "tabs\tand\nnewlines",
            "emoji_😀_password"
        ]
        
        for password in special_passwords:
            password_hash = hash_password(password)
            assert verify_password(password, password_hash) is True
            assert verify_password(password + "x", password_hash) is False
    
    def test_long_password(self):
        """Test that long passwords (up to 72 bytes) work correctly."""
        # bcrypt has a 72-byte limit, but should handle it gracefully
        long_password = "a" * 72
        password_hash = hash_password(long_password)
        
        assert verify_password(long_password, password_hash) is True
        assert verify_password(long_password[:-1], password_hash) is False
    
    def test_very_long_password(self):
        """Test that very long passwords (>72 bytes) are handled."""
        # bcrypt truncates at 72 bytes, so passwords longer than that
        # will have the same hash if they match in the first 72 bytes
        very_long_password = "a" * 100
        password_hash = hash_password(very_long_password)
        
        # Should still hash and verify
        assert verify_password(very_long_password, password_hash) is True
    
    def test_case_sensitivity(self):
        """Test that password verification is case-sensitive."""
        password = "TestPassword123"
        password_hash = hash_password(password)
        
        assert verify_password(password, password_hash) is True
        assert verify_password("testpassword123", password_hash) is False
        assert verify_password("TESTPASSWORD123", password_hash) is False
        assert verify_password("TestPassword124", password_hash) is False
    
    def test_similar_passwords(self):
        """Test that similar passwords produce different results."""
        base_password = "password123"
        similar_passwords = [
            "password123",
            "password124",
            "password12",
            "Password123",
            "password123 ",
            " password123"
        ]
        
        hashes = [hash_password(pwd) for pwd in similar_passwords]
        
        # Each password should only verify against its own hash
        for i, password in enumerate(similar_passwords):
            for j, password_hash in enumerate(hashes):
                if i == j:
                    assert verify_password(password, password_hash) is True
                else:
                    assert verify_password(password, password_hash) is False


class TestPasswordHashingIntegration:
    """Integration tests for password hashing in authentication flow."""
    
    def test_user_registration_flow(self):
        """Test typical user registration flow with password hashing."""
        # Simulate user registration
        user_password = "new_user_password_123"
        
        # Hash password for storage
        stored_hash = hash_password(user_password)
        
        # Simulate storing in database (just verify format)
        assert isinstance(stored_hash, str)
        assert len(stored_hash) == 60
        
        # Simulate user login - verify password
        login_password = "new_user_password_123"
        assert verify_password(login_password, stored_hash) is True
        
        # Simulate failed login with wrong password
        wrong_password = "wrong_password"
        assert verify_password(wrong_password, stored_hash) is False
    
    def test_password_change_flow(self):
        """Test password change flow."""
        # Original password
        old_password = "old_password_123"
        old_hash = hash_password(old_password)
        
        # Verify old password works
        assert verify_password(old_password, old_hash) is True
        
        # Change password
        new_password = "new_password_456"
        new_hash = hash_password(new_password)
        
        # Verify new password works with new hash
        assert verify_password(new_password, new_hash) is True
        
        # Verify old password doesn't work with new hash
        assert verify_password(old_password, new_hash) is False
        
        # Verify new password doesn't work with old hash
        assert verify_password(new_password, old_hash) is False
    
    def test_multiple_users_same_password(self):
        """Test that multiple users with same password get different hashes."""
        # Simulate multiple users choosing the same password
        common_password = "common_password_123"
        
        user1_hash = hash_password(common_password)
        user2_hash = hash_password(common_password)
        user3_hash = hash_password(common_password)
        
        # All hashes should be different (unique salts)
        assert user1_hash != user2_hash
        assert user2_hash != user3_hash
        
        # But all should verify correctly
        assert verify_password(common_password, user1_hash) is True
        assert verify_password(common_password, user2_hash) is True
        assert verify_password(common_password, user3_hash) is True
        
        # And each user's password shouldn't verify against other users' hashes
        # (well, it will because it's the same password, but the hashes are unique)
        # This test demonstrates that even with the same password, storage is unique
