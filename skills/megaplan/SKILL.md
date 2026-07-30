---
name: megaplan
description: Plan-tracking system for long-running software projects. Use when starting a new coding project, scoping work, or picking up a software development task — provides Cycles, atomic B-items, red-green-blue workflow, glossary discipline, bug tracking convention, and documentation-first approach.
metadata:
  hermes:
    tags: [coding, planning, project-management, architecture]
    category: development
---

# Megaplan

A plan-tracking methodology that gives AI agents the roadmap, backlog and workflow
to deliver software incrementally across sessions. Cycles contain atomic B-items;
each B-item moves through `document (pre) → red → green → blue → document (post) →
COMPLETE`, gated by scripts that run the test suite rather than read prose.

Adopt it in any git repo (needs Python 3.10+ and git):

```bash
curl -sSL https://raw.githubusercontent.com/Gamebreack/megaplan/main/scripts/bootstrap.py | python3 -
```

The rules live in one authored file. Read them there:

- [`AGENTS.md`](../../AGENTS.md) — the agent-facing rules, generated and installed
  at every project root.
- [`docs/methodology.md`](../../docs/methodology.md) — the single authored source,
  including the rationale `AGENTS.md` deliberately omits.
- [`README.md`](../../README.md) — install, flags, harness compatibility.

<!-- megaplan v2.0.0 -->
