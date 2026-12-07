---
name: feature-implementation
description: Use when implementing a new feature, endpoint, UI view, or behavioral change in AEGIS from requirements through verification.
---

# AEGIS Feature Implementation

Plan minimally, implement incrementally, and verify every layer affected.

## Steps

1. **Scope & Impact Discovery:**
   - Check `agentic-firewall/ARCHITECTURE.md` and `agentic-firewall/AGENTS.md` (exact Tier 1 Rule IDs).
   - If `codebase-memory-mcp` is available, trace callers/callees of target symbols before opening files; otherwise locate definitions with `rg -n`.
   - Inspect target files (`app/api/v1/`, `app/risk_engine/`, `core/`, `policy/`, or `frontend/src/`).
2. **Minimal Implementation Plan:**
   - List affected files, DB schema/placeholder impacts (`db_manager.use_postgres` -> `%s` vs `?`), Pydantic schemas (`core/security.py`), and verification commands.
   - Confirm no duplicate helper already exists.
3. **Implement Incrementally:**
   - Keep backend, risk engine, DB, and React UI responsibilities cleanly separated.
   - Add or update unit/API tests alongside code changes (in `agentic-firewall/tests/`).
4. **Verify:**
   - Backend targeted tests: `cd agentic-firewall && PYTHONPATH=. ./venv/bin/pytest tests/<file>.py -q`
   - Lint (if installed): `ruff check agentic-firewall/`
   - Frontend build (if `frontend/` modified): `cd agentic-firewall/frontend && npm run build`
   - Full regression check when shared components or routes change.
5. **Sync Docs:** Update `agentic-firewall/docs/API.md`, `PROJECT_STATE.md`, or `DEVELOPMENT_LOG.md` if behavior or endpoints changed.

## Verification

- Report exact changed files, exact commands executed after the final edit, actual pass/fail counts, and any unverified paths.
