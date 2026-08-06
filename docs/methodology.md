# Megaplan — Methodology Reference

<!-- human -->
megaplan v2.0.0

The single authored source for the Megaplan plan-tracking system. `AGENTS.md` is
**generated** from this file by `scripts/compile_agents.py` — never edit it by hand.
`README.md` carries the quick start.

Canonical path: `docs/methodology.md`.

Every heading-delimited section below declares its audience with exactly one marker:

- `<!-- agent -->` … `<!-- /agent -->` — reaches `AGENTS.md`. Imperatives, tables and
  commands only.
- `<!-- human -->` … `<!-- /human -->` — stays here. Rationale, trade-offs, history,
  onboarding narrative.

Unmarked prose is a compile error, so new content cannot silently miss the agent.
Rationale is deliberately withheld from the agent copy: a rule's justification is a
ready-made argument for its own exception, and `Wiki-Impact: none` shipped with its
rationale attached and was waived 100% of the time across five cycles.
<!-- /human -->

---

## What it is

<!-- human -->
Megaplan is a **plan-tracking system** designed to give an AI agent the full context it needs to deliver software incrementally, safely, and traceably — without losing coherence across sessions.

It combines three things:
1. **A roadmap** — Cycles (major milestones) broken into sequenced B-items
2. **A backlog** — Every deliverable as a detail file with scope, tests, acceptance criteria, and traceability
3. **A workflow** — A mandatory sequence: document → red → green → blue → document → complete
<!-- /human -->

### Why it works for AI agents

<!-- human -->
An AI session starts with zero memory. Megaplan fixes that by encoding *what was decided*, *why it was decided*, and *what still needs to happen* into files the agent reads at the start of each task. The agent never has to infer history from git blame or oral tradition.
<!-- /human -->

---

## Project lifecycle

<!-- agent -->
Three sequential behaviors, in order:

