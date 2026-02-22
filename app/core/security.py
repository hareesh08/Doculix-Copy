"""
Security utilities for JWT tokens, password hashing, and secret encryption.
"""
from datetime import datetime, timedelta
from typing import Optional, Dict, Any
from jose import JWTError, jwt
from passlib.context import CryptContext
from cryptography.fernet import Fernet
import base64
from app.core.config import settings


# Password hashing context using bcrypt
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


# Initialize Fernet cipher for AES-256 encryption
def _get_fernet_cipher() -> Fernet:
    """Get Fernet cipher instance from encryption key"""
    # Ensure the key is properly formatted for Fernet (32 url-safe base64-encoded bytes)
    key = settings.ENCRYPTION_KEY.encode()
    # If key is not already base64 encoded, encode it
    if len(key) != 44:  # Fernet keys are 44 bytes when base64 encoded
        key = base64.urlsafe_b64encode(key.ljust(32)[:32])
    return Fernet(key)


def create_access_token(data: Dict[str, Any], expires_delta: Optional[timedelta] = None) -> str:
    """
    Create JWT access token.
    
    Args:
        data: Dictionary containing claims to encode in the token
        expires_delta: Optional custom expiration time
        
    Returns:
        Encoded JWT token string
    """
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    
    to_encode.update({"exp": expire, "type": "access"})
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded_jwt


def create_refresh_token(data: Dict[str, Any]) -> str:
    """
    Create JWT refresh token with longer expiration.
    
    Args:
        data: Dictionary containing claims to encode in the token
        
    Returns:
        Encoded JWT refresh token string
    """
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
    to_encode.update({"exp": expire, "type": "refresh"})
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded_jwt


def verify_token(token: str, token_type: str = "access") -> Dict[str, Any]:
    """
    Verify and decode JWT token.
    
    Args:
        token: JWT token string to verify
        token_type: Expected token type ("access" or "refresh")
        
    Returns:
        Decoded token payload
        
    Raises:
        JWTError: If token is invalid, expired, or wrong type
    """
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        
        # Verify token type
        if payload.get("type") != token_type:
            raise JWTError(f"Invalid token type. Expected {token_type}")
        
        return payload
    except JWTError:
        raise


def hash_password(password: str) -> str:
    """
    Hash a password using bcrypt.
    
    Bcrypt has a 72-byte limit, so we truncate passwords to 72 bytes.
    This is a reasonable security tradeoff since 72 bytes is still very long.
    
    Args:
        password: Plain text password
        
    Returns:
        Hashed password string
    """
    # Truncate password to 72 bytes to comply with bcrypt limit
    password_bytes = password.encode('utf-8')[:72]
    return pwd_context.hash(password_bytes.decode('utf-8', errors='ignore'))


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Verify a password against its hash.
    
    Args:
        plain_password: Plain text password to verify
        hashed_password: Hashed password to compare against
        
    Returns:
        True if password matches, False otherwise
    """
    # Truncate password to 72 bytes to match hashing behavior
    password_bytes = plain_password.encode('utf-8')[:72]
    return pwd_context.verify(password_bytes.decode('utf-8', errors='ignore'), hashed_password)


def encrypt_secret(secret: str) -> bytes:
    """
    Encrypt a secret string using AES-256 (via Fernet).
    
    Args:
        secret: Plain text secret to encrypt
        
    Returns:
        Encrypted secret as bytes
    """
    cipher = _get_fernet_cipher()
    return cipher.encrypt(secret.encode())


def decrypt_secret(encrypted_secret: bytes) -> str:
    """
    Decrypt an encrypted secret.
    
    Args:
        encrypted_secret: Encrypted secret bytes
        
    Returns:
        Decrypted secret string
    """
    cipher = _get_fernet_cipher()
    return cipher.decrypt(encrypted_secret).decode()
