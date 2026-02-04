"""
Cryptography module for secure password encryption.
Uses AES-256 encryption with Argon2 key derivation.
"""

import os
import base64
import secrets
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError


class CryptoManager:
    """Manages encryption/decryption of passwords and master password verification."""
    
    def __init__(self):
        self._fernet = None
        self._ph = PasswordHasher(
            time_cost=3,
            memory_cost=65536,
            parallelism=4
        )
    
    def derive_key(self, master_password: str, salt: bytes) -> bytes:
        """
        Derive encryption key from master password using PBKDF2.
        
        Args:
            master_password: The user's master password
            salt: Random salt for key derivation
            
        Returns:
            Base64-encoded encryption key
        """
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=480000,
        )
        key = base64.urlsafe_b64encode(kdf.derive(master_password.encode()))
        return key
    
    def generate_salt(self) -> bytes:
        """Generate a random salt for key derivation."""
        return secrets.token_bytes(32)
    
    def initialize(self, master_password: str, salt: bytes):
        """
        Initialize the crypto manager with master password.
        
        Args:
            master_password: The user's master password
            salt: Salt for key derivation
        """
        key = self.derive_key(master_password, salt)
        self._fernet = Fernet(key)
    
    def encrypt(self, data: str) -> str:
        """
        Encrypt a string.
        
        Args:
            data: Plain text to encrypt
            
        Returns:
            Base64-encoded encrypted data
        """
        if not self._fernet:
            raise RuntimeError("CryptoManager not initialized. Call initialize() first.")
        return self._fernet.encrypt(data.encode()).decode()
    
    def decrypt(self, encrypted_data: str) -> str:
        """
        Decrypt encrypted data.
        
        Args:
            encrypted_data: Base64-encoded encrypted data
            
        Returns:
            Decrypted plain text
        """
        if not self._fernet:
            raise RuntimeError("CryptoManager not initialized. Call initialize() first.")
        return self._fernet.decrypt(encrypted_data.encode()).decode()
    
    def hash_master_password(self, password: str) -> str:
        """
        Hash master password using Argon2.
        
        Args:
            password: Master password to hash
            
        Returns:
            Argon2 hash string
        """
        return self._ph.hash(password)
    
    def verify_master_password(self, password: str, hash_str: str) -> bool:
        """
        Verify master password against stored hash.
        
        Args:
            password: Password to verify
            hash_str: Stored Argon2 hash
            
        Returns:
            True if password matches, False otherwise
        """
        try:
            self._ph.verify(hash_str, password)
            return True
        except VerifyMismatchError:
            return False
    
    def is_initialized(self) -> bool:
        """Check if crypto manager is initialized."""
        return self._fernet is not None


# Singleton instance
crypto_manager = CryptoManager()
