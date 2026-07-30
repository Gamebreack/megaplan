# D-B1: os.path.isabs fix and check --project-dir coverage

## Metadata

| Field | Value |
|-------|-------|
| ID | D-B1 |
| Status | review |
| Workflow Step | complete |
| Owner | — |
| Verification | TDD |
| Wiki-Impact | none |
| Depends on | — |
| Target | `scripts/verify_workflow.py`, `tests/test_verify_workflow.py` |
| Last updated | 2026-07-30 |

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
