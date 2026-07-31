# E-B1: `review` satisfies a dependency

## Metadata

| Field | Value |
|-------|-------|
| ID | E-B1 |
| Status | pending |
| Workflow Step | document (pre) |
| Owner | — |
| Verification | TDD |
| Depends on | — |
| Target | `scripts/validate_backlog.py`, `tests/test_validate_backlog.py`, `docs/methodology.md` |
| Last updated | 2026-07-31 |
| Validated-by | — |

## Outcome

An item may be worked on while its dependencies sit at `review`. The dependency check
enforces *"the thing I depend on has been built"*, which is what `review` means, rather than
*"the thing I depend on has been accepted by a human"*, which is not a precondition for
writing code against it.

## Scope

- [ ] The satisfied-dependency set becomes `review`, `done`, `superseded`. `D-B5` added
      `review` between `in-progress` and `done` and left this set untouched — the fix is one
      set literal plus the tests that pin it.
- [ ] Grep for every other place the status vocabulary is enumerated (`validate_backlog.py`,
      `verify_workflow.py`, `templates/`, `docs/methodology.md`) and confirm each one was
      updated when `review` was introduced. **This is a class fix**: `review` was added to a
      vocabulary that is written down in more than one place, and rule 5 says find the rest.
      Record what the grep found, including "nothing further" if that is the answer.
- [ ] Document in `docs/methodology.md` that `review` satisfies a dependency, and why: an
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

- [ ] With any Cycle D item set to `in-progress`, `python scripts/validate_backlog.py .`
      passes. Paste the transcript.
- [ ] The vocabulary grep from Scope bullet 2 is recorded in `## Notes`.
- [ ] `pytest` passes; `ruff check .` clean; `compile_agents.py --check` clean.
- [ ] Status `review` in both `backlog.md` and this file, same commit.

## Traceability

- Fixes: `D-B5.B3` (high). Filed by `D-B12`.
- Root cause is a gap in `D-B5`'s specification — the reviewer's — not in its implementation.

## Notes

[Free-form context, hardening concerns, migration notes, known drift]
