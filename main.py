"""
FastAPI application for secure web application prototype.

This is a prototype application for an engineering thesis demonstrating
cryptographic security mechanisms including password hashing and data encryption.

Section: 6.2 Studium przypadku: Implementacja zabezpieczeń na przykładowej stronie internetowej

The application provides:
- User registration with password hashing (SHA-256 or MD5 for comparison)
- User login with password verification
- Secure storage of encrypted user notes (AES or RSA encryption)
"""

from fastapi import FastAPI, HTTPException, status, Request
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from fastapi.encoders import jsonable_encoder
from fastapi.middleware.cors import CORSMiddleware
import json
import database
import crypto_hash
import crypto_encrypt
from schemas import (
    UserRegister, UserLogin, UserResponse,
    NoteCreate, NoteResponse, NoteDecrypt, DecryptedNoteResponse
)

# Initialize FastAPI application
app = FastAPI(
    title="Secure Web Application Prototype",
    description="""
    Prototype aplikacji internetowej z implementacją mechanizmów kryptograficznych
    dla pracy dyplomowej inżynierskiej.
    
    Demonstruje:
    - Hashowanie haseł (SHA-256 i MD5 dla porównania)
    - Szyfrowanie danych użytkownika (AES i RSA)
    - Bezpieczne przechowywanie danych w bazie SQLite
    
    **UWAGA:** Przy wysyłaniu JSON z nowymi liniami, użyj \\n zamiast rzeczywistych przełamań linii.
    """,
    version="1.0.0"
)

# Add CORS middleware (optional, for testing from browser)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Custom exception handler for better error messages
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """
    Custom handler for validation errors to provide clearer error messages.
    """
    errors = exc.errors()
    error_details = []
    for error in errors:
        if error["type"] == "json_invalid":
            error_msg = error.get("ctx", {}).get("error", "Unknown JSON error")
            error_details.append({
                "field": ".".join(str(loc) for loc in error["loc"]),
                "message": "Invalid JSON format. Make sure all special characters (newlines, quotes) are properly escaped.",
                "detail": error_msg,
                "common_fix": "Replace actual newlines with \\n. Example: 'Line 1\\nLine 2' instead of 'Line 1\nLine 2'"
            })
        else:
            error_details.append({
                "field": ".".join(str(loc) for loc in error["loc"]),
                "message": error["msg"],
                "type": error["type"]
            })
    
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content=jsonable_encoder({
            "detail": error_details,
            "hint": "If sending JSON with newlines or special characters, ensure they are properly escaped (use \\n for newlines)",
            "example_correct": {
                "user_id": 1,
                "content": "Line 1\\nLine 2",
                "encryption_type": "aes"
            },
            "example_wrong": {
                "user_id": 1,
                "content": "Line 1\nLine 2",  # Actual newline - will cause error
                "encryption_type": "aes"
            }
        })
    )


# Initialize database on startup
@app.on_event("startup")
async def startup_event():
    """Initialize database tables on application startup."""
    database.init_database()


@app.get("/")
async def root():
    """Root endpoint with API information."""
    return {
        "message": "Secure Web Application Prototype",
        "description": "Prototype for engineering thesis - cryptographic security implementation",
        "endpoints": {
            "register": "POST /register - Register a new user",
            "login": "POST /login - Login and verify user credentials",
            "create_note": "POST /notes - Create an encrypted note",
            "get_notes": "GET /notes?user_id={id} - Get all notes for a user",
            "decrypt_note": "POST /notes/decrypt - Decrypt a specific note",
            "docs": "GET /docs - Swagger UI documentation",
            "redoc": "GET /redoc - ReDoc documentation"
        }
    }


@app.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register_user(user_data: UserRegister):
    """
    Register a new user.
    
    The password is hashed using the specified algorithm (SHA-256 or MD5)
    and stored in the database. Passwords are NEVER stored in plaintext.
    
    Args:
        user_data: User registration data (username, password, hash_type)
    
    Returns:
        UserResponse: Created user information
    
    Raises:
        HTTPException: If username already exists or validation fails
    """
    # Hash the password using the specified algorithm
    password_hash = crypto_hash.hash_password(user_data.password, user_data.hash_type)
    
    # Create user in database
    user_id = database.create_user(
        username=user_data.username,
        password_hash=password_hash,
        hash_type=user_data.hash_type
    )
    
    if user_id is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username already exists"
        )
    
    return UserResponse(
        id=user_id,
        username=user_data.username,
        hash_type=user_data.hash_type
    )


