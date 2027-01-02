# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

FlowForge backend — a FastAPI + SQLModel service providing authentication and (planned) AI-powered document analysis (RAG over uploaded PDFs/DOCX using LangChain + MistralAI).

**Current State:** The project is currently in a "revamp" phase (`chore/revamp` branch). The core authentication system (JWT, login/refresh, User/PasswordHistory models) is established. AI/RAG features are configured but not yet implemented.

## Commands

```bash
uv sync                        # Install/update dependencies from uv.lock
uv run fastapi dev             # Development server (hot reload, /docs enabled)
uv run fastapi run             # Production server
pytest                         # Run all tests
pytest tests/test_x.py::test_y # Run a specific test
```

## Architecture

The project follows a layered architecture where modules are imported as top-level packages (no `src/` directory).

### Layers
- **`config/`**: Bootstrap logic. Contains `settings.py` (Pydantic), `database.py` (SQLAlchemy/SQLModel engine), `routes.py` (central router registration), and `cors.py`.
- **`controllers/`**: API endpoints. Use plain `APIRouter` instances. Note: `health_check.py` uses `fastapi_utils.cbv` (Class Based Views) while others use standard functions.
- **`services/`**: Business logic layer. **Convention:** Uses module-level functions that open their own sessions using `with Session(db.get_engine())`. Do not use the global `Depends(db.get_session)` here.
- **`models/`**: SQLModel table definitions.
- **`schemas/`**: Pydantic request/response models.
- **`constants/`**: Pathnames and consistent response messages.
- **`utils/`**: Helper functions for JWT handling, session expiration, and encryption.

### Key Patterns
- **Route Registration**: All routers are registered in `config/routes.py`. When adding a new controller, import its router and register it here.
- **Database**: `DBConn` in `config/database.py` manages the engine. `SQLModel.metadata.create_all()` is used for schema creation.
- **Logging**: Uses `loguru` (`from loguru import logger`). Logs currently go to stderr.

## Auth Flow

- **Issue**: `controllers/auth.py:user_login` issues JWT pairs.
- **Storage**: Access and Refresh tokens are stored in **HttpOnly cookies** scoped to `/token`.
- **Refresh**: `POST /token/refresh` takes the `refresh_token` in the **request body** (not a cookie).
- **Guard**: `services/auth.get_current_user` is available as a `Depends` helper, but route guards are not yet globally wired.

## Environment & Gotchas

- **`DEV_MODE`**: Typed as `str` but evaluated as a boolean in `main.py`. Any non-empty string (including `"false"`) enables docs.
- **`ALLOWED_ORIGINS`**: Parsed as a JSON-ish list literal in `.env`, not a comma-separated string.
- **`PASSWORD_ALGORITHM`**: Set to `"HS256"`; this is the **JWT signing algorithm**, not the password hashing algorithm (which uses `pwdlib` / Argon2).
- **`FERNET_KEY`**: Defaults to a new key per process. Must be set in `.env` for persistent encryption (though not currently used).
- **Dependencies**: `kubernetes` and `onnxruntime` are pinned to `sys_platform == 'never'` to keep the lockfile light.

## History & Context

The pre-revamp implementation (including old `repositories/` layer and AI services) is preserved in git history.
- Reference point: `2f96417`
- Key files to check for history: `services/ai.py`, `controllers/ai.py`, `utils/document_loader.py`.
