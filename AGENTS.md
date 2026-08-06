<!-- generated from docs/methodology.md — do not edit -->

# Megaplan — Methodology Reference

## Project lifecycle
Three sequential behaviors, in order:

1. **Discover** — interview the user; resolve every domain term into `glossary.md` using the
   [Glossary review protocol](#glossary-review-protocol-grilling) before writing anything else.
2. **Document** — build the structure: `megaplan.md` (vision, cycle index), `backlog.md`
   (index with status), `backlog-items/<ID>.md` (one per B-item), `glossary.md`,
   `adr/ADR-NNN.md` when warranted. No code until all three behaviors are done.
3. **Implement** — pick up B-items one at a time through
   `document (pre) → red → green → blue → document (post) → COMPLETE`.

## Directory layout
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

## Core concepts

### Cycle
A **Cycle** is a major delivery milestone. Cycle 0 scaffolds the project; Cycle A delivers
the first production-ready domain; later cycles expand on it.

Cycles gate each other: Cycle B never starts until Cycle A exit criteria are met. B-items
within a cycle are sequenced by dependency (B1 before B2 before B3).

### Backlog item (B-item)
A **B-item** is a single deliverable with an ID (`<CYCLE>-B<N>`) and its own file under
`backlog-items/`. Each one contains: business outcome (one sentence), scope, dependencies
and blockers, test plan (which files, which levels), acceptance criteria, traceability.

### B-item granularity
A B-item must be **atomic** — one focused behavior deliverable in a single session.

- **Not:** "CRUD for products table" — mixes create, read, update, delete.
- **Yes:** "Insert logic for products table" / "List endpoint for products".

Decompose until each B-item answers: "what single behavior does this deliver?" Inside a
B-item, tasks should be ~2–5 minutes of work each.

## The workflow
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

### Security & Exceptions
- **Sandbox rule:** all execution, verification and test commands MUST run inside an
  isolated sandbox.
- **Empty suite rule:** a project or deliverable with no unit tests cannot pass `red` (`red requires a failing test; the suite ran no tests at all`). `Verification: none` is the pre-declared route for work that genuinely has no unit test.
- **Non-TDD escape:** `Verification: none` bypasses red/green. It is valid only when
  declared during `document (pre)`, before any code, and the item's `## Notes` documents
  the manual validation commands and their output. An item with `Verification: none` may
  not claim TDD anywhere. Adding it after `red` is rejected.
- **Unrecognized runner fallback:** auto-detected test runners use per-runner empty-suite properties (e.g. `pytest` exit code 5); unrecognized custom runners inspect output for zero-test markers, or fall back to treating any non-zero exit code as a failing test suite.

## Status vocabulary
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

## Bugs
Bug fixes spawned from completed B-items use `<CYCLE>-B<N>.B<M>`: `<N>` is the parent
B-item number, `<M>` a sequential bug number. First bug found in A-B2 → `A-B2.B1`.

Track bugs inline under the parent B-item with severity, file, symptom, cause, fix,
verification and status. For substantial bugs, create a separate B-item. Once a cycle is
closed, track new bugs as new B-items in the active cycle referencing the parent ID.

## Glossary and ADRs

### Glossary (mandatory)
Every Megaplan project maintains `docs/megaplan/glossary.md` — the single source of truth
for ubiquitous language across all Cycles and B-items. Create it during Cycle 0's
`document (pre)` step and update it inline whenever a term is resolved, redefined or
retired. Each entry: term, definition, canonical usage example, common confusions.

### Glossary review protocol ("grilling")
When scoping a Cycle or B-item that introduces or uses a domain concept:

1. **Challenge against the glossary** — if a term conflicts with the established definition,
   say so: "Your glossary defines 'cancellation' as X, but this B-item seems to mean Y."
2. **Sharpen fuzzy language** — propose a precise canonical term. "You say 'account' — do
   you mean Customer or User?"
3. **Cross-reference with code** — check whether the code agrees with the stated meaning.
4. **Resolve one decision at a time** — do not batch ambiguity.
5. **Update the glossary inline** — immediately, never deferred or batched.

### ADR discipline
Create an ADR only when **all three** are true: (1) hard to reverse, (2) surprising without
context, (3) the result of a real trade-off between genuine alternatives. If any condition
is missing, skip it. Store ADRs at `docs/megaplan/adr/ADR-NNN.md`.

## Anti-patterns to avoid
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

## Agentic Integration (Karpathy's 3-Layer Method)
Three layers, all enforced by `scripts/verify_workflow.py`.

### Verification gates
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

## K.I.S.S. — anti-bloat rules
**Limits:** `AGENTS.md` ≤ 200 lines. Any template ≤ 80 lines.

**Default to omission, not addition.** If it cannot be explained in three sentences it
does not belong here. Link external docs instead of embedding them.

**Before committing a doc change, answer:** does this add a new rule? Could it be a link
instead of embedded content? Would a new agent understand it in under 30 seconds? Does it
increase line count — and if so, what is being removed to compensate?

## Quick reference
Startup checks, in order:

1. Compile `SPEC.md`: `python scripts/compile_spec.py <b_item>`
2. Read the B-item and `docs/megaplan/glossary.md`
3. Confirm dependencies are `review`, `done`, or `superseded`
4. Follow the workflow — red before green, unless `Verification: none` was declared at
   `document (pre)`
5. Run `python scripts/megaplan.py check <b_item>` before advancing each step
6. Regenerate `AGENTS.md` after editing `docs/methodology.md`:
   `python scripts/compile_agents.py`
