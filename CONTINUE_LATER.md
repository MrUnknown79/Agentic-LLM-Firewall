# AEGIS — Project Recap, Audit & Continuation Guide

> **Project:** Agentic LLM Firewall (**AEGIS** — Agentic Egress and Gateway Inspection System)  
> **Repository:** `/home/hamza/Desktop/LLM Project /Firewall Structure /agentic-firewall/`  
> **Updated:** 2026-12-06  
> **Purpose:** Single source of truth for picking up work later—covering Antigravity customizations, current codebase state, bugs/security debt to fix, features to complete, and tests to add.

---

## 1. Antigravity Customizations Configured (2026-12-06)

All project-scoped Antigravity customizations live inside `agentic-firewall/.agents/` and are bridged to the parent workspace (`Firewall Structure /.agents/*.json`):

| Category | Location | Items |
| :--- | :--- | :--- |
| **Workspace Rules** (`always_on`) | `.agents/rules/` | `aegis-project-context.md`, `aegis-secure-development.md`, `aegis-code-quality.md`, `aegis-testing-discipline.md`, `aegis-token-optimization.md` |
| **Workspace Skills** | `.agents/skills/` | `project-onboarding`, `feature-implementation`, `security-audit`, `regression-testing`, `api-security-testing`, `codebase-maintenance`, `end-session` |
| **Custom Subagents** | `.agents/agents/` | `aegis-security-auditor.md`, `aegis-test-runner.md` |
| **Bridge Manifests** | `../.agents/` | `rules.json`, `skills.json`, `agents.json` |
| **Memory & Grounding Docs** | `agentic-firewall/` | `AGENTS.md`, `PROJECT_STATE.md`, `ARCHITECTURE.md`, `DECISIONS.md`, `DEVELOPMENT_LOG.md`, `ROADMAP.md` |
| **MCP & Local Tools** | `~/.gemini/config/mcp_config.json` & `~/.local/bin/` | `codebase-memory-mcp` (`v0.12.1`, 2,963 nodes / 11,376 edges indexed), `persistent-memory`, `ruff` (`0.17.6`), `gitleaks` (`8.30.1`), `repomix` (`1.14.0`) |

---

## 2. Current Project State (What Is Built)

- **Backend (`FastAPI` + `Uvicorn`):** `main.py` mounts `/api/v1` (`analyze`, `auth`, `threats`, `system`, `proxy`), `/admin`, `/health`, `/api/docs`, `/api/redoc`, and serves the built React SPA from `static/react-build/`.
- **Risk Engine (`app/risk_engine/`):**
  - Phase 0: `WhitelistManager` (`policy/whitelist.yaml`)
  - Tier 1: `RuleEngine` (`policy/rules.yaml` — 12 active rules: `SQLI_HEURISTIC`, `XSS_HEURISTIC`, `CMD_INJECTION`, `PII_LEAK`, `RCE_HEURISTIC`, `DATA_EXFILTRATION`, `BOT_DETECTION`, `PROMPT_INJECTION`, `INSECURE_OUTPUT`, `SENSITIVE_LEAK`, `MODEL_THEFT`, `HARMFUL_INTENT`)
  - Tier 2: `TwoTierAnalyzer` (`Phi-3.5-mini-instruct-Q4_K_M.gguf` via `llama-cpp-python 0.3.38`)
- **Database (`core/database.py`, `core/postgres_db.py`):** Hybrid SQLite (`firewall.db`) / PostgreSQL (`DATABASE_URL`).
- **Frontend (`frontend/`):** React 18 + Vite 5 + Tailwind CSS 3 (`LoginPage`, `DashboardPage` with `FeedView`, `InsightsView`, `HistoryView`, `SettingsView`, `IntegrateView`, plus `BatchTestPage`).
- **Already Added in Working Tree (Uncommitted):**
  - `app/api/v1/system.py`: `psutil` CPU/RAM telemetry in `GET /api/v1/system/status` and `GET /api/v1/system/rules` (12 OWASP-mapped rules).
  - `Dockerfile`, `docker-compose.yml`, legacy HTML archived to `_archive/legacy_html/`.

