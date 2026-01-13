# Secure Web Application Prototype

Prototyp aplikacji internetowej z implementacją mechanizmów kryptograficznych dla pracy dyplomowej inżynierskiej.

**Sekcja:** 6.2 Studium przypadku: Implementacja zabezpieczeń na przykładowej stronie internetowej

## Opis

Aplikacja demonstruje implementację podstawowych mechanizmów bezpieczeństwa kryptograficznego:
- Hashowanie haseł użytkowników (SHA-256 i MD5 dla porównania)
- Szyfrowanie danych użytkownika (AES i RSA)
- Bezpieczne przechowywanie danych w bazie SQLite

## Technologie

- **Backend:** FastAPI (Python)
- **Serwer ASGI:** Uvicorn
- **Baza danych:** SQLite
- **Kryptografia:** pycryptodome (AES, RSA), hashlib (SHA-256, MD5)
- **Walidacja:** Pydantic

## Struktura projektu

```
.
├── main.py                 # Aplikacja FastAPI z endpointami
├── database.py             # Operacje na bazie danych SQLite
├── schemas.py              # Modele Pydantic dla walidacji
├── crypto_hash.py          # Funkcje hashowania haseł (SHA-256, MD5)
├── crypto_encrypt.py       # Funkcje szyfrowania danych (AES, RSA)
├── requirements.txt        # Zależności projektu
├── tests/
│   └── benchmark.py        # Skrypty benchmarkowe
└── README.md               # Dokumentacja
```

## Instalacja

1. Zainstaluj zależności:
```bash
pip install -r requirements.txt
```

2. Uruchom aplikację:
```bash
python main.py
```

Lub używając uvicorn bezpośrednio:
```bash
uvicorn main:app --reload
```

Aplikacja będzie dostępna pod adresem: `http://localhost:8000`

## Dokumentacja API

Po uruchomieniu aplikacji, dokumentacja Swagger UI jest dostępna pod adresem:
- **Swagger UI:** http://localhost:8000/docs
- **ReDoc:** http://localhost:8000/redoc

## Endpointy API

### 1. Rejestracja użytkownika
```
POST /register
Body: {
    "username": "string",
    "password": "string",
    "hash_type": "sha256" | "md5"
}
```

### 2. Logowanie
```
POST /login
Body: {
    "username": "string",
    "password": "string"
}
```

### 3. Utworzenie zaszyfrowanej notatki
```
POST /notes
Body: {
    "user_id": int,
    "content": "string",
    "encryption_type": "aes" | "rsa"
}
```

### 4. Pobranie listy notatek użytkownika
```
GET /notes?user_id={id}
```

### 5. Odszyfrowanie notatki
```
POST /notes/decrypt
Body: {
    "note_id": int,
    "user_id": int
}
```

## Mechanizmy kryptograficzne

### Hashowanie haseł

#### SHA-256 (Rekomendowane)
- Algorytm kryptograficznie bezpieczny
- Odporny na ataki kolizyjne
- Produkuje 256-bitowy hash
- Używany jako domyślny algorytm

#### MD5 (Tylko do porównania)
- **UWAGA:** MD5 jest kryptograficznie złamany
- Zawarty tylko dla celów akademickich (porównanie wydajności)
- **NIE używać w systemach produkcyjnych**

### Szyfrowanie danych

#### AES-256 (Rekomendowane)
- Szyfrowanie symetryczne
- Szybkie i wydajne
- Odpowiednie do szyfrowania dużych ilości danych
- Tryb EAX zapewnia uwierzytelnione szyfrowanie
- Używany jako domyślny algorytm

#### RSA-2048 (Do porównania)
- Szyfrowanie asymetryczne
- Wolniejsze niż AES
- Typowo używane do szyfrowania kluczy lub małych danych
- Ograniczenie: maksymalnie ~245 bajtów dla klucza 2048-bitowego
- Zawarty dla celów akademickich (porównanie wydajności)

## Benchmarki wydajności

Uruchom skrypt benchmarkowy, aby zmierzyć wydajność operacji kryptograficznych:

```bash
python tests/benchmark.py
```

Skrypt mierzy:
- Czas hashowania haseł (SHA-256 vs MD5)
- Czas szyfrowania/deszyfrowania danych (AES vs RSA)

