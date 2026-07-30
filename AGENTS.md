<!-- megaplan v2.0.0 -->
# Megaplan

A plan-tracking system for long-running software projects managed by AI coding agents.

## What this is

Megaplan provides a roadmap, backlog, and workflow that let an AI agent deliver software
incrementally, safely, and traceably — without losing coherence across sessions.

It combines three things:
1. **A roadmap** — Cycles (major milestones) each containing sequenced B-items
2. **A backlog** — Every B-item as a detail file with scope, tests, acceptance criteria
3. **A workflow** — Mandatory sequence: document → red → green → blue → document → COMPLETE

## Loading this skill

The fastest way to adopt Megaplan in a project is the **dumb-install bootstrap**:

```bash
curl -sSL https://raw.githubusercontent.com/Gamebreack/megaplan/main/scripts/bootstrap.py | python3 -
```

Run this in your project directory (any git repo). It lays out `AGENTS.md`, `docs/megaplan/`, the framework scripts under `scripts/megaplan/`, and installs the pre-commit hook. The bootstrap resolves the latest version automatically; pin a specific version with `--ref v2.0.0`.

Verify the install any time with `python scripts/megaplan/megaplan.py selftest`.

For harness-specific pickup of `AGENTS.md` (OpenCode auto-loads it, Claude Code wants a `CLAUDE.md` symlink, etc.), see the README's "Harness compatibility" table.

## How it works

Three behaviors, in order:

1. **Discover** — Grill the user about the project. Resolve every domain term into `glossary.md`
   before writing anything else.
2. **Document** — Build the Megaplan structure: vision, cycles, glossary, ADRs, B-items.
3. **Implement** — Execute B-items one at a time via the workflow below.

See `docs/methodology.md` for the full lifecycle.

## Core concepts

### Cycle

A **Cycle** is a major delivery milestone. Typically:
- **Cycle 0** — Project scaffold, CI, data model, tooling
- **Cycle A** — First production-ready domain (e.g., entity CRUD + auth)
- **Cycle B** — Second domain or integration

Cycles gate each other: Cycle B never starts until Cycle A exit criteria are met.
B-items within a cycle are sequenced by dependency (B1 before B2 before B3).

### Backlog item (B-item)

A **B-item** is a single, atomic deliverable with its own file.
One focused behavior per item — an agent should finish it in one session. Each contains:
- Business outcome (one sentence)
- Scope (bullet list)
- Dependencies and blockers
- Test plan
- Acceptance criteria (done checklist)

**Granularity rule:** Decompose until the item answers "what single behavior does this deliver?"
- **Not:** "CRUD for products table" — mixes create, read, update, delete
- **Yes:** "Insert logic for products table"
- **Yes:** "List endpoint for products"

**Task decomposition:** Inside a B-item, tasks should be ~2–5 minutes of work each.
Small enough to avoid hallucination, large enough to be meaningful.

## Workflow

Every B-item moves through this sequence (unless exception applies):

```
document (pre) → red → green → blue → document (post) → COMPLETE
```

| Step | What happens |
|------|--------------|
| **document (pre)** | Update docs (glossary, ADRs). No code until intent is documented. |
| **red** | Write failing tests. Tests must fail live when observed by `megaplan.py check`. |
| **green** | Write minimum production code to pass tests. Tests are verified live. |
| **blue** | Refactor without adding features. Tests continue to pass. |
| **document (post)** | Update docs; verify completion criteria. |
| **COMPLETE** | Set status to `review` (or `done` upon human operator validation). |

**Never close an item without updating both status locations.**

### Security & Exceptions

* **Sandbox Rule:** All execution/verification commands MUST run inside an isolated sandbox environment to prevent host system damage.
* **Non-TDD Exception:** Items specifying `Verification: none` in metadata during `document (pre)` bypass red/green test execution. `Verification: none` requires documented manual validation commands and output in `## Notes`.

## Status vocabulary

| Status | Meaning |
|--------|---------|
| `pending` | Defined, not started |
| `in-progress` | Actively being worked on |
| `review` | Agent completed work; awaiting operator validation |
| `done` | Delivered and accepted by human operator |
| `superseded` | Was delivered but later replaced |

**Drift:** When an item is `review` or `done` but has known issues, document the drift in the item's Notes section.

**Every status transition updates both `backlog.md` AND the detail file in the same commit.**

## Bugs

Bug fixes spawned from completed B-items use the convention `<CYCLE>-B<N>.B<M>`:
- `<N>` = parent B-item number
- `<M>` = sequential bug number within that item
- Example: first bug found in A-B2 → `A-B2.B1`

Track bugs inline under the parent B-item. Include: severity, file, symptom, cause, fix,
verification, status. For substantial bugs, create a separate B-item.

## Directory structure

```
docs/megaplan/
├── megaplan.md              # Vision, cycle index, B-item table per cycle
├── backlog.md               # Global B-item index
├── glossary.md              # Canonical domain glossary
├── backlog-items/           # One file per B-item
└── adr/                     # Architecture Decision Records
```

## Reference

- `docs/methodology.md` — Full methodology reference

## Verification gates (mandatory)

Before advancing a workflow step, run the gate script:
  `python scripts/megaplan.py check <b_item_path>`

| Gate | Transition | Checks |
|------|------------|--------|
| Layer 1 | doc → red | SPEC.md compiled and current; live suite observed failing |
| Layer 1 | red → green | Test plan populated; live suite observed passing recorded failing test |
| Layer 2 | green → blue | Tests pass |
| Layer 2 | blue → doc | Tests + lint pass |
| Layer 3 | doc → COMPLETE | Backlog + glossary dual-updated; scope checkboxes verified |

Install pre-commit hooks: `python scripts/megaplan/setup_hooks.py`
See `docs/methodology.md` for the full 3-Layer reference (incl. the AI wiki:
derived/disposable, source docs win; waive with `Wiki-Impact: none`).

## Anti-patterns

| Anti-pattern | Why it breaks |
|--------------|---------------|
| Skipping a gate | No confidence the step was actually done |
| Writing code before failing test | No red means the test may not test anything |
| Dual-update skipped | Index and detail go out of sync |
| B-item too large | Agent loses focus; split until atomic |

## Quick reference

* Status: `pending` | `in-progress` | `done` | `superseded`
* Bugs: `<CYCLE>-B<N>.B<M>` (parent B-item N, sequential bug M)
* Startup checks:
  1. Compile to `SPEC.md` (`python scripts/megaplan/compile_spec.py <path_to_b_item>`)
  2. Read source B-item, `docs/megaplan/glossary.md`, and the AI wiki if present (`docs/megaplan/wiki/INDEX.md`)
  3. Ensure dependencies are `done`
  4. Follow workflow (Red before Green unless Exception applies)
  5. Run `python scripts/megaplan/megaplan.py check <b_item_path>` before advancing each step

AGENTS.md is intentionally short; for the full methodology see `docs/megaplan/methodology.md`.
