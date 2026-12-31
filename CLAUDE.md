# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

FlowForge backend is a FastAPI-based Python backend for the FlowForge platform. It provides authentication, user management, and AI-powered document analysis services.

## Project Structure

```
flow-forge-be/
├── main.py                      # Application entry point
├── auth/
│   └── auth.py                 # JWT bearer token dependency
├── config/
│   ├── settings.py             # Environment configuration (Pydantic Settings)
│   ├── database.py             # PostgreSQL database connection with SQLModel
│   └── routes.py               # Route registration
├── controllers/
│   ├── ai.py                   # Document analysis endpoint
│   ├── health_check.py         # Health check endpoint
│   └── user.py                 # User CRUD endpoints
├── services/
│   ├── ai.py                   # AI document analysis service
│   └── user.py                 # User service layer
├── utils/
│   ├── auth_handler.py         # Authentication logic
│   ├── jwt_handler.py          # JWT token generation/verification
│   ├── password_handler.py     # Password hashing with pwdlib
│   ├── document_loader.py      # PDF/DOCX document text extraction
│   └── custom_logging.py       # Custom log file writer
├── models/
│   └── user.py                 # SQLModel User, PasswordHistory, UserProfile
├── repositories/
│   ├── ai.py                   # AI vector store operations
│   └── user.py                 # User database operations
├── schemas/
│   ├── auth_schema.py          # Login/refresh token schemas
│   ├── create_user_schema.py   # User creation schema
│   └── document_schema.py      # Document analysis response
└── constants/
    ├── auth.py                 # Token expiration constants
    ├── pathname.py             # API path constants
    └── response_message.py     # Error message constants
```

## Key Architecture Patterns

### 1. Controller-Service-Repository Pattern

The project follows a layered architecture:
- **Controllers** define API endpoints using `fastapi_utils.cbv` class-based view pattern
- **Services** contain business logic (e.g., `AIService`, `UserService`)
- **Repositories** handle data access operations
- **Models** define database schema using SQLModel
- **Schemas** use Pydantic for request/response validation

### 2. Authentication Flow

Authentication uses JWT with separate access and refresh tokens:
1. User logs in via POST `/token/`
2. `auth_handler.py:authenticate_user()` validates credentials
3. `jwt_handler.py:sign_jwt()` generates token pair (access: 30min, refresh: 24h)
4. Tokens stored in HttpOnly cookies
5. Protected routes use `JWTBearer()` dependency from `auth_bearer.py`
6. Refresh tokens renewed via POST `/token/refresh/`

### 3. Document Analysis Pipeline

The AI service implements RAG (Retrieval-Augmented Generation):
1. Controller receives file upload + question
2. `document_loader.py` extracts text from PDF/DOCX/DOC
3. Text split into chunks (500 chars, 50 overlap)
4. Chroma vector store created with MistralAI embeddings
5. `retrieve_relevant_documents()` performs similarity search
6. Context + question passed to MistralAI LLM prompt
7. Vector store deleted after response to prevent accumulation

### 4. Database Configuration

- PostgreSQL connection via `DBConn` class in `config/database.py`
- Database session managed via `Session(db.get_session())` in services
- Migrations managed with Alembic
- SQLModel used for ORM with Pydantic validation

### 5. Environment Configuration

Settings loaded via `pydantic_settings.BaseSettings`:
- Read from `.env` file
- Supports extra fields (ignored)
- Key settings: `DB_CONNECT_STRING`, `SECRET_KEY`, `MISTRAL_KEY`, `REDIS_URL`, `DEV_MODE`

## Common Development Tasks

### Running the application

```bash
# Development mode
uv run fastapi dev

# Production mode  
uv run fastapi run
```

### Running tests

```bash
# Run all tests
pytest

# Run specific test file
pytest tests/test_*.py

# Run specific test function
pytest tests/test_example.py::TestClass::test_function
```

### Database operations

```bash
# Apply migrations
uv run alembic upgrade head

# Create new migration
uv run alembic revision --autogenerate -m "description"
```

### Environment setup

1. Copy `.env.template` to `.env`
2. Fill required environment variables
3. Ensure PostgreSQL is accessible at configured host
4. Ensure Redis is available if using session handler

## Important Files to Read First

- `main.py` - Application setup and middleware
- `config/settings.py` - All environment configuration
- `config/database.py` - Database connection management
- `utils/auth_handler.py` - User authentication logic
- `utils/jwt_handler.py` - Token generation/refresh logic
- `services/ai.py` - Document analysis implementation
- `utils/document_loader.py` - File parsing logic
- `models/user.py` - Database schema

## Security Considerations

- Passwords hashed with `pwdlib` (Argon2 recommended)
- JWT with HS256 algorithm
- Access tokens: 30 minute expiry
- Refresh tokens: 24 hour expiry
- HttpOnly, Secure cookies for token transport
- Rate limiting configured (commented out in controllers)

## Logging

- Uses `loguru` for application logging
- Custom logging writes to `logs/{YYMM}/{YYMMDD}/{filename}` format
- Check `utils/custom_logging.py` for log function usage

## Error Handling

- HTTPException with status codes for API errors
- Constants in `constants/response_message.py` for consistency
- Try/except blocks in services with rollback on database errors
