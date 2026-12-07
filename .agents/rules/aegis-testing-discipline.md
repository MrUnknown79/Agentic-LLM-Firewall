---
trigger: always_on
description: "Enforce real test execution, root-cause debugging, and evidence-backed reporting in AEGIS."
---

# AEGIS Testing Discipline

- Run targeted tests after every meaningful implementation change using `cd agentic-firewall && PYTHONPATH=. ./venv/bin/pytest <target> -q`.
- Run the full suite (`PYTHONPATH=. ./venv/bin/pytest tests/ -q`), linter (`ruff check`), and frontend build (`cd frontend && npm run build`) when changes affect shared code or UI.
- Verify API behavior, status codes, and error responses for affected endpoints, and reference exact Tier 1 Rule IDs from `policy/rules.yaml` / `AGENTS.md`.
- Never claim tests or builds passed without executing them after your final edit; never skip, hide, or delete failing tests.
- Investigate root causes of failures rather than patching symptoms. Never commit, push, or deploy automatically. Explicitly report unverified paths and remaining test gaps.
