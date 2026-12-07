---
trigger: always_on
description: "Optimize context retrieval, code-graph queries, and tool efficiency without sacrificing accuracy."
---

# AEGIS Token & Context Optimization Policy

- **Repository Intelligence:** When the `codebase-memory-mcp` server is connected, query its code graph and symbol/call-chain tools before scanning directories or reading multiple files. Otherwise, locate symbols first with `rg -n` and read only targeted line ranges.
- **Git-First Awareness:** Use `git -C agentic-firewall diff` and `git status -s` to inspect recent edits rather than re-reading whole files.
- **Compact Memory:** Consult `PROJECT_STATE.md`, `ARCHITECTURE.md`, and `DECISIONS.md` as compact references; avoid repeatedly reading unrelated `.docx`, `_archive/`, or `node_modules/` directories.
- **Tool Efficiency:** Rely on lazy-loaded MCP tools, invoke skills only when relevant, and do not repeat completed investigations.
- **Accuracy First:** Never sacrifice verification or security checks to save tokens; retrieve extra source context whenever uncertainty exists, and report outcomes concisely.
