---
name: codebase-maintenance
description: Use when refactoring AEGIS, cleaning up unused files or duplicate code, resolving circular imports, or checking dependency and config consistency.
---

# AEGIS Codebase Maintenance

Identify technical debt safely and propose targeted cleanup before any destructive deletion.

## Inspection Checklist

1. **Dead Code & Archive Boundaries:** Check whether modules in `app/`, `core/`, `frontend/src/` are imported or routed from `main.py` / `App.jsx`; verify `_archive/` is not imported by runtime code.
2. **Duplication & Drift:**
   - Compare `config.py` defaults (`LLMConfig`, `SecurityConfig`) against `app/risk_engine/analyzer.py` and `.env.example`.
   - Check SQL queries in `core/` for consistent `db_manager.use_postgres` (`%s` vs `?`) handling.
   - Check `policy/rules.yaml` Rule IDs against `AGENTS.md` and `tests/test_analyzer.py`.
3. **Imports & Dependencies:**
   - Run `ruff check agentic-firewall/` (if installed) for unused imports, dead variables, and style issues.
   - Verify all runtime imports in `.py` files match `requirements.txt` and check for circular imports across `app/` and `core/`.
4. **Frontend Sync:** Confirm `static/react-build/` reflects `frontend/src/` and legacy templates in `_archive/legacy_html/` are not referenced.

## Safety Gate

- Present a concise cleanup list (file, reason, reference check evidence, risk) and obtain explicit approval before deleting files, pruning dependencies, or performing multi-file refactors.
- Re-run `PYTHONPATH=. ./venv/bin/pytest tests/ -q` after any approved cleanup.
