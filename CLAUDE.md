# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

FlowForge backend — a FastAPI + PostgreSQL service providing authentication and (planned) AI-powered document analysis (RAG over uploaded PDFs/DOCX using LangChain + MistralAI).

**Current state:** the repo is on the `chore/revamp` branch, rebuilt from scratch after a full cleanup (`0993a32`). What exists today: health check, JWT login/refresh auth, and the `User`/`PasswordHistory`/`UserProfile` models. Schemas for AI/RAG features (`mistral_*`, `chroma_persist_directory`, LangChain deps) and password-recovery pathnames (`constants/pathname.py`) are configured but not implemented yet. The pre-revamp implementation — including AI services/controllers, a `JWTBearer` auth guard, document loaders, and a `repositories/` layer — is intact in git history (see below).

## Commands

```bash
uv sync                        # install/update deps from uv.lock
uv run fastapi dev             # dev server (reload, /docs enabled)
uv run fastapi run             # production server

pytest                         # all tests (no tests/ directory exists yet)
pytest tests/test_x.py::test_y # single test
```

The `fastapi` CLI resolves the app as `main:app` from the repo root, so `main.py` must stay at the top level. There is no linter or formatter configured.

## Environment

`pydantic_settings.BaseSettings` reads `.env` at import time in `config/settings.py` (`extra="ignore"`, so unknown keys are tolerated). Copy `.env.template` → `.env`.

Gotchas that are easy to trip over:

- `DEV_MODE: str` is typed as a string but used as a boolean in `main.py` (`if settings.DEV_MODE`). Any non-empty value — including `"false"` — enables the docs/openapi endpoints. Docs 404ing in a deployment is expected, not a bug.
- `FERNET_KEY` defaults to `Fernet.generate_key()` **per process**, so anything encrypted with it is unrecoverable after a restart. It must be set in `.env` to be stable. (Note: nothing currently uses Fernet — it's carried over from the pre-revamp code.)
- `ALLOWED_ORIGINS: list[str]` is parsed from a JSON-ish list literal in `.env` (see `.env.template`), not a comma-separated string.
- `PASSWORD_ALGORITHM` is `"HS256"` — it's the JWT signing algorithm, not a password-hash algorithm (passwords use pwdlib/Argon2).
- `[tool.uv] override-dependencies` pins `kubernetes` and `onnxruntime` to `sys_platform == 'never'` to keep heavy optional deps out of the lockfile. Don't remove these.

## Architecture

Top-level package layout — because `[tool.uv] package = false`, there is no `src/` package; everything imports as top-level modules (`from config.settings import settings`). The stale `[project.scripts] flow-forge-be = "flow_forge_be:main"` entry does not correspond to any module and is unused.

### Layers

| Layer | Role |
| --- | --- |
| `config/` | App bootstrap: settings singleton, DB engine, CORS, route registration |
| `controllers/` | API endpoints on plain `APIRouter`s (`fastapi_utils.cbv` is available and used by `health_check.py`, but `auth.py` uses plain functions) |
| `services/` | Business logic; current auth service uses **module-level functions**, not classes, and opens its own DB sessions |
| `models/` | SQLModel tables |
| `schemas/` | Pydantic request/response models |
| `constants/` | Pathnames and shared error message strings (`response_message.py`) so responses stay consistent |
| `utils/` | JWT sign/decode/refresh, token expiry, session constants |

Note: the pre-revamp code had a dedicated `repositories/` layer for SQLModel queries; the current revamp inlines queries into services instead. If rebuilding AI features, follow whichever convention the surrounding current code uses.

### Bootstrap

`main.py` builds the `FastAPI` instance; `config/routes.py:register_routes(app)` registers all routers centrally through one `APIRouter`. When adding a controller, import its `router` in `config/routes.py` — routes are not auto-discovered.

`dependencies=[Depends(db.get_session)]` on the `FastAPI` app registers a DB session **globally** (so every request gets one and controllers can receive it via `Depends`), yet the current services ignore it and open their own `with Session(db.get_engine())` blocks — follow the service convention, not the global dependency. Also note `DBConn.get_session()` never closes the session it creates.

`docs_url`, `redoc_url`, and `openapi_url` are all `None` unless `DEV_MODE` is set.

### Auth flow

JWT access (30 min) + refresh (24 h) token pairs issued by `utils/jwt_handler.py` (`sign_jwt`/`refresh_jwt`), delivered in HttpOnly cookies scoped to `path="/token"`. Expiry lives in `utils/session_handler.py:get_expiration_session("access"|"refresh")`; login is `controllers/auth.py:user_login` → `services/auth.authenticate_user` (pwdlib Argon2 verify, updates `User.session_id`); refresh is `POST /refresh/` (`REFRESH_TOKEN_PATH`) taking the refresh token in the **request body** (`RefreshTokenSchema`), not a cookie.

There is currently **no route-guard dependency** (no `JWTBearer`-style HTTPBearer security class); `services/auth.get_current_user` exists as a bearer-token `Depends` helper but nothing wires it to routes yet. Rebuilding that guard is likely the next auth task.

`origin_blocker` in `config/cors.py` is a second, stricter middleware that 403s requests whose base URL isn't in `ALLOWED_ORIGINS` — it compares `request.base_url` (which includes scheme/host/path, not just origin) against `ALLOWED_ORIGINS`, and it is **not** registered in `main.py`. Don't wire it up without fixing that comparison first.

**Alembic is a dependency but the migration setup was deleted** (`alembic.ini`, `migrations/`). Schema is currently created only by `DBConn.initialize()`/`create_all()`. If migrations are needed, the old `migrations/env.py` is recoverable from git.

## Recovering the pre-revamp implementation

The full previous codebase (including the old 166-line `CLAUDE.md`) is intact in git history:

```bash
git show 2f96417:services/ai.py        # ref before the cleanup commit
git show 2f96417 --stat                # file list of that tree
```

Useful starting points: `services/ai.py`, `controllers/ai.py`, `repositories/user.py`, `utils/auth_bearer.py`, `utils/document_loader.py`.

## Logging

`loguru` throughout, imported as `from loguru import logger`. `LOG_PATH` configures log output (the previous custom writer used `logs/{YYMM}/{YYMMDD}/{filename}`); nothing currently installs a file sink — logs go to stderr.