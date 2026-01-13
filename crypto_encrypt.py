"""
Data encryption module.

This module implements symmetric encryption (AES) and asymmetric encryption (RSA)
for encrypting user data (e.g., private notes).

CRYPTOGRAPHY NOTES:
- AES (Advanced Encryption Standard): Symmetric encryption, fast and efficient.
  Recommended for encrypting user data. Suitable for bulk data encryption.
- RSA (Rivest-Shamir-Adleman): Asymmetric encryption, slower than AES.
  Typically used for encrypting keys or small data, not bulk data.
  Included for academic comparison purposes.

For this prototype, keys are stored in files. In production, keys should be
managed through a proper key management system (KMS).
"""

import os
import base64
from Crypto.Cipher import AES, PKCS1_OAEP
from Crypto.PublicKey import RSA
from Crypto.Random import get_random_bytes
from Crypto.Util.Padding import pad, unpad


# Key file paths
AES_KEY_FILE = "aes_key.bin"
RSA_PRIVATE_KEY_FILE = "rsa_private_key.pem"
RSA_PUBLIC_KEY_FILE = "rsa_public_key.pem"


def generate_aes_key() -> bytes:
    """
    Generate a new AES-256 key (32 bytes).
    
    AES-256 uses a 256-bit key, which provides strong security.
    The key is randomly generated using cryptographically secure random number generator.
    
    Returns:
        bytes: 32-byte AES key
    """
    return get_random_bytes(32)  # 32 bytes = 256 bits


def load_or_generate_aes_key() -> bytes:
    """
    Load existing AES key from file or generate a new one if it doesn't exist.
    
    Returns:
        bytes: AES key
    """
    if os.path.exists(AES_KEY_FILE):
        with open(AES_KEY_FILE, 'rb') as f:
            return f.read()
    else:
        key = generate_aes_key()
        with open(AES_KEY_FILE, 'wb') as f:
            f.write(key)
        print(f"AES key generated and saved to {AES_KEY_FILE}")
        return key


def encrypt_aes(plaintext: str, key: bytes = None) -> str:
    """
    Encrypt data using AES-256 in EAX mode.
    
    AES (Advanced Encryption Standard) is a symmetric encryption algorithm.
    It is fast, efficient, and suitable for encrypting large amounts of data.
    EAX mode provides authenticated encryption (confidentiality + authenticity).
    
    Args:
        plaintext: Plain text data to encrypt
        key: AES key (32 bytes). If None, loads or generates a key.
    
    Returns:
        str: Base64-encoded encrypted data (format: nonce|ciphertext|tag)
    """
    if key is None:
        key = load_or_generate_aes_key()
    
    # Convert plaintext to bytes
    plaintext_bytes = plaintext.encode('utf-8')
    
    # Create AES cipher in EAX mode (provides authenticated encryption)
    cipher = AES.new(key, AES.MODE_EAX)
    
    # Encrypt the data
    ciphertext, tag = cipher.encrypt_and_digest(plaintext_bytes)
    
    # Combine nonce, ciphertext, and tag for storage
    # Format: nonce (16 bytes) + tag (16 bytes) + ciphertext (variable length)
    encrypted_data = cipher.nonce + tag + ciphertext
    
    # Encode to base64 for storage in database
    encrypted_b64 = base64.b64encode(encrypted_data).decode('utf-8')
    
    return encrypted_b64


def decrypt_aes(encrypted_b64: str, key: bytes = None) -> str:
    """
    Decrypt data encrypted with AES-256 in EAX mode.
    
    Args:
        encrypted_b64: Base64-encoded encrypted data
        key: AES key (32 bytes). If None, loads from file.
    
    Returns:
        str: Decrypted plain text
    
    Raises:
        ValueError: If decryption fails (e.g., wrong key or corrupted data)
    """
    if key is None:
        key = load_or_generate_aes_key()
    
    # Decode from base64
    encrypted_data = base64.b64decode(encrypted_b64)
    
    # Extract nonce (first 16 bytes), tag (next 16 bytes), and ciphertext (rest)
    nonce = encrypted_data[:16]
    tag = encrypted_data[16:32]
    ciphertext = encrypted_data[32:]
    
    # Create AES cipher in EAX mode
    cipher = AES.new(key, AES.MODE_EAX, nonce=nonce)
    
    # Decrypt and verify authenticity
    try:
        plaintext_bytes = cipher.decrypt_and_verify(ciphertext, tag)
        return plaintext_bytes.decode('utf-8')
    except ValueError as e:
        raise ValueError("Decryption failed: Invalid key or corrupted data") from e


def generate_rsa_keypair(key_size: int = 2048):
    """
    Generate a new RSA key pair.
    
    RSA is an asymmetric encryption algorithm that uses a public key for encryption
    and a private key for decryption. Key size of 2048 bits is considered secure
    for current standards (though 3072 or 4096 bits are recommended for long-term security).
    
    RSA is slower than AES and is typically used for:
    - Encrypting small amounts of data (e.g., symmetric keys)
    - Digital signatures
    - Key exchange
    
    Args:
        key_size: RSA key size in bits (default: 2048)
    
    Returns:
        tuple: (private_key, public_key) as RSA key objects
    """
    key = RSA.generate(key_size)
    private_key = key
    public_key = key.publickey()
    return private_key, public_key


