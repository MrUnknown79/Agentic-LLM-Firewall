---
trigger: always_on
description: "Preserve AEGIS repository ground truth, architecture awareness, and concise project memory."
---

# AEGIS Project Context

- Treat the current `agentic-firewall/` repository as the source of truth for implementation.
- Before modifying code, inspect relevant source files, `AGENTS.md`, `PROJECT_STATE.md`, and `ARCHITECTURE.md`.
- Never invent completed features, endpoints, functions, rules, or database tables; distinguish implemented, partial, planned, and unverified behavior.
- Reuse existing components (`app/risk_engine/`, `core/`, `frontend/src/api/api.js`) rather than duplicating logic.
- Consult `git -C agentic-firewall log` and `DECISIONS.md` when prior design choices are relevant.
- Update `PROJECT_STATE.md`, `DEVELOPMENT_LOG.md`, or `ARCHITECTURE.md` after meaningful changes; investigate missing context instead of guessing.
