---
name: api-security-testing
description: Use when testing or reviewing AEGIS FastAPI endpoints for authentication, authorization, input validation, rate limiting, SSRF, or sensitive data exposure against authorized local targets.
---

# AEGIS API Security Testing

Test and review FastAPI endpoints (`main.py` and `app/api/v1/`) against local `TestClient` or authorized localhost/staging instances only.

## Target Endpoints

- `GET /health` (`main.py`)
- `POST /api/v1/auth/register`, `POST /api/v1/auth/login`, `GET /api/v1/auth/me` (`app/api/v1/auth.py`)
- `POST /api/v1/analyze` (`app/api/v1/analyze.py`)
- `POST /api/v1/protect` (`app/api/v1/proxy.py`)
- `GET /api/v1/threats` (`app/api/v1/threats.py`)
- `GET /api/v1/system/status`, `POST /api/v1/system/toggle-ai`, `POST /api/v1/system/whitelist`, `POST /api/v1/system/quarantine` (`app/api/v1/system.py`)
- Admin routes (`app/api/v1/admin.py`)

## Checklist

1. **Authn / Authz:** Verify protected routes reject missing/expired/invalid JWTs or API keys (`401`/`403`) and prevent unprivileged users from toggling AI or modifying whitelists.
2. **Input Validation & Abuse:** Test oversized payloads (`APIConfig.max_request_size`), malformed JSON, empty/null inputs, and SQL/XSS/prompt-injection payloads against `core/security.py`.
3. **Proxy Egress (`/api/v1/protect`):** Check target URL validation against SSRF (`127.0.0.1`, `169.254.169.254`, private CIDRs) and verify blocked threats are never forwarded upstream.
4. **Error & Data Exposure:** Confirm `global_exception_handler` (`main.py`) and endpoints never leak stack traces, DB paths, password hashes, or secret tokens.
5. **Rate Limiting & Headers:** Check whether `APIConfig.rate_limit_requests` is enforced and verify security response headers (`X-Content-Type-Options`, `X-Frame-Options`, `Content-Security-Policy`).

## Execution

Prefer in-process FastAPI `TestClient` (no external network side effects) via `agentic-firewall/venv/bin/python` or `pytest`, or Postman CLI against `http://localhost:8000` only when explicitly authorized. Never target external production URLs.
