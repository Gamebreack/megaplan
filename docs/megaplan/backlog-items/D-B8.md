# D-B8: Bootstrap by clone-and-copy; delete bootstrap.ps1

## Metadata

| Field | Value |
|-------|-------|
| ID | D-B8 |
| Status | pending |
| Workflow Step | document (pre) |
| Owner | — |
| Verification | TDD |
| Wiki-Impact | none |
| Depends on | D-B2, D-B7 |
| Target | `scripts/bootstrap.py`, `scripts/bootstrap.ps1`, `README.md`, `docs/methodology.md` |
| Last updated | 2026-07-30 |

## Outcome

Bootstrap simplifies from 704 lines + PowerShell twin to a ~60 line `git clone --depth 1` installer.

## Scope

- [ ] Replace tarball download/extraction with `git clone --depth 1 --branch <ref> <url> <tmpdir>`.
- [ ] Delete `_safe_extractall`, `_pax_global_header_toplevel`, `_tarball_url_for`, and Releases API resolution.
- [ ] Map `--ref` to `--branch`.
- [ ] Delete `scripts/bootstrap.ps1` and update README Windows instructions.
- [ ] Keep `.integrity-manifest.json` generation, SHA-256 self-test, hook install, path rewriter, and `.gitignore` handling unchanged.
- [ ] Add `git` to documented prerequisites.

## Non-goals

- Changing installed file layout or integrity checks.

## Test plan

| Level | File | Intent |
|-------|------|--------|
| Unit | `tests/test_bootstrap.py` | `--from-local` installs with zero network calls. |
| Unit | `tests/test_bootstrap.py` | Clone path exercises against local bare repo fixture. |
| Unit | `tests/test_bootstrap.py` | Missing `git` produces friendly error message. |
| Unit | `tests/test_bootstrap.py` | Manifest contents match pre-change installer format. |
| Unit | `tests/test_bootstrap.py` | Tamper detection catches script edits post-install. |
| Unit | `tests/test_bootstrap.py` | `.gitignore` exact line-matching verified. |

## Verification & Acceptance Criteria

- [ ] `scripts/bootstrap.py` ≤ 250 lines; record before/after in `## Notes`.
- [ ] `git ls-files scripts/bootstrap.ps1` returns nothing.
- [ ] `pytest` passes; `ruff check .` clean.
- [ ] Status `review` in both files, same commit.
