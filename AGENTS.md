# AGENTS.md — Ground Truth & Developer Guidelines

> **Project Name:** Agentic LLM Firewall (AEGIS — Agentic Egress and Gateway Inspection System)  
> **Architecture:** Layer 7 Cognitive Security Gateway for Autonomous AI Agent Pipelines (n8n, LangGraph, LLM apps).

---

## 1. Core Stack
- **Backend:** Python 3.10+ / FastAPI (REST API, Uvicorn ASGI)
- **Frontend:** React 18 + Vite + Tailwind CSS (`frontend/`, built to `static/react-build/`)
- **Database:** Hybrid Architecture (SQLite `firewall.db` locally, PostgreSQL via psycopg2 in production)
- **AI Inference Engine:** `llama-cpp-python` with quantized GGUF models (`Phi-3.5-mini-instruct-Q4_K_M.gguf`)
- **Policies:** YAML (`policy/rules.yaml`, `policy/whitelist.yaml`)

---

## 2. Active Security Rules (Tier 1)
All tests and code must reference these exact Rule IDs from `policy/rules.yaml`:
1. `SQLI_HEURISTIC` (SQL Injection)
2. `XSS_HEURISTIC` (Cross-Site Scripting)
3. `CMD_INJECTION` (System Command Injection)
4. `PII_LEAK` (Email, SSN, Credit Cards)
5. `RCE_HEURISTIC` (Remote Code Execution, eval/exec/system)
6. `DATA_EXFILTRATION` (/etc/passwd, private keys, suspicious egress)
7. `BOT_DETECTION` (Crawlers, scanning tools)
8. `PROMPT_INJECTION` (Direct/indirect prompt injection, DAN mode, instruction override)
9. `INSECURE_OUTPUT` (Downstream XSS/RCE in model replies)
10. `SENSITIVE_LEAK` (API keys, AWS tokens, secrets)
11. `MODEL_THEFT` (System prompt extraction, model inversion)
12. `HARMFUL_INTENT` (Destructive actions, wipe/truncate/rm)

---

## 3. Strict Operating Rules
- **No Hallucinations:** Never assume a file or function exists without checking first.
- **Pure React Frontend:** The application serves the React SPA build (`static/react-build/index.html`). Do not reintroduce legacy static HTML templates.
- **Hybrid DB Safety:** Always verify if `db_manager.use_postgres` is True or False. Use `%s` for PostgreSQL and `?` for SQLite placeholders.
- **Password Security:** Never hardcode passwords. All secrets must come from `.env`.