---

## 3. Things to Change (Bugs, Security Debt & Code Fixes)

1. **`core/database.py:273` — Undefined names (`F821`):**
   - `get_db_connection()` calls `psycopg2.connect(pg_db_manager.connection_url, cursor_factory=RealDictCursor)` without importing `psycopg2` or `RealDictCursor` in `core/database.py`. Will crash in PostgreSQL mode.
2. **`main.py` — CORS, CSP & Dead Fallback:**
   - `CORSMiddleware` uses `allow_origins=["*"]` with `allow_credentials=True` (invalid/insecure combination). Replace with `ALLOWED_ORIGINS` env var.
   - `Content-Security-Policy` includes `'unsafe-inline'` and external CDNs (`cdn.tailwindcss.com`, `cdnjs.cloudflare.com`) even though Vite bundles assets locally.
   - `_serve_react()` falls back to `static/dashboard.html`, which was deleted (`D static/dashboard.html`).
3. **`config.py` — Fallback Password & Stale Model Defaults:**
   - `SecurityConfig.dashboard_password` has fallback `"hamza123"`. Remove hardcoded default.
   - `LLMConfig` still defaults to `TheBloke/Mistral-7B-Instruct-v0.2-GGUF` / `mistral-7b-instruct-v0.2.Q4_K_M.gguf` while `TwoTierAnalyzer` uses `Phi-3.5-mini-instruct-Q4_K_M.gguf`.
4. **`core/auth.py` — Hardcoded JWT Secret Fallback & Missing Key Management:**
   - `JWT_SECRET` has a hardcoded hex fallback if `JWT_SECRET` env var is unset.
   - `generate_api_key()` and `db_manager.update_user_api_key()` exist, but there are no `/api/v1/auth/regenerate-key` or `/revoke-key` endpoints yet.
5. **`app/api/v1/analyze.py` — Missing Auth & Alert Persistence:**
   - Docstring states `**Authentication Required** (X-API-Key or X-API-Token)`, but `analyze_threat()` has no `Depends(get_current_user)` dependency.
   - Threat detections are logged to `logger.warning(...)` but not persisted to the `alerts` table via `core/alert_manager.py`, so `/api/v1/threats` won't show `/analyze` events unless persisted.
6. **`app/api/v1/proxy.py` — SSRF Risk & Proxy Latency:**
   - `protect_gateway()` forwards directly to `x_target_url` without validating against private/loopback/metadata IPs (`127.0.0.1`, `169.254.169.254`, `10.0.0.0/8`, etc.).
   - Creates a new `async with httpx.AsyncClient()` per request instead of reusing a persistent connection pool (adds TCP/TLS handshake latency on every forwarded packet).
7. **`connectors/n8n/n8n_advanced_firewall.json` — Broken Request Schema & Missing Auth:**
   - Line 58 sends `{"text": "..."}` instead of `{"payload": "..."}` (expected by `AnalyzeRequest`), and omits the `X-API-Key` header.
8. **Code Quality & Secrets Hygiene (`ruff` + `gitleaks`):**
   - `ruff check` reported 149 findings (`2 F821`, `4 ASYNC230`, `34 BLE001`, etc.).
   - `gitleaks detect` flagged 1 leak in the 2-commit git history — inspect and rotate/clean if needed.

---

## 4. Things to Complete (Pending Features & UI Overhaul)

### Backend
- [ ] Add SHA-256 TTL payload cache (e.g., 30s) in `app/risk_engine/analyzer.py` so repeated payloads resolve in `<1 ms`.
- [ ] Reuse a singleton `httpx.AsyncClient` pool in `app/api/v1/proxy.py` + add SSRF URL validation.
- [ ] Add `Depends(get_current_user)` (or optional toggle for local lab vs. external API) and `alert_manager` DB persistence in `app/api/v1/analyze.py`.
- [ ] Add `POST /api/v1/auth/regenerate-key` and `POST /api/v1/auth/revoke-key` in `app/api/v1/auth.py`.

