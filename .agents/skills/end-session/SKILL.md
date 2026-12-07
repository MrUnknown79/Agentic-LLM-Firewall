---
name: end-session
description: Use when wrapping up a coding session in AEGIS to record verified progress, test results, unresolved issues, and next steps in project memory files.
---

# AEGIS End Session & Handoff

Update persistent project memory cleanly without fabricating unverified results.

## Steps

1. **Gather Session Evidence:**
   ```bash
   git -C agentic-firewall status -s && git -C agentic-firewall diff --stat
   ```
2. **Update Project Records (only with observed facts):**
   - `agentic-firewall/PROJECT_STATE.md`: Update implemented components, latest verified test/build command & result, and newly discovered gaps.
   - `agentic-firewall/DEVELOPMENT_LOG.md`: Append a dated entry summarizing scope, modified files, exact test outputs, and pending work.
   - `agentic-firewall/ROADMAP.md`: Update priority status only for items verified complete; add newly surfaced blockers.
   - `agentic-firewall/ARCHITECTURE.md` & `agentic-firewall/DECISIONS.md`: Update only if system boundaries or architectural decisions changed.
3. **Handoff Summary:** Conclude with modified files, verified checks, unresolved issues, and the recommended next action.

## Guardrails

- Never mark an incomplete or untested task as complete.
- Never run `git commit` or `git push` unless the user explicitly requested it.
