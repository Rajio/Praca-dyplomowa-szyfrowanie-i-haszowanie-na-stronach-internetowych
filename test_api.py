"""
Test script for API endpoints.

This script demonstrates how to properly send requests to the API
with correctly formatted JSON. Use this as a reference for testing.

Usage:
    python test_api.py
"""

import requests
import json

BASE_URL = "http://localhost:8000"


def test_register_user():
    """Test user registration."""
    print("\n" + "="*60)
    print("TEST: Register User")
    print("="*60)
    
    url = f"{BASE_URL}/register"
    data = {
        "username": "testuser",
        "password": "SecurePass123!",
        "hash_type": "sha256"
    }
    
    response = requests.post(url, json=data)
    print(f"Status Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    return response.json() if response.status_code == 201 else None


def test_login(username: str, password: str):
    """Test user login."""
    print("\n" + "="*60)
    print("TEST: Login")
    print("="*60)
    
    url = f"{BASE_URL}/login"
    data = {
        "username": username,
        "password": password
    }
    
    response = requests.post(url, json=data)
    print(f"Status Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    return response.json() if response.status_code == 200 else None


def test_create_note(user_id: int, content: str, encryption_type: str = "aes"):
    """Test creating an encrypted note."""
    print("\n" + "="*60)
    print("TEST: Create Encrypted Note")
    print("="*60)
    
    url = f"{BASE_URL}/notes"
    data = {
        "user_id": user_id,
        "content": content,
        "encryption_type": encryption_type
    }
    
    response = requests.post(url, json=data)
    print(f"Status Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    return response.json() if response.status_code == 201 else None


def test_get_notes(user_id: int):
    """Test retrieving user notes."""
    print("\n" + "="*60)
    print("TEST: Get User Notes")
    print("="*60)
    
    url = f"{BASE_URL}/notes"
    params = {"user_id": user_id}
    
    response = requests.get(url, params=params)
    print(f"Status Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    return response.json() if response.status_code == 200 else None


def test_decrypt_note(note_id: int, user_id: int):
    """Test decrypting a note."""
    print("\n" + "="*60)
    print("TEST: Decrypt Note")
    print("="*60)
    
    url = f"{BASE_URL}/notes/decrypt"
    data = {
        "note_id": note_id,
        "user_id": user_id
    }
    
    response = requests.post(url, json=data)
    print(f"Status Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    return response.json() if response.status_code == 200 else None


def main():
    """Run all tests."""
    print("\n" + "="*60)
    print("API TEST SUITE")
    print("="*60)
    print("\nMake sure the server is running: python main.py")
    print("Press Enter to continue...")
    input()
    
    try:
        # Test 1: Register user
        user = test_register_user()
        if not user:
            print("\nRegistration failed. User might already exist. Trying login...")
            login_result = test_login("testuser", "SecurePass123!")
            if login_result:
                user = login_result
            else:
                print("Cannot proceed without user. Exiting.")
                return
        
        user_id = user["id"]
        username = user["username"]
        
        # Test 2: Login
        test_login(username, "SecurePass123!")
        
        # Test 3: Create note with simple content
        note1 = test_create_note(
            user_id=user_id,
            content="This is a simple test note.",
            encryption_type="aes"
        )
        
        # Test 4: Create note with special characters (properly escaped in JSON)
        note2 = test_create_note(
            user_id=user_id,
            content="Note with special chars: !@#$%^&*() and numbers 12345",
            encryption_type="aes"
        )
        
        # Test 5: Create note with newlines (will be properly escaped by requests library)
        note3 = test_create_note(
            user_id=user_id,
            content="Line 1\nLine 2\nLine 3",
            encryption_type="aes"
        )
        
        # Test 6: Get all notes
        notes = test_get_notes(user_id)
        
        # Test 7: Decrypt a note
        if notes and len(notes) > 0:
            note_id = notes[0]["id"]
            test_decrypt_note(note_id, user_id)
        
        print("\n" + "="*60)
        print("ALL TESTS COMPLETED")
        print("="*60)
        
    except requests.exceptions.ConnectionError:
        print("\nERROR: Cannot connect to server.")
        print("Make sure the server is running: python main.py")
    except Exception as e:
        print(f"\nERROR: {e}")


if __name__ == "__main__":
    main()

