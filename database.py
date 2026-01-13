"""
Database module for SQLite operations.

This module handles database initialization, table creation, and all database queries.
Uses parameterized queries to prevent SQL injection attacks.
"""

import sqlite3
import os
from typing import Optional, List, Tuple

# Database file path
DB_FILE = "secure_app.db"


def get_db_connection() -> sqlite3.Connection:
    """
    Create and return a database connection.
    
    Returns:
        sqlite3.Connection: Database connection object
    """
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row  # Enable column access by name
    return conn


def init_database():
    """
    Initialize the database and create necessary tables.
    
    Creates two tables:
    - users: stores user credentials with password hashes
    - notes: stores encrypted user notes
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Create users table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            hash_type TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    # Create notes table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS notes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            encrypted_content TEXT NOT NULL,
            encryption_type TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    """)
    
    conn.commit()
    conn.close()
    print(f"Database initialized: {DB_FILE}")


def create_user(username: str, password_hash: str, hash_type: str) -> Optional[int]:
    """
    Create a new user in the database.
    
    Args:
        username: Unique username
        password_hash: Hashed password (SHA-256 or MD5)
        hash_type: Type of hash used ('sha256' or 'md5')
    
    Returns:
        int: User ID if successful, None if username already exists
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        # Parameterized query to prevent SQL injection
        cursor.execute("""
            INSERT INTO users (username, password_hash, hash_type)
            VALUES (?, ?, ?)
        """, (username, password_hash, hash_type))
        
        conn.commit()
        user_id = cursor.lastrowid
        conn.close()
        return user_id
    except sqlite3.IntegrityError:
        # Username already exists
        conn.close()
        return None


def get_user_by_username(username: str) -> Optional[dict]:
    """
    Retrieve user by username.
    
    Args:
        username: Username to search for
    
    Returns:
        dict: User data (id, username, password_hash, hash_type) or None if not found
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Parameterized query to prevent SQL injection
    cursor.execute("""
        SELECT id, username, password_hash, hash_type
        FROM users
        WHERE username = ?
    """, (username,))
    
    row = cursor.fetchone()
    conn.close()
    
    if row:
        return {
            'id': row['id'],
            'username': row['username'],
            'password_hash': row['password_hash'],
            'hash_type': row['hash_type']
        }
    return None


def get_user_by_id(user_id: int) -> Optional[dict]:
    """
    Retrieve user by ID.
    
    Args:
        user_id: User ID to search for
    
    Returns:
        dict: User data or None if not found
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Parameterized query to prevent SQL injection
    cursor.execute("""
        SELECT id, username, password_hash, hash_type
        FROM users
        WHERE id = ?
    """, (user_id,))
    
    row = cursor.fetchone()
    conn.close()
    
    if row:
        return {
            'id': row['id'],
            'username': row['username'],
            'password_hash': row['password_hash'],
            'hash_type': row['hash_type']
        }
    return None


def create_note(user_id: int, encrypted_content: str, encryption_type: str) -> int:
    """
    Create a new encrypted note for a user.
    
    Args:
        user_id: ID of the user who owns the note
        encrypted_content: Encrypted note content (base64 encoded)
        encryption_type: Type of encryption used ('aes' or 'rsa')
    
    Returns:
        int: Note ID
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Parameterized query to prevent SQL injection
    cursor.execute("""
        INSERT INTO notes (user_id, encrypted_content, encryption_type)
        VALUES (?, ?, ?)
    """, (user_id, encrypted_content, encryption_type))
    
    conn.commit()
    note_id = cursor.lastrowid
    conn.close()
    return note_id


def get_user_notes(user_id: int) -> List[dict]:
    """
    Retrieve all notes for a specific user.
    
    Args:
        user_id: ID of the user
    
    Returns:
        List[dict]: List of notes (id, encrypted_content, encryption_type, created_at)
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Parameterized query to prevent SQL injection
    cursor.execute("""
        SELECT id, encrypted_content, encryption_type, created_at
        FROM notes
        WHERE user_id = ?
        ORDER BY created_at DESC
    """, (user_id,))
    
    rows = cursor.fetchall()
    conn.close()
    
    return [
        {
            'id': row['id'],
            'encrypted_content': row['encrypted_content'],
            'encryption_type': row['encryption_type'],
            'created_at': row['created_at']
        }
        for row in rows
    ]


def get_note_by_id(note_id: int, user_id: int) -> Optional[dict]:
    """
    Retrieve a specific note by ID (only if it belongs to the user).
    
    Args:
        note_id: Note ID
        user_id: User ID (for security - ensures user can only access their own notes)
    
    Returns:
        dict: Note data or None if not found or doesn't belong to user
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Parameterized query to prevent SQL injection
    cursor.execute("""
        SELECT id, encrypted_content, encryption_type, created_at
        FROM notes
        WHERE id = ? AND user_id = ?
    """, (note_id, user_id))
    
    row = cursor.fetchone()
    conn.close()
    
    if row:
        return {
            'id': row['id'],
            'encrypted_content': row['encrypted_content'],
            'encryption_type': row['encryption_type'],
            'created_at': row['created_at']
        }
    return None

