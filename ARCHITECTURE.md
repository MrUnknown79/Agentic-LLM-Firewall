# AEGIS — Architecture Overview

> **AEGIS (Agentic Egress and Gateway Inspection System)** — Layer 7 Cognitive Security Gateway for autonomous AI agent pipelines.

## Request & Inspection Flow

```text
Client / n8n / Agent Pipeline
        │
        ▼
FastAPI Gateway (`main.py`, CORS + Security Headers Middleware)
        ├── /api/v1/analyze   (`app/api/v1/analyze.py`)
        ├── /api/v1/protect   (`app/api/v1/proxy.py` — scan & forward proxy)
        ├── /api/v1/auth/*    (`app/api/v1/auth.py` + `core/auth.py`, `core/clerk_auth.py`)
        ├── /api/v1/system/*  (`app/api/v1/system.py`)
        ├── /api/v1/threats   (`app/api/v1/threats.py`)
        ├── /admin/*          (`app/api/v1/admin.py`)
        └── /health, /dashboard, /login, /batch-test (React SPA from `static/react-build/`)
                │
                ▼
      TwoTierAnalyzer (`app/risk_engine/analyzer.py`)
        ├── Phase 0: `WhitelistManager` (`policy/whitelist.yaml`)
        ├── Tier 1:  `RuleEngine` (`policy/rules.yaml`, <5ms regex heuristics)
        └── Tier 2:  `Llama` GGUF ensemble (`Phi-3.5-mini-instruct-Q4_K_M.gguf`)
                │
                ▼
      Persistence (`core/database.py` -> SQLite `firewall.db` or PostgreSQL via `core/postgres_db.py`)
```

## Key Boundaries
- **Policy vs. Engine:** Detection patterns live in `policy/rules.yaml` and `policy/whitelist.yaml`; execution logic lives in `app/risk_engine/`.
- **Database Portability:** `core/database.py` abstracts SQLite (`?` placeholders) vs. PostgreSQL (`%s` placeholders via `db_manager.use_postgres`).
- **Frontend Separation:** `frontend/` builds static assets into `static/react-build/`; FastAPI serves the built SPA directly without legacy HTML templates.
- **Configuration & Logging:** `config.py` loads env-backed dataclasses (`DatabaseConfig`, `APIConfig`, `SecurityConfig`, `LLMConfig`, `ConnectorsConfig`); `logger.py` configures rotating file logs in `logs/firewall.log`.
