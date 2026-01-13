"""
Pydantic schemas for API request/response validation.

This module defines the data models used for API endpoints,
ensuring type safety and automatic validation.
"""

from pydantic import BaseModel, Field
from typing import Optional


class UserRegister(BaseModel):
    """Schema for user registration request."""
    username: str = Field(..., min_length=3, max_length=50, description="Username (3-50 characters)")
    password: str = Field(..., min_length=6, description="Password (minimum 6 characters)")
    hash_type: str = Field(default="sha256", pattern="^(sha256|md5)$", 
                          description="Hash algorithm: 'sha256' (recommended) or 'md5' (insecure, for comparison only)")


class UserLogin(BaseModel):
    """Schema for user login request."""
    username: str = Field(..., description="Username")
    password: str = Field(..., description="Password")


class UserResponse(BaseModel):
    """Schema for user response."""
    id: int
    username: str
    hash_type: str
    
    class Config:
        from_attributes = True


class NoteCreate(BaseModel):
    """Schema for creating a new note."""
    user_id: int = Field(..., description="User ID (simplified authentication for prototype)")
    content: str = Field(..., min_length=1, description="Note content to encrypt")
    encryption_type: str = Field(default="aes", pattern="^(aes|rsa)$",
                                description="Encryption type: 'aes' (recommended) or 'rsa' (for comparison)")


class NoteResponse(BaseModel):
    """Schema for note response."""
    id: int
    encrypted_content: str
    encryption_type: str
    created_at: str
    
    class Config:
        from_attributes = True


class NoteDecrypt(BaseModel):
    """Schema for decrypting a note."""
    note_id: int = Field(..., description="Note ID to decrypt")
    user_id: int = Field(..., description="User ID (for authentication)")


class DecryptedNoteResponse(BaseModel):
    """Schema for decrypted note response."""
    id: int
    decrypted_content: str
    encryption_type: str
    created_at: str

