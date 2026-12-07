# AEGIS — Project State

> Compact session reference. Keep concise and factual; never mark unverified items as complete.

## Repository & Environment
- **Repository:** `agentic-firewall/` (branch `main`, HEAD `db73eaa` with uncommitted working-tree changes from React SPA / auth / Postgres / Docker updates)
- **Python Environment:** `agentic-firewall/venv` (Python 3.12, FastAPI 0.104.1, pytest 7.4.3)
- **Frontend:** React 18 + Vite 5 + Tailwind CSS 3 (`agentic-firewall/frontend/`), built output served from `static/react-build/`
- **Local LLM:** `models/Phi-3.5-mini-instruct-Q4_K_M.gguf` (via `llama-cpp-python`, Tier 2 analyzer)

## Verified Baseline
- **Tests (`PYTHONPATH=. ./venv/bin/pytest tests/ -q` from `agentic-firewall/`):** `10 passed in 56.11s` (`tests/test_analyzer.py`)
- **Active Tier 1 Rules (`policy/rules.yaml`):** 12 rule categories defined in `AGENTS.md` (`SQLI_HEURISTIC`, `XSS_HEURISTIC`, `CMD_INJECTION`, `PII_LEAK`, `RCE_HEURISTIC`, `DATA_EXFILTRATION`, `BOT_DETECTION`, `PROMPT_INJECTION`, `INSECURE_OUTPUT`, `SENSITIVE_LEAK`, `MODEL_THEFT`, `HARMFUL_INTENT`)

## Implemented Components
- **API v1 (`app/api/v1/`):** `analyze`, `auth`, `threats`, `system`, `proxy`, plus `admin` router mounted in `main.py`
- **Risk Engine (`app/risk_engine/`):** `WhitelistManager` -> Tier 1 `RuleEngine` -> Tier 2 `TwoTierAnalyzer`
- **Core (`core/`):** `database.py` (hybrid SQLite/PostgreSQL), `postgres_db.py`, `auth.py`, `clerk_auth.py`, `security.py`, `alert_manager.py`
- **UI (`frontend/`):** `LoginPage`, `DashboardPage` (Feed, Insights, History, Settings, Integrate), `BatchTestPage`
- **Connectors & Deployment:** `connectors/n8n/n8n_advanced_firewall.json`, `Dockerfile`, `docker-compose.yml`

## Known Gaps & Security Technical Debt (Observed, Unfixed)
- `main.py`: `CORSMiddleware` currently uses `allow_origins=["*"]` with `allow_credentials=True`; CSP includes `'unsafe-inline'` and external CDNs.
- `config.py`: `SecurityConfig.dashboard_password` has fallback `"hamza123"`; `LLMConfig` default strings still reference Mistral-7B while `TwoTierAnalyzer` defaults to `Phi-3.5-mini-instruct-Q4_K_M.gguf`.
- `tests/`: Only `tests/test_analyzer.py` exists; API endpoint, auth, proxy, and DB integration test coverage is incomplete.
- Uncommitted working-tree changes in `agentic-firewall/` have not yet been reviewed/committed.
