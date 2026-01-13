# JSON Request Examples

This file contains correctly formatted JSON examples for all API endpoints.

## Common JSON Formatting Issues

**Problem:** The error "Invalid control character" occurs when JSON contains unescaped newlines or other control characters.

**Solution:** Always escape special characters:
- Newlines: Use `\n` instead of actual line breaks
- Quotes: Use `\"` instead of `"`
- Backslashes: Use `\\` instead of `\`

## Correct JSON Examples

### 1. Register User

```json
{
  "username": "testuser",
  "password": "SecurePass123!",
  "hash_type": "sha256"
}
```

### 2. Login

```json
{
  "username": "testuser",
  "password": "SecurePass123!"
}
```

### 3. Create Note (Simple Text)

```json
{
  "user_id": 1,
  "content": "This is a simple note.",
  "encryption_type": "aes"
}
```

### 4. Create Note (With Special Characters)

```json
{
  "user_id": 1,
  "content": "Note with special chars: !@#$%^&*() and numbers 12345",
  "encryption_type": "aes"
}
```

### 5. Create Note (With Newlines - CORRECT)

```json
{
  "user_id": 1,
  "content": "Line 1\nLine 2\nLine 3",
  "encryption_type": "aes"
}
```

**❌ WRONG - Don't do this:**
```json
{
  "user_id": 1,
  "content": "Line 1
Line 2
Line 3",
  "encryption_type": "aes"
}
```

### 6. Create Note (Multi-line Content - CORRECT)

For longer multi-line content, use `\n`:

```json
{
  "user_id": 1,
  "content": "First paragraph.\n\nSecond paragraph with more text.\n\nThird paragraph.",
  "encryption_type": "aes"
}
```

### 7. Get Notes (Query Parameter)

```
GET /notes?user_id=1
```

### 8. Decrypt Note

```json
{
  "note_id": 1,
  "user_id": 1
}
```

## Using Swagger UI

When using Swagger UI at `http://localhost:8000/docs`:

1. Click on an endpoint (e.g., POST /notes)
2. Click "Try it out"
3. In the request body, use the examples above
4. **Important:** If you want newlines in content, type `\n` (backslash + n), not actual line breaks

## Using curl

### Correct curl command:

```bash
curl -X POST "http://localhost:8000/notes" \
  -H "Content-Type: application/json" \
  -d '{"user_id": 1, "content": "Line 1\nLine 2", "encryption_type": "aes"}'
```

### With a file (recommended for complex JSON):

Create `note.json`:
```json
{
  "user_id": 1,
  "content": "Line 1\nLine 2\nLine 3",
  "encryption_type": "aes"
}
```

Then:
```bash
curl -X POST "http://localhost:8000/notes" \
  -H "Content-Type: application/json" \
  -d @note.json
```

## Using Python requests

```python
import requests

# Simple note
response = requests.post("http://localhost:8000/notes", json={
    "user_id": 1,
    "content": "Line 1\nLine 2",  # \n is automatically handled
    "encryption_type": "aes"
})

# The requests library automatically escapes special characters
```

## Testing

Use the provided test script:
```bash
python test_api.py
```

This script demonstrates all correct JSON formats and handles escaping automatically.

