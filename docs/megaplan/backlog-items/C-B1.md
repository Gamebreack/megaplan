# C-B1: Critical verification & platform hardening

## Metadata

| Field | Value |
|-------|-------|
| ID | C-B1 |
| Status | done |
| Workflow Step | complete |
| Owner | — |
| Verification | TDD |
| Wiki-Impact | none |
| Depends on | — |
| Target | `scripts/bootstrap.py`, `scripts/bootstrap.ps1`, `scripts/verify_workflow.py`, `scripts/validate_backlog.py`, `scripts/compile_spec.py` |
| Last updated | 2026-07-30 |
| Validated-by | pre-D-B5 legacy |

## Outcome

Critical framework bugs discovered during multi-agent security and technical auditing are resolved:
1. `bootstrap.py --force` correctly records post-copy hashes in `.integrity-manifest.json`.
2. `bootstrap.ps1` produces `.integrity-manifest.json` on Windows installs.
3. `validate_backlog.py` allows fresh repositories with 0 backlog items to run `git commit` without pre-commit hook failure.
4. `verify_workflow.py` scanner (`is_project_type`) ignores `scripts/megaplan/` and `.venv`/`venv` so non-Python projects are not misidentified as Python projects.
5. `bootstrap.py` automatically appends `SPEC.md` to target `.gitignore`.
6. `compile_spec.py` uses word-boundary regex (`\bmodule\b`) for wiki module context matching.

## Scope

- [x] Fix `_write_integrity_manifest()` in `bootstrap.py` to record post-copy SHA-256 hashes when status is `"written"`.
- [x] Add `.integrity-manifest.json` SHA-256 manifest creation logic to `bootstrap.ps1`.
- [x] Modify `validate_backlog.py` to emit a warning instead of exiting non-zero when the backlog index table has 0 items.
- [x] Modify `is_project_type()` in `verify_workflow.py` to exclude `scripts/megaplan/` and virtualenv paths when checking for `.py` files.
- [x] Update `bootstrap.py` to ensure `SPEC.md` is present in target project `.gitignore` using exact line matching.
- [x] Update `compile_spec.py` module matching to use `re.search(r'\b' + re.escape(module) + r'\b', haystack)`.

## Non-goals

- Unified CLI runner (`megaplan.py`) is handled in C-B3.
- Sample project changes are handled in C-B4.

## Test plan

| Level | File | Intent |
|-------|------|--------|
| Unit | `tests/test_bootstrap.py` | Verify `--force` updates `.integrity-manifest.json` with correct post-copy file hashes. |
| Unit | `tests/test_validate_backlog.py` | Verify empty backlog index prints notice and exits code 0. |
| Unit | `tests/test_verify_workflow.py` | Verify `is_project_type("pytest", repo_root)` returns False when `.py` files only exist inside `scripts/megaplan/`. |

## Verification & Acceptance Criteria

- [x] `python scripts/verify_workflow.py check docs/megaplan/backlog-items/C-B1.md` gate passes.
- [x] `pytest` passes cleanly.

## Traceability

- Glossary: [manifest](../glossary.md)
- ADR: —
- Related items: [C-B2](C-B2.md), [C-B3](C-B3.md)
