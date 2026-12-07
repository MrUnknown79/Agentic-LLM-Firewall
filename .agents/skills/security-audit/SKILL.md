---
name: security-audit
description: Use when auditing AEGIS codebase security, reviewing auth, secrets, dependencies, or assessing LLM firewall attack surfaces such as prompt injection and egress risks.
---

# AEGIS Security Audit

Perform an evidence-based security assessment without weakening security controls or running unauthorized external scans.

## Audit Scope

1. **Auth & Access Control (`core/auth.py`, `core/clerk_auth.py`, `app/api/v1/auth.py`, `app/api/v1/admin.py`, `app/api/v1/system.py`):**
   - Verify password policy, JWT verification/expiry, API key scoping, and role/ownership checks on admin/system mutations.
2. **Gateway, CORS, CSP & Proxy (`main.py`, `app/api/v1/proxy.py`, `core/security.py`):**
   - Check `CORSMiddleware` origins/credentials, CSP directives, request size limits, SSRF/egress target validation in `/protect`, and error message leakage.
3. **Database & Secrets (`core/database.py`, `core/postgres_db.py`, `config.py`, `.env.example`):**
   - Verify parameterized SQL for both SQLite (`?`) and Postgres (`%s`), check for hardcoded credentials/fallbacks, and confirm `.env` / `*.db` are gitignored.
4. **LLM & Firewall Engine (`app/risk_engine/analyzer.py`, `rules.py`, `whitelist.py`, `policy/rules.yaml`, `policy/whitelist.yaml`):**
   - Check prompt injection, jailbreak bypasses, whitelist over-permissiveness, insecure model output handling, and fail-open vs fail-closed behavior when Tier 2 AI is disabled or missing.
5. **Automated Scanners (run available local tools):**
   ```bash
   cd agentic-firewall
   command -v gitleaks >/dev/null && gitleaks detect --source . --no-banner || true
   command -v semgrep >/dev/null && semgrep scan --config auto --quiet . || true
   command -v trivy >/dev/null && trivy fs --severity HIGH,CRITICAL . || true
   ```

## Reporting Format

For each verified finding, report:
- **Severity** (`CRITICAL` | `HIGH` | `MEDIUM` | `LOW`)
- **Location** (`file:line`)
- **Evidence** (exact observed code or scanner output)
- **Impact** & **Concrete Remediation**

## Verification

- Only report issues directly observed in source files or scanner output; separate confirmed vulnerabilities from unverified hypotheses.
