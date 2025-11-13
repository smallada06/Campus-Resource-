"""
Security utilities for password hashing and verification.

This module provides functions for secure password hashing using bcrypt
and other security-related utilities.
"""

try:
    import bcrypt
    _USE_BCRYPT = True
except Exception:
    # Fallback to Werkzeug's pure-python hashing if bcrypt C extension is unavailable
    from werkzeug.security import generate_password_hash, check_password_hash
    _USE_BCRYPT = False

from flask import current_app
import secrets
import string


def hash_password(password: str) -> str:
    """
    Hash a password using bcrypt.
    
    Args:
        password: The plain text password to hash
        
    Returns:
        The hashed password as a string
    """
    if _USE_BCRYPT:
        # Convert password to bytes
        password_bytes = password.encode('utf-8')
        # Generate salt and hash
        salt = bcrypt.gensalt()
        hashed = bcrypt.hashpw(password_bytes, salt)
        return hashed.decode('utf-8')
    else:
        # Use Werkzeug fallback (PBKDF2) when bcrypt C extension isn't available
        return generate_password_hash(password)


def verify_password(password: str, hashed_password: str) -> bool:
    """
    Verify a password against its hash.
    
    Args:
        password: The plain text password to verify
        hashed_password: The stored hash to verify against
        
    Returns:
        True if password matches hash, False otherwise
    """
    try:
        if _USE_BCRYPT:
            # Convert to bytes
            password_bytes = password.encode('utf-8')
            hashed_bytes = hashed_password.encode('utf-8')
            # Verify password
            return bcrypt.checkpw(password_bytes, hashed_bytes)
        else:
            return check_password_hash(hashed_password, password)
    except Exception:
        return False


def generate_reset_token(length: int = 32) -> str:
    """
    Generate a secure random token for password reset.
    
    Args:
        length: Length of the token to generate
        
    Returns:
        A secure random token string
    """
    alphabet = string.ascii_letters + string.digits
    return ''.join(secrets.choice(alphabet) for _ in range(length))


def generate_confirmation_token(length: int = 20) -> str:
    """
    Generate a confirmation token for email verification.
    
    Args:
        length: Length of the token to generate
        
    Returns:
        A secure random token string
    """
    return generate_reset_token(length)


def is_safe_url(target: str) -> bool:
    """
    Check if a URL is safe for redirects.
    
    Args:
        target: The URL to check
        
    Returns:
        True if URL is safe, False otherwise
    """
    from urllib.parse import urlparse, urljoin
    from flask import request
    
    ref_url = urlparse(request.host_url)
    test_url = urlparse(urljoin(request.host_url, target))
    
    return test_url.scheme in ('http', 'https') and ref_url.netloc == test_url.netloc


def validate_file_upload(filename: str, allowed_extensions: set = None) -> bool:
    """
    Validate uploaded file security.
    
    Args:
        filename: Name of the uploaded file
        allowed_extensions: Set of allowed file extensions
        
    Returns:
        True if file is safe, False otherwise
    """
    if allowed_extensions is None:
        allowed_extensions = {'png', 'jpg', 'jpeg', 'gif', 'pdf', 'doc', 'docx'}
    
    if not filename or '.' not in filename:
        return False
    
    extension = filename.rsplit('.', 1)[1].lower()
    return extension in allowed_extensions
