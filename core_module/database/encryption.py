"""
Encryption service for data at rest using AES-256-GCM.
"""

import os
import logging
from typing import Tuple

from cryptography.hazmat.primitives.ciphers.aead import AESGCM


logger = logging.getLogger(__name__)


class EncryptionService:
    """
    Provides encryption and decryption for sensitive data at rest.
    
    Uses AES-256-GCM (Galois/Counter Mode) for authenticated encryption,
    which provides both confidentiality and integrity protection.
    """
    
    def __init__(self, key: bytes):
        """
        Initialize encryption service with a 256-bit key.
        
        Args:
            key: 32-byte (256-bit) encryption key
            
        Raises:
            ValueError: If key is not 32 bytes
        """
        if len(key) != 32:
            raise ValueError("Encryption key must be 32 bytes (256 bits)")
        
        self.cipher = AESGCM(key)
        logger.info("EncryptionService initialized with AES-256-GCM")
    
    def encrypt(self, plaintext: bytes) -> Tuple[bytes, bytes]:
        """
        Encrypt plaintext data.
        
        Generates a random 96-bit nonce for each encryption operation.
        The nonce must be stored alongside the ciphertext for decryption.
        
        Args:
            plaintext: Data to encrypt
            
        Returns:
            Tuple of (nonce, ciphertext) where:
                - nonce: 12-byte (96-bit) random nonce
                - ciphertext: Encrypted data with authentication tag
        """
        # Generate a random 96-bit (12-byte) nonce
        nonce = os.urandom(12)
        
        # Encrypt the plaintext
        # AES-GCM automatically appends a 16-byte authentication tag
        ciphertext = self.cipher.encrypt(nonce, plaintext, None)
        
        logger.debug(f"Encrypted {len(plaintext)} bytes to {len(ciphertext)} bytes")
        
        return nonce, ciphertext
    
    def decrypt(self, nonce: bytes, ciphertext: bytes) -> bytes:
        """
        Decrypt ciphertext data.
        
        Args:
            nonce: 12-byte (96-bit) nonce used during encryption
            ciphertext: Encrypted data with authentication tag
            
        Returns:
            Decrypted plaintext data
            
        Raises:
            cryptography.exceptions.InvalidTag: If authentication fails
                (data has been tampered with or wrong key/nonce)
        """
        if len(nonce) != 12:
            raise ValueError("Nonce must be 12 bytes (96 bits)")
        
        # Decrypt and verify authentication tag
        plaintext = self.cipher.decrypt(nonce, ciphertext, None)
        
        logger.debug(f"Decrypted {len(ciphertext)} bytes to {len(plaintext)} bytes")
        
        return plaintext
    
    @staticmethod
    def generate_key() -> bytes:
        """
        Generate a new random 256-bit encryption key.
        
        Returns:
            32-byte (256-bit) random key suitable for AES-256
        """
        return AESGCM.generate_key(bit_length=256)
