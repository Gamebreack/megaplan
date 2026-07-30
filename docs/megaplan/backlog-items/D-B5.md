# D-B5: review status and the Validated-by gate

## Metadata

| Field | Value |
|-------|-------|
| ID | D-B5 |
| Status | pending |
| Workflow Step | document (pre) |
| Owner | — |
| Verification | TDD |
| Wiki-Impact | none |
| Depends on | D-B4 |
| Target | `scripts/validate_backlog.py`, `scripts/verify_workflow.py`, `templates/backlog-item.md`, `templates/backlog.md`, `AGENTS.md`, `docs/methodology.md` |
| Last updated | 2026-07-30 |

## Outcome

The agent can declare work finished (`review`) but cannot declare it accepted (`done`). `done` requires a human-authored `Validated-by` line.

## Scope

- [ ] Add `review` status between `in-progress` and `done`.
- [ ] Add `Validated-by` metadata field (default `—`).
- [ ] `validate_backlog.py` errors when status is `done` and `Validated-by` is `—`/empty.
- [ ] `verify_workflow.py` blocks `COMPLETE` transition when status is `done` without `Validated-by`.
- [ ] Document in `AGENTS.md` and `docs/methodology.md` that agent must never write `done` or `Validated-by`.
- [ ] Trim status vocabulary to: `pending`, `in-progress`, `review`, `done`, `superseded`.

## Non-goals

- Cryptographic signatures for `Validated-by`.

## Test plan

| Level | File | Intent |
|-------|------|--------|
| Unit | `tests/test_validate_backlog.py` | `done` + empty `Validated-by` is an error. |
| Unit | `tests/test_validate_backlog.py` | `done` + populated `Validated-by` passes. |
| Unit | `tests/test_validate_backlog.py` | `review` is accepted everywhere `in-progress` is. |
| Unit | `tests/test_validate_backlog.py` | Retired statuses (`ready`/`blocked`/`external`) are rejected. |
| Unit | `tests/test_verify_workflow.py` | COMPLETE → `done` without `Validated-by` is blocked and suggests `review`. |
| Unit | `tests/test_install_docs.py` | `AGENTS.md` and `methodology.md` state agent must not write `done`. |

## Verification & Acceptance Criteria

- [ ] Cycle C items set to `review` or updated with human `Validated-by` under instruction.
- [ ] `pytest` passes; `ruff check .` clean.
- [ ] Status `review` in both files, same commit.

## Traceability

- ADR: `ADR-003: done is the operator's word`.
