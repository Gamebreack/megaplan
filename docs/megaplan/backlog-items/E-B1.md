# E-B1: `review` satisfies a dependency

## Metadata

| Field | Value |
|-------|-------|
| ID | E-B1 |
| Status | review |
| Workflow Step | complete |
| Owner | — |
| Verification | TDD |
| Depends on | — |
| Target | `scripts/validate_backlog.py`, `tests/test_validate_backlog.py`, `tests/test_install_docs.py`, `docs/methodology.md`, `AGENTS.md` |
| Last updated | 2026-07-31 |
| Validated-by | — |

## Outcome

An item may be worked on while its dependencies sit at `review`. The dependency check
enforces *"the thing I depend on has been built"*, which is what `review` means, rather than
*"the thing I depend on has been accepted by a human"*, which is not a precondition for
writing code against it.

## Scope

- [x] The satisfied-dependency set becomes `review`, `done`, `superseded`. `D-B5` added
      `review` between `in-progress` and `done` and left this set untouched — the fix is one
      set literal plus the tests that pin it.
- [x] Grep for every other place the status vocabulary is enumerated (`validate_backlog.py`,
      `verify_workflow.py`, `templates/`, `docs/methodology.md`) and confirm each one was
      updated when `review` was introduced. **This is a class fix**: `review` was added to a
      vocabulary that is written down in more than one place, and rule 5 says find the rest.
      Record what the grep found, including "nothing further" if that is the answer.
- [x] Document in `docs/methodology.md` that `review` satisfies a dependency, and why: an
      agent may not write `done`, so requiring `done` makes every cycle self-blocking.

## Non-goals

- Any change to what `review` means, or to who may write `done`.
- Relaxing the dependency check for `pending` or `in-progress` dependencies.

## Test plan

| Level | File | Intent |
|-------|------|--------|
| Unit | `tests/test_validate_backlog.py` | An `in-progress` item whose dependency is `review` validates. |
| Unit | `tests/test_validate_backlog.py` | An `in-progress` item whose dependency is `pending` still fails, with the dependency named. |
| Unit | `tests/test_validate_backlog.py` | Regression: with `D-B10` `in-progress` and its dependency `D-B5` at `review` — the exact pair whose failing transcript is reproduced in `docs/megaplan/cycles/cycle-e.md`'s "Sequencing" section — `python scripts/validate_backlog.py .` now validates. |
| Unit | `tests/test_install_docs.py` | `docs/methodology.md` states that `review` satisfies a dependency. |

## Verification & Acceptance Criteria

- [x] With any Cycle D item set to `in-progress`, `python scripts/validate_backlog.py .`
      passes. Paste the transcript.
- [x] The vocabulary grep from Scope bullet 2 is recorded in `## Notes`.
- [x] `pytest` passes; `ruff check .` clean; `compile_agents.py --check` clean.
- [x] Status `review` in both `backlog.md` and this file, same commit.

## Traceability

- Fixes: `D-B5.B3` (high). Filed by `D-B12`.
- Root cause is a gap in `D-B5`'s specification — the reviewer's — not in its implementation.

## Notes

### Vocabulary grep (Scope bullet 2)

Read every file named in the Scope bullet in full, then grepped the rest of `scripts/`,
`templates/`, `README.md` and `contrib/` for `"done"`/`"review"`/`"superseded"`/
`"pending"`/`"in-progress"` as set members, to find every other enumeration.

- **`docs/methodology.md`** — the `## Status vocabulary` table already lists `review`
  (added by `D-B5`). One staleness found and fixed as part of Scope bullet 3: the Quick
  Reference's step 3 still read "Confirm dependencies are `done`", directly contradicting
  the new sentence added two sections earlier in the same file. Now reads "Confirm
  dependencies are `review`, `done`, or `superseded`".
- **`scripts/verify_workflow.py`** — does not enumerate the *status* vocabulary at all.
  Its only enumerated vocabulary is `WORKFLOW_STEPS` (`document-pre`/`red`/`green`/`blue`/
  `document-post`/`complete`) — a different field, unaffected by `review`. **Nothing
  further.**
- **`templates/`** — `templates/backlog.md`, the copy the bootstrap lays out into every
  new project, still omits `review` from its own `## Status vocabulary` table and still
  says "mark it `done`". Confirmed still present on disk. **Already filed as `D-B5.B4`**
  (by `D-B12`) and scheduled for `E-B11`'s Scope bullet 1 — not fixed here; fixing it
  would exceed this item's Scope, which names only `scripts/validate_backlog.py`,
  `tests/test_validate_backlog.py` and `docs/methodology.md`.
  (`templates/backlog-item.md`, the *per-item* template in the same directory, already
  says `review` correctly — only the backlog-index template is stale.)
- **`scripts/validate_backlog.py`** itself — read end to end, not just the one literal
  Scope bullet 1 names. Four places touch "which statuses count as X":
  - `ALLOWED_STATUSES` (the full-vocabulary membership check) — already includes
    `review`. Correct, untouched.
  - The dependency-satisfaction check — the one this item fixes (Scope bullet 1).
  - **Two more, described below under "New defects found, not fixed" — both still say
    `done`/`superseded` only, and neither is in this item's Scope.**