@app.post("/login", response_model=UserResponse)
async def login_user(login_data: UserLogin):
    """
    Login and authenticate a user.
    
    The input password is hashed and compared with the stored hash.
    Authentication succeeds only if hashes match.
    
    Args:
        login_data: User login credentials (username, password)
    
    Returns:
        UserResponse: Authenticated user information
    
    Raises:
        HTTPException: If username doesn't exist or password is incorrect
    """
    # Retrieve user from database
    user = database.get_user_by_username(login_data.username)
    
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password"
        )
    
    # Verify password using the hash type stored in database
    is_valid = crypto_hash.verify_password(
        login_data.password,
        user['password_hash'],
        user['hash_type']
    )
    
    if not is_valid:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password"
        )
    
    return UserResponse(
        id=user['id'],
        username=user['username'],
        hash_type=user['hash_type']
    )


@app.post("/notes", response_model=NoteResponse, status_code=status.HTTP_201_CREATED)
async def create_note(note_data: NoteCreate):
    """
    Create a new encrypted note for a user.
    
    The note content is encrypted using the specified algorithm (AES or RSA)
    and stored in the database. Only encrypted data is stored.
    
    Args:
        note_data: Note creation data (user_id, content, encryption_type)
    
    Returns:
        NoteResponse: Created note information (with encrypted content)
    
    Raises:
        HTTPException: If user doesn't exist, encryption fails, or data is too large for RSA
    """
    # Verify user exists
    user = database.get_user_by_id(note_data.user_id)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    try:
        # Encrypt the note content
        encrypted_content = crypto_encrypt.encrypt_data(
            note_data.content,
            note_data.encryption_type
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    
    # Store encrypted note in database
    note_id = database.create_note(
        user_id=note_data.user_id,
        encrypted_content=encrypted_content,
        encryption_type=note_data.encryption_type
    )
    
    # Retrieve the created note to get timestamp
    note = database.get_note_by_id(note_id, note_data.user_id)
    
    return NoteResponse(
        id=note['id'],
        encrypted_content=note['encrypted_content'],
        encryption_type=note['encryption_type'],
        created_at=note['created_at']
    )


@app.get("/notes", response_model=list[NoteResponse])
async def get_notes(user_id: int):
    """
    Retrieve all encrypted notes for a specific user.
    
    Returns only encrypted content. Use /notes/decrypt endpoint to decrypt.
    
    Args:
        user_id: ID of the user
    
    Returns:
        List[NoteResponse]: List of encrypted notes
    
    Raises:
        HTTPException: If user doesn't exist
    """
    # Verify user exists
    user = database.get_user_by_id(user_id)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Retrieve all notes for the user
    notes = database.get_user_notes(user_id)
    
    return [
        NoteResponse(
            id=note['id'],
            encrypted_content=note['encrypted_content'],
            encryption_type=note['encryption_type'],
            created_at=note['created_at']
        )
        for note in notes
    ]


@app.post("/notes/decrypt", response_model=DecryptedNoteResponse)
async def decrypt_note(decrypt_data: NoteDecrypt):
    """
    Decrypt a specific note.
    
    The note is retrieved from the database and decrypted using the appropriate
    algorithm based on how it was encrypted.
    
    Args:
        decrypt_data: Decryption request (note_id, user_id)
    
    Returns:
        DecryptedNoteResponse: Decrypted note with plain text content
    
    Raises:
        HTTPException: If note doesn't exist, doesn't belong to user, or decryption fails
    """
    # Retrieve note from database (ensures it belongs to the user)
    note = database.get_note_by_id(decrypt_data.note_id, decrypt_data.user_id)
    
    if note is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Note not found or access denied"
        )
    
    try:
        # Decrypt the note content
        decrypted_content = crypto_encrypt.decrypt_data(
            note['encrypted_content'],
            note['encryption_type']
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Decryption failed: {str(e)}"
        )
    
    return DecryptedNoteResponse(
        id=note['id'],
        decrypted_content=decrypted_content,
        encryption_type=note['encryption_type'],
        created_at=note['created_at']
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