Wyniki są zapisywane do pliku `benchmark_results.txt` i mogą być użyte do generowania wykresów w matplotlib.

## Bezpieczeństwo

### Zaimplementowane zabezpieczenia:
- ✅ Hasła nigdy nie są przechowywane w postaci jawnej
- ✅ Wszystkie zapytania SQL używają parametrów (ochrona przed SQL Injection)
- ✅ Dane użytkownika są szyfrowane przed zapisem do bazy
- ✅ Walidacja danych wejściowych przez Pydantic

### Uwagi dla systemów produkcyjnych:
- ⚠️ W produkcji użyj bcrypt, scrypt lub Argon2 z solą do hashowania haseł
- ⚠️ Zaimplementuj właściwą autentykację (np. JWT tokens)
- ⚠️ Użyj systemu zarządzania kluczami (KMS) zamiast plików
- ⚠️ Dodaj HTTPS/TLS dla komunikacji
- ⚠️ Zaimplementuj rate limiting i ochronę przed atakami brute-force

## Baza danych

Aplikacja automatycznie tworzy plik `secure_app.db` (SQLite) przy pierwszym uruchomieniu.

### Tabele:

**users:**
- `id` (INTEGER PRIMARY KEY)
- `username` (TEXT UNIQUE)
- `password_hash` (TEXT)
- `hash_type` (TEXT)
- `created_at` (TIMESTAMP)

**notes:**
- `id` (INTEGER PRIMARY KEY)
- `user_id` (INTEGER, FOREIGN KEY)
- `encrypted_content` (TEXT)
- `encryption_type` (TEXT)
- `created_at` (TIMESTAMP)

## Pliki kluczy kryptograficznych

Aplikacja automatycznie generuje i zapisuje klucze kryptograficzne w plikach:
- `aes_key.bin` - klucz AES-256
- `rsa_private_key.pem` - klucz prywatny RSA
- `rsa_public_key.pem` - klucz publiczny RSA

**UWAGA:** W systemach produkcyjnych klucze powinny być zarządzane przez dedykowany system (KMS).

## Rozwiązywanie problemów

### Błąd 422: Invalid JSON format

Jeśli otrzymujesz błąd "Invalid control character" lub "Invalid JSON format", oznacza to, że JSON zawiera nieprawidłowe znaki kontrolne (np. rzeczywiste przełamania linii).

**Rozwiązanie:**
- Używaj `\n` zamiast rzeczywistych przełamań linii w JSON
- W Swagger UI wpisz `\n` (backslash + n), nie naciskaj Enter
- Zobacz plik `JSON_EXAMPLES.md` dla przykładów poprawnie sformatowanego JSON

**Przykład poprawnego JSON z nowymi liniami:**
```json
{
  "user_id": 1,
  "content": "Linia 1\nLinia 2\nLinia 3",
  "encryption_type": "aes"
}
```

## Przykład użycia

### 1. Rejestracja użytkownika
```bash
curl -X POST "http://localhost:8000/register" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser",
    "password": "SecurePass123!",
    "hash_type": "sha256"
  }'
```

### 2. Logowanie
```bash
curl -X POST "http://localhost:8000/login" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser",
    "password": "SecurePass123!"
  }'
```

### 3. Utworzenie zaszyfrowanej notatki
```bash
curl -X POST "http://localhost:8000/notes" \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": 1,
    "content": "To jest moja prywatna notatka",
    "encryption_type": "aes"
  }'
```

### 4. Pobranie notatek
```bash
curl "http://localhost:8000/notes?user_id=1"
```

### 5. Odszyfrowanie notatki
```bash
curl -X POST "http://localhost:8000/notes/decrypt" \
  -H "Content-Type: application/json" \
  -d '{
    "note_id": 1,
    "user_id": 1
  }'
```

## Cel akademicki

Ten projekt jest prototypem stworzonym dla pracy dyplomowej inżynierskiej. Demonstruje implementację podstawowych mechanizmów kryptograficznych i nie jest przeznaczony do użycia w systemach produkcyjnych bez dodatkowych zabezpieczeń.

## Autor

Projekt stworzony w ramach pracy dyplomowej inżynierskiej Kopka Yurii

## Licencja

Projekt akademicki - do użytku edukacyjnego.

