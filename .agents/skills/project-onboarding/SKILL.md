---
name: project-onboarding
description: Use when starting a new AEGIS coding session, resuming work, or asked to orient on current project state, architecture, and next priorities.
---

# AEGIS Project Onboarding

Produce a concise, verified session briefing without modifying application code.

## Steps

1. **Read Compact Memory:** Read `agentic-firewall/PROJECT_STATE.md`, `agentic-firewall/ROADMAP.md`, and the latest entries in `agentic-firewall/DEVELOPMENT_LOG.md`. Read `agentic-firewall/ARCHITECTURE.md` and `agentic-firewall/DECISIONS.md` only if architectural context is needed.
2. **Inspect Git State:** Run:
   ```bash
   git -C agentic-firewall status -s && git -C agentic-firewall log -n 5 --oneline
   ```
3. **Check Environment Health (only if baseline is unknown):**
   ```bash
   cd agentic-firewall && PYTHONPATH=. ./venv/bin/pytest tests/ -q
   ```
4. **Report Briefing:** Output five short sections:
   - **Current Status:** Branch, HEAD commit, and uncommitted worktree summary.
   - **Last Verified Baseline:** Latest observed test/build state.
   - **Outstanding Issues:** Known gaps or security debt from `PROJECT_STATE.md`.
   - **Priorities:** Active items from `ROADMAP.md`.
   - **Recommended Next Task:** Single most appropriate next step.

## Verification

- Confirm every reported file path, commit hash, and test count came directly from files read or commands run in this turn.
- Confirm zero application files were modified during onboarding.
