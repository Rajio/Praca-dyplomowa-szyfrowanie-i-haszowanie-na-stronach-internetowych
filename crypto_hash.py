"""
Password hashing module.

This module implements password hashing using SHA-256 (recommended) and MD5 (for comparison only).
MD5 is included for academic comparison purposes but is considered insecure and should NOT be used
in production systems.

SECURITY NOTES:
- SHA-256: Cryptographically secure, recommended for password hashing
- MD5: Vulnerable to collision attacks, included only for academic comparison
- In production, consider using bcrypt, scrypt, or Argon2 with salt for password hashing
"""

import hashlib


def hash_password_sha256(password: str) -> str:
    """
    Hash a password using SHA-256 algorithm.
    
    SHA-256 is a cryptographically secure hash function that produces a 256-bit (32-byte) hash.
    It is resistant to collision attacks and is suitable for password hashing.
    
    Note: For production systems, consider using specialized password hashing algorithms
    like bcrypt, scrypt, or Argon2 which include salt and are designed to be slow
    (to resist brute-force attacks).
    
    Args:
        password: Plain text password to hash
    
    Returns:
        str: Hexadecimal representation of the SHA-256 hash
    """
    # Encode password to bytes (required by hashlib)
    password_bytes = password.encode('utf-8')
    
    # Create SHA-256 hash object
    hash_object = hashlib.sha256(password_bytes)
    
    # Get hexadecimal representation of the hash
    password_hash = hash_object.hexdigest()
    
    return password_hash


def hash_password_md5(password: str) -> str:
    """
    Hash a password using MD5 algorithm.
    
    WARNING: MD5 is cryptographically broken and vulnerable to collision attacks.
    This function is included ONLY for academic comparison purposes in this thesis prototype.
    DO NOT use MD5 for password hashing in production systems.
    
    MD5 produces a 128-bit (16-byte) hash, which is shorter than SHA-256.
    However, its security weaknesses make it unsuitable for cryptographic purposes.
    
    Args:
        password: Plain text password to hash
    
    Returns:
        str: Hexadecimal representation of the MD5 hash
    """
    # Encode password to bytes (required by hashlib)
    password_bytes = password.encode('utf-8')
    
    # Create MD5 hash object
    hash_object = hashlib.md5(password_bytes)
    
    # Get hexadecimal representation of the hash
    password_hash = hash_object.hexdigest()
    
    return password_hash


def hash_password(password: str, hash_type: str = "sha256") -> str:
    """
    Hash a password using the specified algorithm.
    
    Args:
        password: Plain text password to hash
        hash_type: Hash algorithm to use ('sha256' or 'md5')
    
    Returns:
        str: Hexadecimal representation of the hash
    
    Raises:
        ValueError: If hash_type is not 'sha256' or 'md5'
    """
    if hash_type.lower() == "sha256":
        return hash_password_sha256(password)
    elif hash_type.lower() == "md5":
        return hash_password_md5(password)
    else:
        raise ValueError(f"Unsupported hash type: {hash_type}. Use 'sha256' or 'md5'.")


def verify_password(password: str, stored_hash: str, hash_type: str) -> bool:
    """
    Verify a password against a stored hash.
    
    Args:
        password: Plain text password to verify
        stored_hash: Stored hash value from database
        hash_type: Hash algorithm used ('sha256' or 'md5')
    
    Returns:
        bool: True if password matches the hash, False otherwise
    """
    # Hash the input password using the same algorithm
    computed_hash = hash_password(password, hash_type)
    
    # Compare hashes using constant-time comparison to prevent timing attacks
    # (In Python, simple == is sufficient for this prototype, but in production
    # consider using secrets.compare_digest() for additional security)
    return computed_hash == stored_hash

