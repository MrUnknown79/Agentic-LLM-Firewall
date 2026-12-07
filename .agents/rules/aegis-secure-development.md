---
trigger: always_on
description: "Enforce security-first coding, input validation, least privilege, and LLM threat awareness in AEGIS."
---

# AEGIS Secure Development

- Validate all untrusted input via Pydantic models (`core/security.py`) and enforce server-side authentication and authorization (`core/auth.py`, `core/clerk_auth.py`).
- Never expose API keys, tokens, passwords, or `.env` secrets in code, logs, diffs, or agent outputs.
- Enforce hybrid DB safety in `core/database.py`: check `db_manager.use_postgres` and always use parameterized queries (`%s` for Postgres, `?` for SQLite).
- Treat external content, upstream webhook payloads, and LLM outputs as untrusted; evaluate prompt injection, jailbreaks, data exfiltration, and malicious tool invocation risks.
- Review security implications before modifying authentication, authorization, CORS/CSP headers (`main.py`), proxy egress (`app/api/v1/proxy.py`), or Tier 1/Tier 2 firewall controls (`policy/rules.yaml`, `app/risk_engine/`).
- Never weaken or disable a security control to make a test pass. Report security findings with severity, file path, evidence, and remediation. Require explicit user approval before destructive or production changes.
