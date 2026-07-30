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
| Target | `examples/todo-app` |
| Last updated | 2026-07-30 |

## Outcome

A complete, working reference project in `examples/todo-app` featuring:
- Real Python & TypeScript/Node source code and tests.
- Megaplan structure (`docs/megaplan/`).
- Layer 3 AI Wiki context example.
- Runnable test suite verified by `python scripts/megaplan/verify_workflow.py check --run-verifier`.

## Scope

- [ ] Create `examples/todo-app` with source code, test files, and megaplan docs.
- [ ] Add opt-in Layer 3 AI Wiki context in `examples/todo-app/docs/megaplan/wiki/`.

## Test plan

| Level | File | Intent |
|-------|------|--------|
| Integration | `tests/test_bootstrap.py` | Verify bootstrapped sample project runs verifier clean. |
