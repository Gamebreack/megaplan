# D-B4: Claim gates — checkboxes and Target paths

## Metadata

| Field | Value |
|-------|-------|
| ID | D-B4 |
| Status | pending |
| Workflow Step | document (pre) |
| Owner | — |
| Verification | TDD |
| Wiki-Impact | none |
| Depends on | D-B1 |
| Target | `scripts/verify_workflow.py`, `scripts/_mdparse.py` |
| Last updated | 2026-07-30 |

## Outcome

An item cannot reach the final step with unchecked scope boxes, a missing acceptance-criteria section, or `Target` paths that do not exist on disk.

## Scope

- [ ] `document (post)` → `COMPLETE`: every checkbox under Scope and Verification & Acceptance Criteria must be `[x]`.
- [ ] Both `## Scope` and `## Verification & Acceptance Criteria` sections must exist.
- [ ] Every path in `Target` metadata must exist on disk.
- [ ] `compile_spec.py` must fail when acceptance criteria section is missing.

## Non-goals

- Judging whether a checked box is true (handled by operator review in D-B5/D-B6).

## Test plan

| Level | File | Intent |
|-------|------|--------|
| Unit | `tests/test_verify_workflow.py` | One unchecked Scope box blocks COMPLETE; message quotes the line. |
| Unit | `tests/test_verify_workflow.py` | Missing `## Verification & Acceptance Criteria` blocks COMPLETE. |
| Unit | `tests/test_verify_workflow.py` | A non-existent `Target` path blocks COMPLETE and is named. |
| Unit | `tests/test_verify_workflow.py` | Multi-path, backtick-quoted `Target` parses; all-present passes. |
| Unit | `tests/test_compile_spec.py` | An item with no acceptance criteria makes `compile_spec` exit non-zero. |
| Regression | `tests/test_verify_workflow.py` | C-B1…C-B5 state at commit 6d3e879 is rejected by these gates. |

## Verification & Acceptance Criteria

- [ ] Regression test fails against 6d3e879 content and passes against current.
- [ ] `pytest` passes; `ruff check .` clean.
- [ ] Status `review` in both files, same commit.

## Traceability

- Pedigree: C-B1…C-B5 — 22 unchecked boxes on items marked `done`.