### Frontend (`frontend/src/` — rebuild with `cd frontend && npm run build` after edits)
- [ ] **`DashboardPage.jsx` & `FeedView.jsx`:** Replace raw `(risk_score * 100)%` display with CVE/CVSS-style severity badges (`CRITICAL`, `HIGH`, `MEDIUM`, `LOW`, `SAFE`).
- [ ] **`Sidebar.jsx`:** Wire CPU/RAM bars to live `systemStatus.cpu_percent` and `systemStatus.ram_percent` from `/api/v1/system/status`.
- [ ] **`HistoryView.jsx`:** Add expandable accordion row details (payload, rule ID, latency, whitelist/quarantine actions) and fetch persisted events from `/api/v1/threats`.
- [ ] **`InsightsView.jsx`:** Replace random/dummy chart data with live aggregated counts from `/api/v1/threats`.
- [ ] **`SettingsView.jsx`:** Fetch all 12 OWASP-mapped rules from `GET /api/v1/system/rules` and add the **Tier 3: Qwen 2.5 7B (Deep Auditor)** offline status card.
- [ ] **`IntegrateView.jsx`:** Rebuild as a Stripe/Claude-style developer console (Generate/Revoke `sk_live_...` key, copyable cURL / Python / n8n snippets, live endpoint tester).
- [ ] **`App.jsx`:** Add a `ProtectedRoute` auth guard checking `sessionStorage.getItem('aegis_token')` and redirecting unauthenticated visitors to `/login`.
- [ ] **Cleanup:** Move `BatchTestPage.jsx` to `quarantine/`, remove `/batch-test` route from `App.jsx` and `main.py`, and add `start.sh`.

---

## 5. Things to Test

- **Existing Suite (verify after every change):**
  ```bash
  cd "/home/hamza/Desktop/LLM Project /Firewall Structure /agentic-firewall"
  PYTHONPATH=. ./venv/bin/pytest tests/ -q
  ```
- **Missing Automated Tests to Add (`tests/`):**
  - `tests/test_api_endpoints.py`: `TestClient` tests for `/health`, `/api/v1/auth/register`, `/login`, `/me`, `/api/v1/analyze`, `/api/v1/system/status`, `/api/v1/system/rules`, `/api/v1/threats`.
  - `tests/test_proxy_security.py`: Verify `/api/v1/protect` blocks malicious payloads, rejects unauthenticated requests, and blocks SSRF targets (`127.0.0.1`, `169.254.169.254`).
  - `tests/test_core.py`: Unit tests for `WhitelistManager`, `core/security.py` validation, and `core/database.py` SQLite/Postgres placeholder handling.
- **Static & Build Checks:**
  - `ruff check app core main.py config.py logger.py tests`
  - `gitleaks detect --source . --no-banner`
  - `cd frontend && npm run build`

---

## 6. Things to Follow Up On

1. **Git Baseline:** `git status -s` currently has ~38 modified/untracked files across backend, React build, Docker, docs, and `.agents/`. Review and commit in logical chunks.
2. **n8n Integration Use Cases:** Once `/analyze` + `X-API-Key` + `n8n_advanced_firewall.json` (`payload` field) are aligned, test end-to-end Sandwich Defense (Ingress scan -> LLM -> Egress PII/secret scan), RAG document sanitization, and tool-call argument inspection.
3. **Ingress/Egress Latency Target:** Keep Tier 1 regex `<5 ms`, cached payloads `<1 ms`, persistent `httpx` connection pooling for `/protect`, and non-blocking background DB writes for threat alerts.
4. **Re-index After Edits:** Run `codebase-memory-mcp` re-index after code changes so the structural graph stays current.
