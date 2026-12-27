# FlowForge BE - Project Constitution

## Project Overview

**FlowForge BE** is a FastAPI-based Python backend for the FlowForge platform. It provides:

- JWT-based authentication (access + refresh tokens)
- User management (CRUD operations)
- AI-powered document analysis using MistralAI API for PDF/DOC file processing

**Primary Purpose**: Extract information from PDF or DOC files via MistralAI API and return analysis results.

---

## Architecture

The project follows a strict **Controller-Service-Repository** layered architecture:

```
┌─────────────────────────────────────────────────────────────┐
│                    Controller Layer                          │
│  (API Endpoints using fastapi_utils.cbv class-based view)   │
├─────────────────────────────────────────────────────────────┤
│                        Service Layer                         │
│  (Business logic: AIService, UserService)                   │
├─────────────────────────────────────────────────────────────┤
│                     Repository Layer                         │
│  (Data access: database operations, vector stores)          │
├─────────────────────────────────────────────────────────────┤
│                        Model Layer                           │
│  (SQLModel schemas for User, PasswordHistory, etc.)         │
├─────────────────────────────────────────────────────────────┤
│                        Schema Layer                          │
│  (Pydantic validation for requests/responses)               │
└─────────────────────────────────────────────────────────────┘
```

---

## Folder Structure Rules

**DO NOT CHANGE** the existing folder structure. All new code must adhere to this layout:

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
├── specs/                       # Project specifications (DO NOT REORGANIZE)
├── constants/
│   ├── auth.py                 # Token expiration constants
│   ├── pathname.py             # API path constants
│   └── response_message.py     # Error message constants
└── tests/                       # Test files
```

### Addition Rules

1. **Controllers** go in `controllers/`
2. **Services** go in `services/`
3. **Repository implementations** go in `repositories/`
4. **Database models** go in `models/`
5. **Pydantic schemas** go in `schemas/`
6. **Utility functions** go in `utils/`
7. **Configuration** stays in `config/`
8. **New constants** add to `constants/`

**NEVER** create files outside these directories.

---

## Package Management Rules

### **CRITICAL: DO NOT MODIFY PACKAGE VERSIONS**

**You are AUTHORIZED TO:**

- Install new packages (when dependencies are missing)
- Remove unused packages
- Pin specific versions when adding new dependencies

**You are PROHIBITED FROM:**

- **UPDATING** existing packages in `uv.lock`
- **DOWNGRADING** packages
- **AUTOMATICALLY** changing versions of already-installed packages
- Running `uv lock` or modifying `uv.lock` without explicit user approval
- Running `pip install --upgrade` or `uv sync --upgrade`

### When You Need to Change a Package

1. **ALWAYS ASK THE USER FIRST** before making any version changes
2. Explain **why** the change is needed
3. Show the **current version** and **proposed version**
4. Wait for explicit approval
5. Document the change rationale

### When Installing New Packages

1. Explain the purpose of the new package
2. Show the dependency tree impact
3. Install it via `uv add <package-name>` (not uv lock or pip)
4. Update `uv.lock` only through `uv sync` (after user approval of dependencies)

---

## Authentication Flow

The authentication system uses **JWT with separate access and refresh tokens**:

```
1. User submits credentials → POST /token/
2. auth_handler.py:authenticate_user() validates credentials
3. jwt_handler.py:sign_jwt() generates token pair
   - Access token: 30 minute expiry
   - Refresh token: 24 hour expiry