- **`scripts/bootstrap.py`, `scripts/setup_hooks.py`, `scripts/compile_spec.py`,
  `scripts/compile_agents.py`, `scripts/megaplan.py`, `scripts/review_packet.py`,
  `README.md`, `contrib/wiki/`** — grepped for the same five status literals; no
  enumeration of the status vocabulary in any of them. `review_packet.py` reads and
  reports an item's status (`## Claims\n\n**Status:** {status}`) but never branches on a
  hard-coded list. **Nothing further.**

### New defects found, not fixed (out of this item's Scope)

Both surfaced while reading every `"done"` in `validate_backlog.py` for the grep above,
not from a targeted search for them. Per the standing instruction not to fix defects
outside Scope, neither is touched here — both are reproduced against a scratch tree, not
this repo.

**Candidate `D-B5.B5` — cycle gating also treats `review` as "incomplete".** Severity:
high — it is the same deadlock this item fixes, one level up, and this item's own fix
does not reach it.

- File: `scripts/validate_backlog.py`, the cycle-gating block inside `validate_tree`
  (`incomplete_items` built from `status not in ["done", "superseded"]`, and the
  later-cycle trigger `status in ["in-progress", "done"]`).
- Symptom: the methodology says "Cycle B never starts until Cycle A exit criteria are
  met" — but a cycle's own exit criteria (see `cycle-e.md`'s "Cycle exit criteria") are
  met at `review`, pending the operator's separate closing act, exactly like a single
  item's dependency. The cycle-gating code was never updated to match: it still requires
  the *prior* cycle's items to be `done`/`superseded` before a *later* cycle may have an
  `in-progress` (or `done`) item, `review` or not. Reproduced directly:
  ```
  $ find . -type f  # scratch tree
  ./docs/megaplan/glossary.md
  ./docs/megaplan/backlog.md
  ./docs/megaplan/backlog-items/E-B1.md
  ./docs/megaplan/backlog-items/D-B1.md

  # docs/megaplan/backlog.md:
  # | D-B1 | last item of the prior cycle | review      | — | — | [D-B1](backlog-items/D-B1.md) |
  # | E-B1 | first item of the next cycle | in-progress | — | — | [E-B1](backlog-items/E-B1.md) |

  $ python3 /home/lesk/Projects/megaplan/scripts/validate_backlog.py .
  Backlog validation failed with the following errors:
    - Cycle gating violation: Item E-B1 in later cycle 'E' is 'in-progress', but earlier cycle 'D' has incomplete items: D-B1
  exit=1
  ```
- Why it is not live in this repo today: the operator validated all twelve Cycle D items
  to `done` on 2026-07-31 (`cycles/cycle-d.md`), so no earlier cycle currently has an item
  short of `done`. It is live for the *next* cycle boundary the operator does not clear
  the same way, which is exactly the scenario `cycle-e.md`'s "Sequencing" section says
  this item exists to prevent — just one mechanism further along than Scope bullet 1
  reaches.
- Disposition: **open, unfixed.** Scope bullet 1 is explicit that "the fix is one set
  literal" (singular) and the Non-goals reserve "relaxing the dependency check" to this
  item's one mechanism. Cycle gating is a second, distinct mechanism (whole-cycle
  completeness, not one item's dependency), so fixing it here would exceed Scope. Naming
  it `D-B5.B5` follows the existing sequence (`D-B5.B1`…`D-B5.B4` are taken) since it is
  the same "`review` was added to the vocabulary but this completeness check was not
  updated" root cause as `D-B5.B3`; left as a candidate id rather than asserted, since
  assigning bug ids is the reviewer's call, not a scaffolding decision to make unilaterally
  mid-item.

**`megaplan.py next`'s dependency check — found, not filed; predates B-item tracking.**
Severity: low. `next` is a convenience finder; nothing else in the framework calls
`cmd_next`, so this does not block any gate.

- File: `scripts/validate_backlog.py`, `cmd_next`.
- Symptom: `deps_met = all(status_map.get(d) == "done" for d in deps)` only accepts
  `done` — not `review`, not even `superseded` — which looks at first like a third
  instance of the same class this item fixes. It is not reachable, though: two lines
  above, `deps = [... for d in item.get("depends_on", "").split(",") ...]` reads the key
  `"depends_on"` (underscore), which never exists in the parsed item dict — the real key,
  taken from the `Depends on` column header, is `"depends on"` (space), used correctly
  three lines away in `validate_tree`. `deps` is therefore always `[]`, and `deps_met` is
  vacuously `True` for every item: `next` never actually checks any dependency, at any
  status, today.
