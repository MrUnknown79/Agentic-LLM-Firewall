---
name: regression-testing
description: Use when verifying code changes, running unit, integration, or full regression tests in AEGIS, or investigating test failures.
---

# AEGIS Regression Testing

Identify affected components, execute real verification suites, and report observed results.

## Steps

1. **Map Changed Components:**
   ```bash
   git -C agentic-firewall status -s && git -C agentic-firewall diff --name-only
   ```
2. **Run Targeted Tests First (fast feedback):**
   ```bash
   cd agentic-firewall && PYTHONPATH=. ./venv/bin/pytest tests/test_analyzer.py -k "TestRuleEngine" -q
   ```
3. **Run Full Backend Regression Suite:**
   ```bash
   cd agentic-firewall && PYTHONPATH=. ./venv/bin/pytest tests/ -q
   ```
   *(Note: `TestTwoTierAnalyzer` loads `models/Phi-3.5-mini-instruct-Q4_K_M.gguf` if present and typically takes ~50–60s; skips `test_ai_analysis` if missing.)*
4. **Run Static & Frontend Checks (when applicable):**
   - Lint: `command -v ruff >/dev/null && ruff check agentic-firewall/`
   - Frontend build (if `frontend/` changed): `cd agentic-firewall/frontend && npm run build`
   - Container smoke check (only if `Dockerfile`/`docker-compose.yml` changed and Docker daemon is active).
5. **Handle Failures:**
   - Diagnose root cause from tracebacks and source code; never skip, delete, or relax assertions to force a pass.

## Verification

- Never report a suite as passing unless executed after the final edit with all cases observed passing. State exact command, duration, pass/skip counts, and any uncovered endpoints/modules.
