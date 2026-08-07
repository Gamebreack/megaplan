# Backlog

## Status vocabulary

| Status | Meaning |
|--------|---------|
| `pending` | Defined, not started |
| `in-progress` | Actively being worked on |
| `review` | The agent believes the item is complete; awaiting operator validation |
| `done` | Delivered and accepted by the human operator |
| `superseded` | Was delivered but later replaced; kept for traceability |

An agent must never write `done` and must never write a `Validated-by` value. Both are the
operator's. Set `review` and hand back.

**Drift:** When an item is `review` or `done` with known issues, document the drift in the
item's Notes section. Don't leave it `in-progress` — set `review` and list the drift
explicitly.

## Rules

- Every status transition updates both this file and the detail file in the same commit.
- New items are created from `templates/backlog-item.md` before any code is written.
- Never create a B-item without a detail file.

## Index

| ID | Title | Status | Owner | Depends on | Detail |
|----|-------|--------|-------|------------|--------|
| 0-B1 | `suggest_pages` helper for wiki ingestion | done | — | — | [0-B1](backlog-items/0-B1.md) |
| 0-B2 | Drop `_meta/ingestion.log` writes | done | — | — | [0-B2](backlog-items/0-B2.md) |
| 0-B3 | Per-cycle waiver + freshness advisories | done | — | — | [0-B3](backlog-items/0-B3.md) |
| 0-B4 | `verify_workflow.py` non-blocking wiki reminder | done | — | — | [0-B4](backlog-items/0-B4.md) |
| A-B1 | Dumb-install bootstrap | done | — | — | [A-B1](backlog-items/A-B1.md) |
| B-B1 | Tarball & download integrity | done | — | — | [B-B1](backlog-items/B-B1.md) |
| B-B2 | Self-test as trust check + hook integrity | done | — | — | [B-B2](backlog-items/B-B2.md) |
| B-B3 | Path transformation for laid-out docs | done | — | — | [B-B3](backlog-items/B-B3.md) |
| B-B4 | User-facing install UX (pipe-args, harnesses, polish) | done | — | — | [B-B4](backlog-items/B-B4.md) |
| B-B5 | Windows support (`bootstrap.ps1`) | done | — | — | [B-B5](backlog-items/B-B5.md) |
| C-B1 | Critical verification & platform hardening | done | — | — | [C-B1](backlog-items/C-B1.md) |
| C-B2 | Template ergonomics, skill sync & anti-bloat | done | — | C-B1 | [C-B2](backlog-items/C-B2.md) |
| C-B3 | Unified CLI runner & configurable verifiers | done | — | C-B1 | [C-B3](backlog-items/C-B3.md) |
| C-B4 | Runnable sample project with source & tests | done | — | C-B2, C-B3 | [C-B4](backlog-items/C-B4.md) |
| C-B5 | Dedicated unit test suite expansion | done | — | C-B1, C-B3 | [C-B5](backlog-items/C-B5.md) |
| D-B1 | `os.path.isabs` fix and `check --project-dir` coverage | done | — | — | [D-B1](backlog-items/D-B1.md) |
| D-B2 | Remove the committed self-install; framework repo explicitly exempt | done | — | — | [D-B2](backlog-items/D-B2.md) |
| D-B3 | Red/green evidence gates; verifier always on | done | — | D-B1 | [D-B3](backlog-items/D-B3.md) |
| D-B4 | Claim gates — checkboxes and `Target` paths | done | — | D-B1 | [D-B4](backlog-items/D-B4.md) |
| D-B5 | `review` status and the `Validated-by` gate | done | — | D-B4 | [D-B5](backlog-items/D-B5.md) |
| D-B6 | `megaplan review` — the operator's review packet | done | — | D-B3, D-B5 | [D-B6](backlog-items/D-B6.md) |
| D-B7 | Extract Layer 3 / the AI wiki | done | — | — | [D-B7](backlog-items/D-B7.md) |
| D-B8 | Bootstrap by clone-and-copy; delete `bootstrap.ps1` | done | — | D-B2, D-B7 | [D-B8](backlog-items/D-B8.md) |
| D-B9 | Collapse `SKILL.md` to a pointer; single-source `AGENTS.md` | done | — | D-B7 | [D-B9](backlog-items/D-B9.md) |
| D-B10 | Pre-commit hook enforces one commit per B-item | done | — | D-B5 | [D-B10](backlog-items/D-B10.md) |
| D-B11 | Validate every `docs/megaplan/` tree in the repo | done | — | — | [D-B11](backlog-items/D-B11.md) |
| D-B12 | Close-out fixes and end-to-end smoke test | done | — | D-B4, D-B5, D-B7, D-B9, D-B10, D-B11 | [D-B12](backlog-items/D-B12.md) |
| E-B1 | `review` satisfies a dependency | review | — | — | [E-B1](backlog-items/E-B1.md) |
| E-B2 | Every module the CLI imports is installed | review | — | E-B1 | [E-B2](backlog-items/E-B2.md) |
| E-B3 | The integrity manifest hashes what the framework owns | review | — | E-B1 | [E-B3](backlog-items/E-B3.md) |
| E-B4 | A fresh install can commit itself | review | — | E-B1 | [E-B4](backlog-items/E-B4.md) |
| E-B5 | A status change is read from `## Metadata`, not from a diff line | review | — | E-B1 | [E-B5](backlog-items/E-B5.md) |
| E-B6 | A suite that ran no tests is not a red | review | — | E-B1 | [E-B6](backlog-items/E-B6.md) |
| E-B7 | A collection error is per-test evidence | review | — | E-B6 | [E-B7](backlog-items/E-B7.md) |
| E-B8 | Validation is read-only; a timeout is not a failure | review | — | E-B1 | [E-B8](backlog-items/E-B8.md) |
| E-B9 | `Validated-by` must be operator-authored | pending | — | E-B1, E-B5 | [E-B9](backlog-items/E-B9.md) |
| E-B10 | An unanswered question blocks early; a ruled failure is representable | pending | — | E-B1, E-B9 | [E-B10](backlog-items/E-B10.md) |
| E-B11 | The shipped template and the false criterion | pending | — | E-B1 | [E-B11](backlog-items/E-B11.md) |
| E-B12 | The documented front door, end to end | pending | — | E-B2, E-B3, E-B4, E-B5, E-B6, E-B7, E-B8, E-B9, E-B10, E-B11 | [E-B12](backlog-items/E-B12.md) |
| E-B13 | The other two dependency checks | review | — | E-B1 | [E-B13](backlog-items/E-B13.md) |
| E-B14 | The pre-commit hook has a documented bypass | pending | — | E-B1 | [E-B14](backlog-items/E-B14.md) |
| E-B15 | The pre-commit hook runs the gate | pending | — | E-B1, E-B14 | [E-B15](backlog-items/E-B15.md) |
