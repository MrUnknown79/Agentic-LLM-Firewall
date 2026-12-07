---
trigger: always_on
description: "Enforce clean architecture, modularity, typing, and zero duplication across AEGIS."
---

# AEGIS Code Quality

- Follow existing architecture and naming conventions; keep FastAPI routers (`app/api/v1/`), risk engine (`app/risk_engine/`), core persistence/auth (`core/`), policies (`policy/`), and React UI (`frontend/src/`) cleanly separated.
- Inspect existing modules before creating new files; avoid duplicate helpers, dead wrappers, and unnecessary dependencies.
- Keep `main.py` serving the built React SPA (`static/react-build/`); do not reintroduce legacy static HTML templates.
- Use Python type hints, explicit validation, and meaningful error handling with `get_logger(__name__)` (`logger.py`).
- Confirm a symbol or module is unused before removing it; preserve API backward compatibility and avoid large-scale refactors unless explicitly approved.
- Keep documentation (`README.md`, `docs/API.md`, `PROJECT_FILES_GUIDE.md`) synchronized with actual code.
