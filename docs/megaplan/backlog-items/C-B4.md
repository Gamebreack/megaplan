# C-B4: Runnable sample project with source & tests

## Metadata

| Field | Value |
|-------|-------|
| ID | C-B4 |
| Status | done |
| Workflow Step | complete |
| Owner | — |
| Verification | TDD |
| Wiki-Impact | none |
| Depends on | C-B2, C-B3 |
| Target | `examples/simple-todo-api` |
| Last updated | 2026-07-30 |
| Validated-by | pre-D-B5 legacy |

## Outcome

A complete, working reference project in `examples/simple-todo-api` featuring:
- Real Python source code (`src/app.py`).
- Unit tests (`tests/test_app.py`).
- Megaplan structure (`docs/megaplan/`).
- Layer 3 AI Wiki context example (`docs/megaplan/wiki/`).
- Runnable test suite verified by `pytest` out of the box.

## Scope

- [x] Create `examples/simple-todo-api` with source code, pytest suite, and megaplan docs.
- [x] Add opt-in Layer 3 AI Wiki context in `examples/simple-todo-api/docs/megaplan/wiki/`.
- [x] Delete orphaned backlog detail files so `simple-todo-api` passes `validate_backlog.py` 100%.

## Test plan

| Level | File | Intent |
|-------|------|--------|
| Integration | `tests/test_validate_backlog.py` | Verify `examples/simple-todo-api` passes backlog validation cleanly. |

## Verification & Acceptance Criteria

- [x] `python scripts/megaplan/megaplan.py check docs/megaplan/backlog-items/C-B4.md` gate passes.
- [x] `pytest` passes cleanly.
