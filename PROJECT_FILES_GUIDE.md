# SENTINEL Firewall — Project Files Guide

> Complete reference of all important project files and what they contain.

---

## 📁 Root Directory (`agentic-firewall/`)

| File | Purpose |
|------|---------|
| `main.py` | **FastAPI entry point.** Creates the app, configures CORS, security headers, includes API routers, mounts static files, serves React build, and starts the uvicorn server. |
| `config.py` | **Centralized configuration.** Defines dataclasses for Database, API, Security, LLM, and Connector settings. Reads from environment variables with sensible defaults. |
| `logger.py` | **Logging setup.** Singleton `FirewallLogger` class with console + rotating file handlers. All modules use `get_logger(__name__)`. |
| `requirements.txt` | **Python dependencies.** FastAPI, uvicorn, pydantic, bcrypt, llama-cpp-python, SQLAlchemy, etc. |
| `firewall.db` | **SQLite database** (auto-created). Stores users, API keys, and alert logs. |

---

## 📁 Backend — `app/api/v1/`

| File | Purpose |
|------|---------|
| `__init__.py` | **API Router hub.** Combines all endpoint routers (analyze, auth, threats, system, proxy) into one router prefixed `/api/v1`. |
| `analyze.py` | **Main analysis endpoint.** `POST /api/v1/analyze` — sends payload through `TwoTierAnalyzer` (rules + AI). Returns verdict, severity, confidence, threat type. |
| `auth.py` | **Authentication endpoints.** `POST /register`, `POST /login`, `GET /me` — user registration, login (returns 24hr token), and profile retrieval with API key. |
| `system.py` | **System control.** `GET /system/status` (health check), `POST /system/toggle-ai` (enable/disable AI), `POST /system/whitelist`, `POST /system/quarantine`. |
| `threats.py` | **Threat logs.** `GET /threats` — returns recent threat detections (uses mock data in MVP). |
| `proxy.py` | **SaaS proxy gateway.** `POST /protect` — scans request body, blocks threats, forwards clean traffic to target URL. |

---

## 📁 Backend — `app/risk_engine/`

| File | Purpose |
|------|---------|
| `analyzer.py` | **Two-Tier Analyzer.** Core engine: Phase 0 (whitelist bypass) → Tier 1 (YAML rules, <5ms) → Tier 2 (AI ensemble with Phi-3.5 GGUF model). Manages model loading, toggling, and response formatting. |
| `rules.py` | **Rule engine.** Loads rules from `policy/rules.yaml`. Checks for SQL injection, XSS, command injection, jailbreak patterns using regex. |
| `whitelist.py` | **Whitelist manager.** Loads trusted patterns from `policy/whitelist.yaml`. Whitelisted payloads bypass all security checks. |

---

## 📁 Backend — `core/`

| File | Purpose |
|------|---------|
| `auth.py` | **Auth logic.** Password hashing (bcrypt), token generation, user registration with password validation (12+ chars, uppercase, lowercase, digit), unified identity dependency (Clerk JWT / API Key / Session Token). |
| `database.py` | **Database manager.** Hybrid SQLite/PostgreSQL support. Manages users table, API keys, alerts, connection pooling. Auto-initializes schema on first run. |
| `clerk_auth.py` | **Clerk OAuth integration.** Verifies JWT tokens from Clerk/Google OAuth. Optional — falls back gracefully if not configured. |
| `postgres_db.py` | **PostgreSQL support.** Optional Postgres connection for production deployments via `DATABASE_URL` environment variable. |
| `security.py` | **Pydantic models.** `AnalyzeRequest`, `LoginRequest`, `RegisterRequest` — input validation schemas. |

---

## 📁 Frontend — `frontend/src/`

| File | Purpose |
|------|---------|
| `main.jsx` | **React entry point.** Renders `<App />` into the DOM #root element. |
| `App.jsx` | **Root component.** Defines client-side routing: `/login`, `/dashboard`, `/batch-test`. |
| `index.css` | **Global styles.** Tailwind imports, CSS variables (design tokens), custom scrollbar, glass panel, severity badges, pulse dot animations. |

### `frontend/src/api/`

| File | Purpose |
|------|---------|
| `api.js` | **API service layer.** All `fetch()` wrappers for backend communication: `analyzePayload()`, `getSystemStatus()`, `toggleAI()`, `whitelistPayload()`, `quarantinePayload()`, `login()`, `register()`, `getUserProfile()`, `addTrainingExample()`. |

### `frontend/src/components/`

| File | Purpose |
|------|---------|
| `Sidebar.jsx` | **Left navigation panel.** Logo, 5 nav buttons (Feed, Insights, History, Settings, Integration), system health indicators (Firewall Core, API Gateway, AI Analyzer), CPU load bar. |
| `Header.jsx` | **Top bar.** System status dot, live UTC clock, user name/avatar, logout button. |
| `Toast.jsx` | **Notification popup.** Auto-dismissing success/error toast at bottom-right. |

### `frontend/src/pages/`

| File | Purpose |
|------|---------|
| `LoginPage.jsx` | **Auth page.** Dark glassmorphism login/register form. Auto-detects first-time setup. Stores session token in sessionStorage. |
| `DashboardPage.jsx` | **Main dashboard.** Composes Sidebar + Header + active view. Manages shared state (auditTrail, stats, systemStatus). Polls system status every 5s. |
| `BatchTestPage.jsx` | **Bulk tester.** Paste multiple commands, analyze each, track stats, review uncertain cases, save training data. |

### `frontend/src/views/`

| File | Purpose |
|------|---------|
| `FeedView.jsx` | **Real-time feed.** Threat Analysis Lab (input tester), Active Ingress Log (event list), Event Inspector (detail panel with whitelist/quarantine actions). |
| `InsightsView.jsx` | **Charts page.** Traffic Analysis line chart, Threat Distribution doughnut chart, stat cards (total, blocked, safe, peak RPS). Uses Chart.js. |
| `HistoryView.jsx` | **Event archive.** Table of all analyzed events with timestamp, source, classification, latency, outcome. |
| `SettingsView.jsx` | **Configuration.** Tier 1 rule categories (always enabled), Tier 2 AI toggle switch, model status display. |
| `IntegrateView.jsx` | **API guide.** Blurred API key display, copy button, integration code example for n8n/Python. |

---

## 📁 Configuration — `policy/`

| File | Purpose |
|------|---------|
| `rules.yaml` | **Detection rules.** YAML-defined patterns for SQL injection, XSS, command injection, jailbreak attempts. |
| `whitelist.yaml` | **Trusted patterns.** Payloads that should always be allowed through. |

---

## 📁 Models — `models/`

| File | Purpose |
|------|---------|
| `Phi-3.5-mini-instruct-Q4_K_M.gguf` | **AI model.** Quantized Phi-3.5 model for Tier 2 AI analysis. ~2.3GB GGUF file loaded via llama-cpp-python. |

---

## 📁 Other

| Directory/File | Purpose |
|------|---------|
| `_archive/` | Old/deprecated files kept for reference. Not used in production. |
| `logs/` | Rotating log files: `firewall.log` (max 10MB × 5 backups). |
| `connectors/n8n/` | Example n8n workflow JSON for firewall integration. |
| `docs/` | API docs, deployment guide, NIC one-pager, security docs, setup guide. |
| `tests/` | Test files including `test_analyzer.py`. |
