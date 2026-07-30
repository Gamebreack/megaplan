# D-B5: review status and the Validated-by gate

## Metadata

| Field | Value |
|-------|-------|
| ID | D-B5 |
| Status | review |
| Workflow Step | complete |
| Owner | — |
| Verification | TDD |
| Wiki-Impact | none |
| Depends on | D-B4 |
| Target | scripts/validate_backlog.py, scripts/verify_workflow.py, templates/backlog-item.md, templates/backlog.md, AGENTS.md, docs/methodology.md, docs/megaplan/adr/003-done-is-operators-word.md |
| Last updated | 2026-07-30 |

## Outcome

The agent can declare work finished (`review`) but cannot declare it accepted (`done`). `done` requires a human-authored `Validated-by` line.

## Scope

- [x] Add `review` status between `in-progress` and `done`.
- [x] Add `Validated-by` metadata field (default `—`).
- [x] `validate_backlog.py` errors when status is `done` and `Validated-by` is `—`/empty.
- [x] Document in `AGENTS.md` that agent must never write `done` or `Validated-by`.
- [x] Trim status vocabulary to: `pending`, `in-progress`, `review`, `done`, `superseded`.

## Non-goals

- Cryptographic signatures for `Validated-by`.

## Test plan

| Level | File | Intent |
|-------|------|--------|
| Unit | `tests/test_validate_backlog.py` | `done` + empty `Validated-by` is an error. |
| Unit | `tests/test_validate_backlog.py` | `done` + populated `Validated-by` passes. |
| Unit | `tests/test_validate_backlog.py` | `review` is accepted everywhere `in-progress` is. |
| Unit | `tests/test_validate_backlog.py` | Retired statuses (`ready`/`blocked`/`external`) are rejected. |

## Verification & Acceptance Criteria

- [x] `pytest` passes; `ruff check .` clean.
- [x] Status `review` in both files, same commit.

## Notes

- Bootstrapping honesty: Subject to D-B3 and D-B4 gates (now landed).
- `verify_workflow.py` COMPLETE transition gate was already updated in D-B3/D-B4; D-B5 focuses on the validate_backlog.py enforcement.
- Example project `0-B1.md` updated with `Validated-by: example 2026-07-30` to pass the new gate.

## Traceability

- ADR: `ADR-003: done is the operator's word`.

### Round-2 `Target` correction (found by `megaplan review D-B5`)

The packet reported `docs/megaplan/adr/003-done-is-operators-word.md` as changed but never
declared — and this item's own Traceability section requires that ADR. Also added:
`scripts/verify_workflow.py` (the `COMPLETE` → `done` block), `templates/backlog.md` and
`docs/methodology.md`, all named in the plan's `Target` for this item and all changed by
commit `e3ffea8`.

### Still-open gap, reported not hidden

`megaplan review D-B5` reports **No .workflow-state.json entry for D-B5**. That is a true
gap: this item landed after D-B3 created the evidence file, so a red *should* have been
recorded and was not — the previous agent's first recorded red is D-B7's. It is **not**
back-filled: writing a red record for work already done would be exactly the fabricated
declaration this cycle exists to abolish. The operator should treat D-B5's red/green as
unevidenced.
