# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

FlowForge backend — a FastAPI + PostgreSQL service providing authentication, user management, and AI-powered document analysis (RAG over uploaded PDFs/DOCX using LangChain + MistralAI).

**Current state:** the repo is on the `chore/revamp` branch, where the entire previous implementation was deleted (`0993a32 chore: cleanup`) and only the bootstrap layer survives: `main.py` plus `config/`. The app currently starts with no routes. See "Recovering the pre-revamp implementation" below.

## Commands

```bash
uv sync                        # install/update deps from uv.lock
uv run fastapi dev             # dev server (reload, /docs enabled)
uv run fastapi run             # production server

pytest                         # all tests (no tests/ directory exists yet)
pytest tests/test_x.py::test_y # single test
```

The `fastapi` CLI resolves the app as `main:app` from the repo root, so `main.py` must stay at the top level.

## Environment

`pydantic_settings.BaseSettings` reads `.env` at import time in `config/settings.py` (`extra="ignore"`, so unknown keys are tolerated). Copy `.env.template` → `.env`.

Gotchas that are easy to trip over:

- `DEV_MODE: str` is typed as a string but used as a boolean in `main.py` (`if settings.DEV_MODE`). Any non-empty value — including `"false"` — enables the docs/openapi endpoints.
- `FERNET_KEY` defaults to `Fernet.generate_key()` **per process**, so anything encrypted with it is unrecoverable after a restart. It must be set in `.env` to be stable.
- `ALLOWED_ORIGINS: list[str]` is parsed from a JSON-ish list literal in `.env` (see `.env.template`), not a comma-separated string.
- `[tool.uv] override-dependencies` pins `kubernetes` and `onnxruntime` to `sys_platform == 'never'` to keep heavy optional deps out of the lockfile. Don't remove these.

## Architecture

Top-level package layout — because `[tool.uv] package = false`, there is no `src/` package; everything imports as top-level modules (`from config.settings import settings`). The stale `[project.scripts] flow-forge-be = "flow_forge_be:main"` entry does not correspond to any module and is unused.

`config/` is the only populated layer today:

- `settings.py` — module-level `settings` singleton imported everywhere; the single source of env config.
- `database.py` — `DBConn` class exposing a lazily-created SQLAlchemy `Engine` and a module-level `db` singleton. `get_session()` yields a `Session` bound to that engine; `initialize()` calls `SQLModel.metadata.create_all()`.
- `cors.py` — `setup_cors(app)` adds `CORSMiddleware`; `origin_blocker(app)` is a second, stricter middleware that 403s requests whose base URL isn't in `ALLOWED_ORIGINS`.

`main.py` builds the `FastAPI` instance. Two things worth knowing:

- `dependencies=[Depends(db.get_session)]` registers the DB session **globally**, so every request gets a session and controllers/services receive it rather than opening their own. Note `DBConn.get_session()` never closes the session it creates.
- `docs_url`, `redoc_url`, and `openapi_url` are all `None` unless `DEV_MODE` is set — API docs 404ing in a deployment is expected, not a bug.

### Layering used by the previous implementation

Restoring or rebuilding features should follow the same layering, since the rest of the design (schemas, constants, auth) was built around it:

| Layer | Role |
| --- | --- |
| `controllers/` | API endpoints, written as class-based views via `fastapi_utils.cbv.cbv(router)`; validate input, delegate to a service, close the upload file in `finally` |
| `services/` | Business logic as plain classes (`AIService`, `UserService`); instantiate repositories, raise `HTTPException` with `starlette.status` codes |
| `repositories/` | All SQLModel queries; take `Session` as an argument, `rollback()` before re-raising on `IntegrityError`/`NoResultFound` |
| `models/` | SQLModel tables |
| `schemas/` | Pydantic request/response models (`response_model=` on routes) |
| `constants/` | Token lifetimes, pathnames, and shared error message strings so responses stay consistent |
| `utils/` | JWT sign/verify, pwdlib (Argon2) hashing, document text extraction, loguru file logging |

Auth is JWT access (30 min) + refresh (24 h) token pairs delivered in HttpOnly cookies, with a `JWTBearer` HTTPBearer subclass as the route-guard dependency (it writes the subject to `request.state.user`).

Routers were registered centrally in `config/routes.py` via `register_routes(app)` with prefixes (`/token`, `/user`, `/ai`) — `config/routes.py` is gone in the current state and needs recreating if routes are re-added.

**Alembic is a dependency but the migration setup was deleted** (`alembic.ini`, `migrations/`). Schema is currently created only by `DBConn.initialize()`/`create_all()`. If migrations are needed, the old `migrations/env.py` is recoverable from git.

## Recovering the pre-revamp implementation

The full previous codebase (including the old `CLAUDE.md`) is intact in git history. Read any file with:

```bash
git show 2f96417:services/ai.py        # ref before the cleanup commit
git show 2f96417 --stat                # file list of that tree
```

Useful starting points: `main.py`, `config/routes.py`, `controllers/ai.py`, `services/ai.py`, `repositories/user.py`, `utils/auth_bearer.py`, `utils/document_loader.py`, `models/user.py`.

## Logging

`loguru` throughout, imported as `from loguru import logger`. `LOG_PATH` configures log output (the previous custom writer used `logs/{YYMM}/{YYMMDD}/{filename}`).