1. **Discover** — interview the user; resolve every domain term into `glossary.md` using the
   [Glossary review protocol](#glossary-review-protocol-grilling) before writing anything else.
2. **Document** — build the structure: `megaplan.md` (vision, cycle index), `backlog.md`
   (index with status), `backlog-items/<ID>.md` (one per B-item), `glossary.md`,
   `adr/ADR-NNN.md` when warranted. No code until all three behaviors are done.
3. **Implement** — pick up B-items one at a time through
   `document (pre) → red → green → blue → document (post) → COMPLETE`.
<!-- /agent -->

---

## Directory layout

<!-- agent -->
```
docs/megaplan/
├── megaplan.md              # product vision, cycle index
├── backlog.md               # global backlog index
├── glossary.md              # canonical domain glossary
├── backlog-items/           # one file per B-item
│   ├── A-B1.md
│   └── ...
├── adr/                     # architecture decision records
│   └── ADR-001.md
└── cycles/                  # optional scoping docs for longer cycles
    └── cycle-b.md
```
<!-- /agent -->

---

## Core concepts

### Cycle

<!-- agent -->
A **Cycle** is a major delivery milestone. Cycle 0 scaffolds the project; Cycle A delivers
the first production-ready domain; later cycles expand on it.

Cycles gate each other: Cycle B never starts until Cycle A exit criteria are met. B-items
within a cycle are sequenced by dependency (B1 before B2 before B3).
<!-- /agent -->

### Backlog item (B-item)

<!-- agent -->
A **B-item** is a single deliverable with an ID (`<CYCLE>-B<N>`) and its own file under
`backlog-items/`. Each one contains: business outcome (one sentence), scope, dependencies
and blockers, test plan (which files, which levels), acceptance criteria, traceability.
<!-- /agent -->

### B-item granularity

<!-- agent -->
A B-item must be **atomic** — one focused behavior deliverable in a single session.

- **Not:** "CRUD for products table" — mixes create, read, update, delete.
- **Yes:** "Insert logic for products table" / "List endpoint for products".

Decompose until each B-item answers: "what single behavior does this deliver?" Inside a
B-item, tasks should be ~2–5 minutes of work each.
<!-- /agent -->

---

## The workflow

<!-- agent -->
Every B-item moves through exactly these steps:

```
document (pre) → red → green → blue → document (post) → COMPLETE
```

| Step | What happens |
|---|---|
| **document (pre)** | Write/update all relevant docs (glossary, ADRs). No code until intent is documented. |
| **red** | Write the failing tests first. `megaplan.py check` runs the suite and requires an observed failure. |
| **green** | Write the minimum production code to pass. `megaplan.py check` re-runs the suite live. |
| **blue** | Refactor without adding features. Tests still pass; lint clean. |
| **document (post)** | Update all docs to reflect exactly what was built, not what was planned. |
| **COMPLETE** | Set status to `review` in both `backlog.md` and the detail file, in the same commit. |

Refuse to write production code without a failing test. Refuse to close an item without
updating both status locations. Declare the current step in the item's `Workflow Step`
metadata field so a handover can resume.

`docs/megaplan/.workflow-state.json` holds the observed red/green evidence and is
**committed** — it is audit trail, so never add a `.gitignore` rule for it. Parallel
agents working the same repo will conflict on it; resolve the conflict by keeping every
item's entry, never by deleting another item's.
<!-- /agent -->

### Security & Exceptions

<!-- agent -->
- **Sandbox rule:** all execution, verification and test commands MUST run inside an
  isolated sandbox.
- **Empty suite rule:** a project or deliverable with no unit tests cannot pass `red` (`red requires a failing test; the suite ran no tests at all`). `Verification: none` is the pre-declared route for work that genuinely has no unit test.
- **Non-TDD escape:** `Verification: none` bypasses red/green. It is valid only when
  declared during `document (pre)`, before any code, and the item's `## Notes` documents
  the manual validation commands and their output. An item with `Verification: none` may
  not claim TDD anywhere. Adding it after `red` is rejected.
- **Unrecognized runner fallback:** auto-detected test runners use per-runner empty-suite properties (e.g. `pytest` exit code 5); unrecognized custom runners inspect output for zero-test markers, or fall back to treating any non-zero exit code as a failing test suite.
<!-- /agent -->

---

## Status vocabulary

<!-- agent -->
| Status | Meaning |
|---|---|
| `pending` | Defined, not started |
| `in-progress` | Actively being worked on |
| `review` | Agent believes the item is complete; awaiting operator validation |
| `done` | Delivered and accepted by the human operator |
| `superseded` | Was delivered but later replaced; kept for traceability |

**An agent must never write `done` and must never write a `Validated-by` value.** Both are
the operator's. Set `review` and hand back.

**`review` satisfies a dependency.** An item may be worked on while its dependencies sit at
`review`, `done`, or `superseded` — requiring `done` would make every cycle self-blocking,
since an agent may never write it.

**Drift:** when an item is `review` or `done` with known issues, document the drift in the
item's `## Notes`.

**Every status transition updates both `backlog.md` AND the detail file in the same commit.**
<!-- /agent -->

---

## Bugs

<!-- agent -->
Bug fixes spawned from completed B-items use `<CYCLE>-B<N>.B<M>`: `<N>` is the parent
B-item number, `<M>` a sequential bug number. First bug found in A-B2 → `A-B2.B1`.

Track bugs inline under the parent B-item with severity, file, symptom, cause, fix,
verification and status. For substantial bugs, create a separate B-item. Once a cycle is
closed, track new bugs as new B-items in the active cycle referencing the parent ID.
<!-- /agent -->

---

## File templates

<!-- human -->
Templates were installed by the bootstrap. See `docs/megaplan/` for the installed copies.

For a worked example showing all templates filled in across two cycles, see [`examples/simple-todo-api/`](../examples/simple-todo-api/).
<!-- /human -->

---

## Canonical patterns (carry forward per domain)

<!-- human -->
When a cycle establishes a reusable pattern, document it as canonical. Subsequent cycles reference it rather than reinventing it. Typical patterns to document:

- **CRUD + audit**: data layer → action/handler → UI → audit log write
- **Soft-delete + hard-delete**: `deleted_at` column; hard-delete gated by confirmation step
- **Authorization**: guard pattern at the action or route layer
- **Pagination**: cursor vs. offset, page size conventions
- **Error boundaries**: where validation happens, what errors surface to the caller

Document the canonical pattern in the cycle that establishes it. Reference it in subsequent cycles.
<!-- /human -->

---

## Glossary and ADRs

### Glossary (mandatory)

<!-- agent -->
Every Megaplan project maintains `docs/megaplan/glossary.md` — the single source of truth
for ubiquitous language across all Cycles and B-items. Create it during Cycle 0's
`document (pre)` step and update it inline whenever a term is resolved, redefined or
retired. Each entry: term, definition, canonical usage example, common confusions.
<!-- /agent -->

#### Why the glossary matters

<!-- human -->
- Prevents terminology drift between Cycles — the same word means the same thing in Cycle B as it did in Cycle A
- Gives every agent session the same vocabulary — no guessing what "cancellation" means in this project
- Forces precision during planning — terms mean exactly one thing, no ambiguity
<!-- /human -->

### Glossary review protocol ("grilling")

<!-- agent -->
When scoping a Cycle or B-item that introduces or uses a domain concept:

1. **Challenge against the glossary** — if a term conflicts with the established definition,
   say so: "Your glossary defines 'cancellation' as X, but this B-item seems to mean Y."
2. **Sharpen fuzzy language** — propose a precise canonical term. "You say 'account' — do
   you mean Customer or User?"
3. **Cross-reference with code** — check whether the code agrees with the stated meaning.
4. **Resolve one decision at a time** — do not batch ambiguity.
5. **Update the glossary inline** — immediately, never deferred or batched.
<!-- /agent -->

### GLOSSARY-MAP.md (for multi-domain projects)

<!-- human -->
If the project spans multiple bounded contexts, create `docs/megaplan/glossary-map.md`
mapping each domain to its own glossary file.
<!-- /human -->

### ADR discipline

<!-- agent -->
Create an ADR only when **all three** are true: (1) hard to reverse, (2) surprising without
context, (3) the result of a real trade-off between genuine alternatives. If any condition
is missing, skip it. Store ADRs at `docs/megaplan/adr/ADR-NNN.md`.
<!-- /agent -->

---

## Anti-patterns to avoid

<!-- agent -->
| Anti-pattern | Why it breaks the system |
|---|---|
| Writing code before a failing test | No red means no confidence the test is testing anything |
| Updating `backlog.md` without the detail file (or vice versa) | Index and detail go out of sync |
| Closing an item without updating docs | Next session has accurate code but stale documentation |
| Skipping the `document (pre)` step | Code first, docs retrofitted, drift immediate |
| Creating a B-item without a detail file | No scope, test plan or acceptance criteria to work from |
| B-item too large (e.g., "CRUD for 8 tables") | Focus is lost; split until atomic |
| Writing `done` or `Validated-by` | Both are the operator's words, never the agent's |
| Marking a status without documenting known drift | Use the drift convention |
| Using `superseded` to hide decisions | Superseded items explain why things changed |
| Speculating future scope into the backlog | Adds noise; scope cycles when they start |
| Missing `AGENTS.md` at project root | Methodology has no teeth across sessions |
| Editing `AGENTS.md` by hand | It is generated; edit `docs/methodology.md` and recompile |
<!-- /agent -->

---

## Agentic Integration (Karpathy's 3-Layer Method)

<!-- agent -->
Three layers, all enforced by `scripts/verify_workflow.py`.
<!-- /agent -->

### 1. Dynamic Spec Compilation (Layer 1)

<!-- human -->
Before starting a task, compile the active B-item into `SPEC.md` at the project root:
`python scripts/compile_spec.py <b_item>`. This bounds the context window. The gate
verifies `SPEC.md` is compiled and current before `document (pre)` → `red`, and that
`AGENTS.md` is not older than `docs/methodology.md`.
<!-- /human -->

### 2. Multi-Stage Verifier (Layer 2)

<!-- human -->
Runs inside the sandbox on every `check` — there is no opt-in flag.

- **Stage 1** — functional tests. Enforced at `green → blue`.
- **Stage 2** — static analysis (`ruff`, `mypy`, `eslint`, `cargo clippy`). Enforced at
  `blue → document (post)`.
- **Stage 3** — documentation and glossary checks. Enforced at `document (post) → COMPLETE`.
<!-- /human -->

### 3. Documentation Check (Layer 3)

<!-- human -->
At `document (post)`: backlog index and detail file dual-updated, glossary reflects the
implemented change, links between backlog items valid, every `Scope` and acceptance
checkbox ticked, every `Target` path present on disk.
<!-- /human -->

#### The AI wiki, for the record

<!-- human -->
The AI wiki that used to live in Layer 3 is now an optional add-on; see
[`contrib/wiki/README.md`](../contrib/wiki/README.md) for what it was and why it was
extracted.
<!-- /human -->

### Verification gates

<!-- agent -->
Run the gate before advancing any step: `python scripts/megaplan.py check <b_item>`.

| Gate | Transition | Checks |
|---|---|---|
| Layer 1 | doc (pre) → red | `SPEC.md` current; `AGENTS.md` fresh; live suite observed **failing** |
| Layer 1 | red → green | Test plan populated; live suite observed **passing** |
| Layer 2 | green → blue | Tests pass |
| Layer 2 | blue → doc (post) | Tests + lint pass |
| Layer 3 | doc (post) → COMPLETE | Dual-update; checkboxes ticked; `Target` paths exist |

`Target` and deletions: prefix a path with `-` when the deliverable is its removal —
`-scripts/old.py` means the path must NOT exist, and the gate blocks if it is still
there. A git-ignored path counts as absent. A plain (unprefixed) path that is missing
because a *different* B-item's commit deleted it warns instead of blocking.

Install the git hooks: `python scripts/setup_hooks.py`
<!-- /agent -->

---

## K.I.S.S. — anti-bloat rules

<!-- agent -->
**Limits:** `AGENTS.md` ≤ 200 lines. Any template ≤ 80 lines.

**Default to omission, not addition.** If it cannot be explained in three sentences it
does not belong here. Link external docs instead of embedding them.

**Before committing a doc change, answer:** does this add a new rule? Could it be a link
instead of embedded content? Would a new agent understand it in under 30 seconds? Does it
increase line count — and if so, what is being removed to compensate?
<!-- /agent -->

---

## Quick reference

<!-- agent -->
Startup checks, in order:

1. Compile `SPEC.md`: `python scripts/compile_spec.py <b_item>`
2. Read the B-item and `docs/megaplan/glossary.md`
3. Confirm dependencies are `review`, `done`, or `superseded`
4. Follow the workflow — red before green, unless `Verification: none` was declared at
   `document (pre)`
5. Run `python scripts/megaplan.py check <b_item>` before advancing each step
6. Regenerate `AGENTS.md` after editing `docs/methodology.md`:
   `python scripts/compile_agents.py`
<!-- /agent -->