- Reproduction:
  ```
  # scratch tree: 0-B1 at review (no dependencies), 0-B2 pending, depends on 0-B1
  $ python3 -c "
  import sys; sys.path.insert(0, '/home/lesk/Projects/megaplan/scripts')
  import validate_backlog; validate_backlog.cmd_next('.')"
  Next actionable B-item:
    ID: 0-B2
    Title: dependent, still pending
    Status: pending
    Detail: [0-B2](backlog-items/0-B2.md)
  ```
  0-B2 is reported "actionable" regardless of whether 0-B1 is `pending`, `review`, or
  `done` — the dependency is never consulted.
  If the key mismatch were fixed on its own, the resulting check would immediately need
  the same `review`/`superseded` widening this item makes elsewhere, so the two layers
  are recorded together.
- Disposition: **open, unfixed, unfiled.** `git log -S depends_on -- scripts/
  validate_backlog.py` traces the line to `17a1977`, a pre-methodology, non-conforming
  commit message with no B-item attribution — no existing `<parent>.B<n>` fits it, and
  minting one from nothing is a reviewer decision, not this item's to make. Recorded here
  because it surfaced during this item's own investigation.

### Acceptance criterion 1 — live-repo transcript

Reproduced against *this* repository's actual `docs/megaplan/`, after the fix landed,
with a temporary, uncommitted edit reverted immediately afterward.

**First attempt, and why it was replaced.** The obvious pair to reuse is `D-B10`
(`in-progress`) depending on `D-B5` (`review`) — the exact pair from `cycle-e.md`'s
Sequencing reproduction. Trying it live surfaced a second-order effect: `D-B12` (`done`)
itself depends on `D-B10` among others, so setting `D-B10` to `in-progress` breaks
*`D-B12`'s* already-satisfied dependency check:
```
$ python scripts/validate_backlog.py .
Backlog validation failed with the following errors:
  - Dependency violation: Item D-B12 is 'done', but its dependency 'D-B10' is 'in-progress' (must be 'review', 'done', or 'superseded').
exit=1
```
This is expected and correct (a `done` item's own dependency must still hold) — it just
means `D-B10` is a poor choice for *this* live demonstration, because something else in
this specific repo already depends on it. `D-B12` — the last item of Cycle D, which
nothing depends on — does not have this problem, so the actual demonstration below
uses `D-B12` (`done` → `in-progress`) depending on `D-B10` (`done` → `review`), leaving
`D-B12`'s other five dependencies (`D-B4`, `D-B5`, `D-B7`, `D-B9`, `D-B11`) untouched at
`done`.

**Method.** `D-B12`'s `Workflow Step` was already `complete`, so setting its `Status` to
`in-progress` does not invoke `verify_workflow`'s heavier `document-post` gate (no branch
matches `complete`) — the demonstration exercises the dependency check this item fixes,
not the unrelated, already-filed `D-B3.B4` (`validate_tree` executing the suite for an
`in-progress` item), which `E-B8` — not this item — will fix. `SPEC.md` (gitignored, not
part of the record) was recompiled for `D-B12` first so its own staleness/correspondence
check would not add unrelated noise.

```
$ grep -n "^| D-B10\|^| D-B12" docs/megaplan/backlog.md
54:| D-B10 | Pre-commit hook enforces one commit per B-item | review | — | D-B5 | [D-B10](backlog-items/D-B10.md) |
56:| D-B12 | Close-out fixes and end-to-end smoke test | in-progress | — | D-B4, D-B5, D-B7, D-B9, D-B10, D-B11 | [D-B12](backlog-items/D-B12.md) |

$ python scripts/validate_backlog.py .
Backlog validation passed successfully.
exit=0
```

All three files (`docs/megaplan/backlog.md`, `docs/megaplan/backlog-items/D-B10.md`,
`docs/megaplan/backlog-items/D-B12.md`) were restored with `git checkout --` immediately
after capturing this transcript; `git diff --stat` on all three confirmed zero diff
before continuing. This item's own commits carry no trace of the experiment other than
this record.

### Deviations from the spec

1. **`Target` gained `AGENTS.md` and `tests/test_install_docs.py`.** The plan's `Target`
   named `docs/methodology.md` but not the generated `AGENTS.md` it compiles to (edited
   here, like `D-B5` before it) or the test file Test-plan row 4 lives in (also edited
   here). Both are now declared.
2. **Status stayed `pending` through the `red` commit**, only moving to `in-progress` in
   this same closing commit alongside the move to `review` — mirroring `D-B12`'s
   documented workaround for `D-B3.B4`: `validate_backlog.py` re-runs
   `verify_workflow.check_step_gate` for any `in-progress` item, and while `Workflow Step`
   was `red` the suite was (correctly) still failing, which the pre-commit hook would have
   read as a gate failure rather than the intended red. Confirmed directly: with `Status`
   at `in-progress` and the three new tests still failing, the installed hook printed
   `Workflow gate error for E-B1 at step 'red': Gate FAIL: Tests failed for red -> green
   transition (pytest)` and blocked. Reverting `Status` to `pending` (leaving `Workflow
   Step` at `red` to track the real position) made the same hook pass. `D-B3.B4` remains
   unfixed and out of Scope; `E-B8` owns it.
