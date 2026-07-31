# D-B1: os.path.isabs fix and check --project-dir coverage

## Metadata

| Field | Value |
|-------|-------|
| ID | D-B1 |
| Status | done |
| Workflow Step | complete |
| Owner | — |
| Verification | TDD |
| Validated-by | operator-authorized 2026-07-31 (agent-transcribed) |
| Wiki-Impact | none |
| Depends on | — |
| Target | `scripts/verify_workflow.py`, `scripts/validate_backlog.py`, `-scripts/megaplan/validate_backlog.py`, `tests/test_verify_workflow.py` |
| Last updated | 2026-07-31 |

## Outcome

`megaplan.py check <item> --project-dir <path>` runs to completion instead of raising `AttributeError`, and a test covers the flag so the regression cannot recur.

## Scope

- [x] `scripts/verify_workflow.py:473` — `os.isabs` → `os.path.isabs`.
- [x] Add a test invoking `check <item> --project-dir <tmp>` and asserting exit code 0 or a gate failure — never a traceback.
- [x] Audit the file for other `os.<pathfn>` typos (`os.join`, `os.dirname`, `os.exists`, `os.relpath`, `os.basename`) and fix any found.

## Non-goals

- Any other change to `cmd_check` behaviour.

## Test plan

| Level | File | Intent |
|-------|------|--------|
| Unit | `tests/test_verify_workflow.py` | `check <item> --project-dir <tmp>` exits 0/1 with no `AttributeError` on stderr. |
| Unit | `tests/test_verify_workflow.py` | `check <item> --project-dir <abs path>` resolves the same item as the relative form. |
| Unit | `tests/test_verify_workflow.py` | Audit check confirms no invalid `os.<pathfn>` references exist in verify_workflow.py. |

## Verification & Acceptance Criteria

- [x] `python scripts/verify_workflow.py check docs/megaplan/backlog-items/D-B1.md` passes.
- [x] `pytest` passes; `ruff check .` clean.
- [x] No `AttributeError` reachable from any documented `megaplan.py` invocation.
- [x] Status `review` in both `backlog.md` and this file, same commit.

## Notes

- Bootstrapping honesty: D-B1 ran under current weak gates before D-B3 landed.

## Traceability

- Pedigree: C-B3 (unified CLI runner) — bug escaped because no test covered the flag.

### Round-2 `Target` correction (found by `megaplan review D-B1`)

The packet reported two files this item's commit (`204e692`) changed but never declared:

| Path | What changed | Declared as |
|---|---|---|
| `scripts/validate_backlog.py` | one line, part of the `os.<pathfn>` typo audit | plain entry |
| `scripts/megaplan/validate_backlog.py` | the same line in the then-committed self-install copy | `-scripts/megaplan/validate_backlog.py` |

The second is declared with the `-` deletion prefix from the D-B4 round-2 amendment: D-B2
removed that whole directory from the repo and `.gitignore`s it, so the correct
post-condition is that it must **not** exist. A local bootstrap install may still sit
there; the gate treats a git-ignored path as absent.

### Still-open gap, reported not hidden

`megaplan review D-B1` reports **No .workflow-state.json entry for D-B1**. True, not false:
this item ran before D-B3 created the evidence file (cycle rule 8, bootstrapping honesty).
Not back-filled — a fabricated red record is the exact failure mode this cycle exists to
abolish.
