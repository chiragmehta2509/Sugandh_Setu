"""
Unit tests for EncryptionService.
"""

import pytest
from cryptography.exceptions import InvalidTag

from core_module.database.encryption import EncryptionService


class TestEncryptionService:
    """Test suite for EncryptionService."""
    
    def test_initialization_with_valid_key(self):
        """Test EncryptionService initializes with valid 32-byte key."""
        key = EncryptionService.generate_key()
        service = EncryptionService(key)
        assert service.cipher is not None
    
    def test_initialization_with_invalid_key_length(self):
        """Test EncryptionService raises error with invalid key length."""
        invalid_key = b"short_key"
        
        with pytest.raises(ValueError, match="Encryption key must be 32 bytes"):
            EncryptionService(invalid_key)
    
    def test_generate_key_returns_32_bytes(self):
        """Test generate_key returns 32-byte key."""
        key = EncryptionService.generate_key()
        assert len(key) == 32
    
    def test_generate_key_returns_unique_keys(self):
        """Test generate_key returns unique keys each time."""
        key1 = EncryptionService.generate_key()
        key2 = EncryptionService.generate_key()
        assert key1 != key2
    
    def test_encrypt_returns_nonce_and_ciphertext(self):
        """Test encrypt returns tuple of (nonce, ciphertext)."""
        key = EncryptionService.generate_key()
        service = EncryptionService(key)
        plaintext = b"sensitive data"
        
        nonce, ciphertext = service.encrypt(plaintext)
        
        assert isinstance(nonce, bytes)
        assert isinstance(ciphertext, bytes)
        assert len(nonce) == 12  # 96 bits
        assert len(ciphertext) > len(plaintext)  # Includes auth tag
    
    def test_encrypt_generates_unique_nonces(self):
        """Test encrypt generates unique nonces for each encryption."""
        key = EncryptionService.generate_key()
        service = EncryptionService(key)
        plaintext = b"sensitive data"
        
        nonce1, _ = service.encrypt(plaintext)
        nonce2, _ = service.encrypt(plaintext)
        
        assert nonce1 != nonce2
    
    def test_decrypt_with_valid_nonce_and_ciphertext(self):
        """Test decrypt successfully decrypts with correct nonce and ciphertext."""
        key = EncryptionService.generate_key()
        service = EncryptionService(key)
        plaintext = b"sensitive data"
        
        nonce, ciphertext = service.encrypt(plaintext)
        decrypted = service.decrypt(nonce, ciphertext)
        
        assert decrypted == plaintext
    
    def test_decrypt_with_wrong_nonce_fails(self):
        """Test decrypt fails with wrong nonce."""
        key = EncryptionService.generate_key()
        service = EncryptionService(key)
        plaintext = b"sensitive data"
        
        _, ciphertext = service.encrypt(plaintext)
        wrong_nonce = b"wrongnonce12"  # 12 bytes but wrong
        
        with pytest.raises(InvalidTag):
            service.decrypt(wrong_nonce, ciphertext)
    
    def test_decrypt_with_wrong_key_fails(self):
        """Test decrypt fails with wrong key."""
        key1 = EncryptionService.generate_key()
        key2 = EncryptionService.generate_key()
        service1 = EncryptionService(key1)
        service2 = EncryptionService(key2)
        plaintext = b"sensitive data"
        
        nonce, ciphertext = service1.encrypt(plaintext)
        
        with pytest.raises(InvalidTag):
            service2.decrypt(nonce, ciphertext)
    
    def test_decrypt_with_tampered_ciphertext_fails(self):
        """Test decrypt fails with tampered ciphertext."""
        key = EncryptionService.generate_key()
        service = EncryptionService(key)
        plaintext = b"sensitive data"
        
        nonce, ciphertext = service.encrypt(plaintext)
        
        # Tamper with ciphertext
        tampered_ciphertext = bytes([b ^ 0xFF for b in ciphertext])
        
        with pytest.raises(InvalidTag):
            service.decrypt(nonce, tampered_ciphertext)
    
    def test_decrypt_with_invalid_nonce_length(self):
        """Test decrypt raises error with invalid nonce length."""
        key = EncryptionService.generate_key()
        service = EncryptionService(key)
        plaintext = b"sensitive data"
        
        _, ciphertext = service.encrypt(plaintext)
        invalid_nonce = b"short"
        
        with pytest.raises(ValueError, match="Nonce must be 12 bytes"):
            service.decrypt(invalid_nonce, ciphertext)
    
    def test_encrypt_decrypt_round_trip_with_empty_data(self):
        """Test encrypt/decrypt round trip with empty data."""
        key = EncryptionService.generate_key()
        service = EncryptionService(key)
        plaintext = b""
        
        nonce, ciphertext = service.encrypt(plaintext)
        decrypted = service.decrypt(nonce, ciphertext)
        
        assert decrypted == plaintext
    
    def test_encrypt_decrypt_round_trip_with_large_data(self):
        """Test encrypt/decrypt round trip with large data."""
        key = EncryptionService.generate_key()
        service = EncryptionService(key)
        plaintext = b"x" * 1024 * 1024  # 1 MB
        
        nonce, ciphertext = service.encrypt(plaintext)
        decrypted = service.decrypt(nonce, ciphertext)
        
        assert decrypted == plaintext
    
    def test_encrypt_decrypt_round_trip_with_unicode_data(self):
        """Test encrypt/decrypt round trip with unicode data."""
        key = EncryptionService.generate_key()
        service = EncryptionService(key)
        plaintext = "Hello 世界 🌍".encode('utf-8')
        
        nonce, ciphertext = service.encrypt(plaintext)
        decrypted = service.decrypt(nonce, ciphertext)
        
        assert decrypted == plaintext
        assert decrypted.decode('utf-8') == "Hello 世界 🌍"
    
    def test_ciphertext_includes_authentication_tag(self):
        """Test ciphertext is longer than plaintext (includes 16-byte auth tag)."""
        key = EncryptionService.generate_key()
        service = EncryptionService(key)
        plaintext = b"test"
        
        _, ciphertext = service.encrypt(plaintext)
        
        # AES-GCM adds a 16-byte authentication tag
        assert len(ciphertext) == len(plaintext) + 16
