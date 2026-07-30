# C-B5: Dedicated unit test suite expansion

## Metadata

| Field | Value |
|-------|-------|
| ID | C-B5 |
| Status | done |
| Workflow Step | complete |
| Owner | — |
| Verification | TDD |
| Wiki-Impact | none |
| Depends on | C-B1, C-B3 |
| Target | `tests/test_compile_spec.py`, `tests/test_validate_wiki.py`, `tests/test_mdparse.py` |
| Last updated | 2026-07-30 |
| Validated-by | pre-D-B5 legacy |

## Outcome

Three new dedicated unit test files covering untracked modules:
1. `tests/test_compile_spec.py`
2. `tests/test_validate_wiki.py`
3. `tests/test_mdparse.py`

## Scope

- [x] Create `tests/test_compile_spec.py` (word boundary matching, full file generation, error handling).
- [x] Create `tests/test_validate_wiki.py` (front-matter validation, unindexed pages, missing INDEX.md, manifest commit warnings).
- [x] Create `tests/test_mdparse.py` (pipe table parsing, section extraction, code block fence isolation).

## Test plan

| Level | File | Intent |
|-------|------|--------|
| Unit | `tests/test_compile_spec.py` | Cover compile_spec module functions. |
| Unit | `tests/test_validate_wiki.py` | Cover validate_wiki module functions. |
| Unit | `tests/test_mdparse.py` | Cover _mdparse helper functions. |

## Verification & Acceptance Criteria

- [x] `python scripts/megaplan/megaplan.py check docs/megaplan/backlog-items/C-B5.md` gate passes.
- [x] `pytest` passes cleanly (130/130 passed).
