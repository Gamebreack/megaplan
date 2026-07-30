# D-B4: Claim gates — checkboxes and Target paths

## Metadata

| Field | Value |
|-------|-------|
| ID | D-B4 |
| Status | review |
| Workflow Step | complete |
| Owner | — |
| Verification | TDD |
| Wiki-Impact | none |
| Depends on | D-B1 |
| Target | scripts/verify_workflow.py, scripts/compile_spec.py |
| Last updated | 2026-07-30 |

## Outcome

An item cannot reach the final step with unchecked scope boxes, a missing acceptance-criteria section, or `Target` paths that do not exist on disk.

## Scope

- [x] `document (post)` → `COMPLETE`: every checkbox under Scope and Verification & Acceptance Criteria must be `[x]`.
- [x] Both `## Scope` and `## Verification & Acceptance Criteria` sections must exist.
- [x] Every path in `Target` metadata must exist on disk.
- [x] `compile_spec.py` must fail when acceptance criteria section is missing.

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

## Verification & Acceptance Criteria

- [x] `pytest` passes; `ruff check .` clean.
- [x] Status `review` in both files, same commit.

## Notes

- Bootstrapping honesty: Subject to D-B3 gates (which are now landed).
- Known pre-existing bug: `parse_metadata_table` strips underscores from values via `re.sub(r"[*_`]", "")`. This means Target paths containing underscores are silently mangled. Not fixed here (Rule 1: no new features). Filed for a future cycle.

## Traceability

- Pedigree: C-B1…C-B5 — 22 unchecked boxes on items marked `done`.