def load_or_generate_rsa_keypair():
    """
    Load existing RSA key pair from files or generate a new one if they don't exist.
    
    Returns:
        tuple: (private_key, public_key) as RSA key objects
    """
    if os.path.exists(RSA_PRIVATE_KEY_FILE) and os.path.exists(RSA_PUBLIC_KEY_FILE):
        # Load existing keys
        with open(RSA_PRIVATE_KEY_FILE, 'rb') as f:
            private_key = RSA.import_key(f.read())
        with open(RSA_PUBLIC_KEY_FILE, 'rb') as f:
            public_key = RSA.import_key(f.read())
        return private_key, public_key
    else:
        # Generate new keys
        private_key, public_key = generate_rsa_keypair()
        
        # Save keys to files
        with open(RSA_PRIVATE_KEY_FILE, 'wb') as f:
            f.write(private_key.export_key())
        with open(RSA_PUBLIC_KEY_FILE, 'wb') as f:
            f.write(public_key.export_key())
        
        print(f"RSA key pair generated and saved to {RSA_PRIVATE_KEY_FILE} and {RSA_PUBLIC_KEY_FILE}")
        return private_key, public_key


def encrypt_rsa(plaintext: str, public_key=None) -> str:
    """
    Encrypt data using RSA encryption.
    
    WARNING: RSA has limitations on the size of data it can encrypt directly.
    For a 2048-bit key, the maximum plaintext size is approximately 245 bytes.
    For larger data, RSA is typically used to encrypt a symmetric key, which then
    encrypts the actual data (hybrid encryption).
    
    This implementation encrypts the data directly for simplicity in this prototype.
    If the data is too large, it will raise an error.
    
    Args:
        plaintext: Plain text data to encrypt (must be small enough for RSA)
        public_key: RSA public key. If None, loads or generates keys.
    
    Returns:
        str: Base64-encoded encrypted data
    
    Raises:
        ValueError: If plaintext is too large for RSA encryption
    """
    if public_key is None:
        _, public_key = load_or_generate_rsa_keypair()
    
    # Convert plaintext to bytes
    plaintext_bytes = plaintext.encode('utf-8')
    
    # Check if data is too large for RSA (for 2048-bit key, max ~245 bytes)
    max_size = (public_key.size_in_bits() // 8) - 42  # OAEP padding overhead
    if len(plaintext_bytes) > max_size:
        raise ValueError(
            f"Data too large for RSA encryption. Maximum size: {max_size} bytes. "
            f"Consider using AES for large data or implement hybrid encryption."
        )
    
    # Create RSA cipher with OAEP padding (recommended for security)
    cipher = PKCS1_OAEP.new(public_key)
    
    # Encrypt the data
    ciphertext = cipher.encrypt(plaintext_bytes)
    
    # Encode to base64 for storage in database
    encrypted_b64 = base64.b64encode(ciphertext).decode('utf-8')
    
    return encrypted_b64


def decrypt_rsa(encrypted_b64: str, private_key=None) -> str:
    """
    Decrypt data encrypted with RSA.
    
    Args:
        encrypted_b64: Base64-encoded encrypted data
        private_key: RSA private key. If None, loads from file.
    
    Returns:
        str: Decrypted plain text
    
    Raises:
        ValueError: If decryption fails (e.g., wrong key or corrupted data)
    """
    if private_key is None:
        private_key, _ = load_or_generate_rsa_keypair()
    
    # Decode from base64
    ciphertext = base64.b64decode(encrypted_b64)
    
    # Create RSA cipher with OAEP padding
    cipher = PKCS1_OAEP.new(private_key)
    
    # Decrypt the data
    try:
        plaintext_bytes = cipher.decrypt(ciphertext)
        return plaintext_bytes.decode('utf-8')
    except ValueError as e:
        raise ValueError("RSA decryption failed: Invalid key or corrupted data") from e


def encrypt_data(plaintext: str, encryption_type: str = "aes") -> str:
    """
    Encrypt data using the specified encryption algorithm.
    
    Args:
        plaintext: Plain text data to encrypt
        encryption_type: Encryption algorithm ('aes' or 'rsa')
    
    Returns:
        str: Base64-encoded encrypted data
    
    Raises:
        ValueError: If encryption_type is not 'aes' or 'rsa', or if data is too large for RSA
    """
    if encryption_type.lower() == "aes":
        return encrypt_aes(plaintext)
    elif encryption_type.lower() == "rsa":
        return encrypt_rsa(plaintext)
    else:
        raise ValueError(f"Unsupported encryption type: {encryption_type}. Use 'aes' or 'rsa'.")


def decrypt_data(encrypted_b64: str, encryption_type: str) -> str:
    """
    Decrypt data using the specified encryption algorithm.
    
    Args:
        encrypted_b64: Base64-encoded encrypted data
        encryption_type: Encryption algorithm used ('aes' or 'rsa')
    
    Returns:
        str: Decrypted plain text
    
    Raises:
        ValueError: If decryption fails or encryption_type is invalid
    """
    if encryption_type.lower() == "aes":
        return decrypt_aes(encrypted_b64)
    elif encryption_type.lower() == "rsa":
        return decrypt_rsa(encrypted_b64)
    else:
        raise ValueError(f"Unsupported encryption type: {encryption_type}. Use 'aes' or 'rsa'.")