4. Tokens stored in HttpOnly, Secure cookies
5. Protected routes require JWTBearer() dependency
6. Refresh tokens renewed via POST /token/refresh/
```

**NEVER** bypass this flow. All protected endpoints must use `JWTBearer()`.

---

## Document Analysis Pipeline

The AI service implements **RAG (Retrieval-Augmented Generation)**:

```
1. Controller receives file upload + question
2. document_loader.py extracts text from PDF/DOCX/DOC
3. Text split into chunks (500 chars, 50 overlap)
4. Chroma vector store created with MistralAI embeddings
5. retrieve_relevant_documents() performs similarity search
6. Context + question passed to MistralAI LLM prompt
7. Vector store deleted after response (prevents accumulation)
```

**NEVER** skip the cleanup step (deleting vector store after use).

---

## Security Rules

### Passwords

- **ALWAYS** use `pwdlib` with Argon2 algorithm
- **NEVER** store plaintext passwords
- **NEVER** use weak hashing (MD5, SHA1, etc.)

### JWT Tokens

- Use **HS256** algorithm only
- Access tokens: **30 minutes** expiry (do not change without review)
- Refresh tokens: **24 hours** expiry (do not change without review)
- Store tokens in **HttpOnly, Secure** cookies

### File Uploads

- Validate file types (PDF, DOC, DOCX only)
- Validate file sizes before processing
- Sanitize all user inputs before database operations

---

## Database Rules

- PostgreSQL connection via `DBConn` class in `config/database.py`
- Database session managed via `Session(db.get_session())` in services
- **ALWAYS** use try/except with rollback on database errors
- **NEVER** commit transactions without error handling
- Use SQLModel for all ORM operations
- Follow existing naming conventions for table/column names

---

## Logging Rules

- Use `loguru` for application logging
- Use `utils/custom_logging.py` for all logging operations
- Logs follow format: `logs/{YYMM}/{YYMMDD}/{filename}`
- **NEVER** log sensitive data (passwords, tokens, PII)
- Use appropriate log levels (DEBUG, INFO, WARNING, ERROR)

---

## Error Handling Rules

- Use `HTTPException` with appropriate status codes
- Use constants from `constants/response_message.py` for error messages
- **NEVER** return raw Python exceptions to clients
- Wrap database operations in try/except with rollback
- Validate all inputs and return meaningful error messages

---

## Testing Rules

- Use `pytest` for all tests
- Tests follow pattern: `tests/test_<module>.py`
- Each feature should have corresponding tests
- Run tests before deploying changes: `pytest`
- Mock external services (MistralAI, Redis) in tests
- Include test coverage for:
  - Authentication flows
  - Document processing
  - Error handling
  - Database operations

---

## Code Style Rules

- Follow PEP 8 conventions
- Use type hints for all functions
- Add docstrings to public functions and classes
- Use f-strings for string formatting
- Keep functions small and focused (max 50 lines)
- Extract complex logic into helper functions
- Use context managers for file/db operations

---

## Deployment Rules

- **Development**: `uv run fastapi dev`
- **Production**: `uv run fastapi run`
- **Migrations**: `uv run alembic upgrade head`
- **New migration**: `uv run alembic revision --autogenerate -m "description"`
- **8th Deployment** workflow (check `.git` tags/commits)

---

## Environment Variables

Settings loaded via `pydantic_settings.BaseSettings`:

| Variable            | Purpose                                     |
| ------------------- | ------------------------------------------- |
| `DB_CONNECT_STRING` | PostgreSQL connection                       |
| `SECRET_KEY`        | JWT signing key                             |
| `MISTRAL_KEY`       | MistralAI API key                           |
| `REDIS_URL`         | Redis connection (if using session handler) |
| `DEV_MODE`          | Development mode flag                       |

**NEVER** commit `.env` files. Always use `.env.template` as reference.

---

## Review Checklist

Before submitting any changes, verify:

- [ ] Follows folder structure rules
- [ ] No package versions were changed without approval
- [ ] Error handling with try/except and rollback
- [ ] Input validation and sanitization
- [ ] Security best practices (no hardcoded secrets)
- [ ] Proper logging (no sensitive data)
- [ ] Type hints and docstrings
- [ ] Tests written for new functionality
- [ ] No sensitive data in logs

---

## Emergency Procedures

If you encounter a situation that requires:

### Breaking Package Rules

1. Pause and explain the situation
2. Show why the current approach won't work
3. Propose alternatives
4. Get explicit user approval
5. Document the decision and rationale

### Security Vulnerability

1. Assess the severity
2. Determine if it can be patched without breaking changes
3. If critical, get immediate approval to proceed
4. Document the fix for post-incident review

### Database Migration Issue

1. **NEVER** run migrations without testing
2. Create backup of existing data
3. Test on development environment first
4. Get approval before production deployment

---

## Final Rule

**WHEN IN DOUBT, ASK THE USER.**

This constitution exists to prevent accidental changes and ensure consistency. If you're unsure about:

- Whether to make a change
- Which approach to take
- How something works

**Ask before proceeding.**

---

_This constitution was established to maintain project integrity and prevent unauthorized modifications._
