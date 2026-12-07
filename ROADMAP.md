# AEGIS — Roadmap

> Track planned and in-progress engineering milestones. Do not mark items done without test and verification evidence.

## Immediate Priorities
1. **Clean Git Baseline:** Review and commit (or split) current working-tree updates across backend, React build, Docker, and docs.
2. **Security Hardening:**
   - Replace `allow_origins=["*"]` in `main.py` with environment-configured `ALLOWED_ORIGINS`.
   - Remove hardcoded `"hamza123"` fallback in `config.py` (`SecurityConfig.dashboard_password`).
   - Tighten CSP in `main.py` (remove `'unsafe-inline'` and external CDNs where bundled locally by Vite).
   - Align `LLMConfig` defaults in `config.py` with `Phi-3.5-mini-instruct-Q4_K_M.gguf` used by `TwoTierAnalyzer`.
3. **Test Coverage Expansion:**
   - Add FastAPI `TestClient` / `httpx` tests for `/health`, `/api/v1/auth/*`, `/api/v1/analyze`, `/api/v1/protect`, and `/api/v1/system/*`.
   - Add targeted unit tests for `WhitelistManager`, `core/database.py`, and `core/security.py`.

## Medium-Term Goals
- **CI Automation:** Add GitHub Actions workflow running `pytest`, `ruff`, `semgrep`, `gitleaks`, and frontend `npm run build`.
- **Observability & Evaluation:** Benchmark Tier 1 + Tier 2 precision/recall and latency across prompt-injection and egress-exfiltration datasets.
