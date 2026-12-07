# AEGIS — Architectural Decisions

Record significant engineering and tooling decisions concisely here so future sessions do not re-litigate settled choices.

## ADR-001: Two-Tier Inspection Pipeline
- **Status:** Accepted (Implemented in `app/risk_engine/analyzer.py`)
- **Context:** Running a local LLM on every ingress/egress payload adds latency; pure regex misses semantic prompt injections.
- **Decision:** Use Phase 0 whitelist bypass (`policy/whitelist.yaml`), Tier 1 fast YAML regex heuristics (`policy/rules.yaml`, <5ms target), and Tier 2 GGUF LLM analysis (`Phi-3.5-mini-instruct-Q4_K_M.gguf`) for ambiguous payloads.
- **Consequence:** Known attacks are blocked deterministically without model overhead; system remains operational in rules-only mode when GGUF weights are unavailable.

## ADR-002: React SPA Served by FastAPI
- **Status:** Accepted (Committed `db73eaa`, refined in working tree)
- **Context:** Legacy static HTML pages (`static/login.html`, `static/dashboard.html`, `static/admin_batch_test.html`) were difficult to maintain.
- **Decision:** Replace legacy templates with a React 18 + Vite + Tailwind SPA (`frontend/`) compiled to `static/react-build/` and served via FastAPI routes (`/dashboard`, `/login`, `/batch-test`).
- **Consequence:** Frontend edits require `cd frontend && npm run build` for production serving via `main.py`.

## ADR-003: Hybrid SQLite / PostgreSQL Persistence
- **Status:** Accepted (Implemented in `core/database.py` & `core/postgres_db.py`)
- **Context:** Local development needs zero-setup SQLite (`firewall.db`), while production deployments require PostgreSQL (`DATABASE_URL`).
- **Decision:** Support both backends behind `db_manager`, switching parameter placeholders (`?` vs `%s`) based on `db_manager.use_postgres`.
- **Consequence:** Every SQL query must check `db_manager.use_postgres` rather than hardcoding dialect-specific placeholders.

## ADR-004: Antigravity Agent Workspace & Tooling Stack
- **Status:** Accepted (Configured 2026-12-06)
- **Context:** Agent sessions need strict security/quality rules, low-token code retrieval, and on-demand operational procedures without bloating every prompt.
- **Decision:**
  - Store workspace rules in `agentic-firewall/.agents/rules/` (`always_on`), skills (replacing deprecated legacy workflows) in `agentic-firewall/.agents/skills/`, and custom subagents in `agentic-firewall/.agents/agents/`.
  - Bridge discovery from parent workspace root (`Firewall Structure /.agents/*.json`) to `agentic-firewall/.agents/`.
  - Use `codebase-memory-mcp` (zero-dependency tree-sitter + Hybrid LSP graph MCP) for structural code intelligence instead of `ragpilot` (which lacks prebuilt binaries and requires Rust + Qdrant).
- **Consequence:** Both `Firewall Structure ` and `agentic-firewall/` workspace roots load identical deduplicated customizations automatically.
