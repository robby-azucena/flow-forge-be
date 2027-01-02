# Project Constitution: FlowForge Backend

This document serves as the primary guide for all development activities within the `flow-forge-be` project. All code changes, new features, and architectural decisions must align with these principles and standards.

## 1. Core Principles

- **Clarity over Complexity:** Prefer readable, maintainable code. If a solution is overly complex, look for a simpler alternative.
- **Type Safety:** Utilize Python type hints extensively. Use `Pydantic` for all data validation and `SQLModel` for database interaction.
- **Explicit over Implicit:** Avoid hidden side effects. Services should explicitly manage their dependencies and sessions.
- **Consistency:** Follow the established folder structure and naming conventions.

## 2. Architectural Standards

### Layered Architecture
The project strictly follows a layered architecture. Each layer has a specific responsibility:
- **`config/`**: Bootstrap, settings, and routing.
- **`controllers/`**: API endpoints and request handling.
- **`services/`**: Core business logic.
- **`models/`**: Database schema definitions.
- **`schemas/`**: Data transfer objects (Request/Response).
- **`constants/`**: Shared pathnames and error messages.
- **`utils/`**: Helper functions (JWT, session handling, etc.).

### Service Layer Convention
- **Session Management:** Services should open their own DB sessions using the `DBConn` utility rather than relying on global dependencies where possible (unless specifically instructed otherwise).
- **Module-Level Functions:** The current project favors module-level functions within the `services/` layer.

### Routing
- All routes must be registered centrally in `config/routes.py`.

## 3. Coding Standards

### Logging
- Use `loguru` for all logging.
- Import as: `from loguru import logger`.
- Logs should be informative but not leak sensitive user data.

### Error Handling
- Use consistent error messages defined in `constants/response_message.py`.
- Ensure appropriate HTTP status codes are returned.

### Authentication & Security
- **JWT Tokens:** Use `utils/jwt_handler.py` for signing/decoding.
- **Cookies:** JWT access tokens must be stored in HttpOnly cookies.
- **Refresh Tokens:** Refresh tokens must be passed in the request body, not cookies.
- **Passwords:** Use `pwdlib` (Argon2) for all password hashing and verification.

## 4. Data & Persistence

### SQLModel
- All database interactions must use `SQLModel`.
- Migrations (if needed) should be handled via `alembic`.

### Environment Variables
- All configurations must be managed via `.env` and accessed through `config/settings.py`.
- Use `pydantic_settings.BaseSettings`.

## 5. Development Workflow

- **Dependency Management:** Managed via `uv`. Do not manually modify `pyproject.toml` without coordination.
- **Testing:** All new features must include corresponding tests.
## 6. Governance & Constraints

- **Dependency Management:** DO NOT DO ANYTHING WITH DEPENDENCY PACKAGES. IT MUST BE MANUALLY CONTROL BY USER. YOU CAN ONLY SUGGEST WHAT TO DO.
- **Version Control:** DO NOT DO ANYTHING WITH GIT. ONLY THE USER MUST CONTROL THE VERSION CONTROL. YOU CAN ONLY SUGGEST WHAT TO DO.
- **Clarifications:** For any clarification, you must use the UseAskQuestion tool.

