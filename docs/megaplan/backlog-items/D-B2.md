# D-B2: Remove the committed self-install; framework repo explicitly exempt

## Metadata

| Field | Value |
|-------|-------|
| ID | D-B2 |
| Status | review |
| Workflow Step | complete |
| Owner | — |
| Verification | TDD |
| Wiki-Impact | none |
| Depends on | — |
| Target | `scripts/megaplan/`, `docs/megaplan/methodology.md`, `docs/megaplan/.integrity-manifest.json`, `scripts/verify_workflow.py`, `.gitignore`, `README.md` |
| Last updated | 2026-07-30 |

## Outcome

The framework repo contains exactly one copy of its own source. `--selftest` states plainly that it is an install-verification tool and refuses to run in the framework repo rather than emitting a false OK.

## Scope

- [x] `git rm -r scripts/megaplan/` (10 duplicated scripts).
- [x] `git rm docs/megaplan/methodology.md` (duplicate of `docs/methodology.md`).
- [x] `git rm docs/megaplan/.integrity-manifest.json`.
- [x] Add `scripts/megaplan/` and `docs/megaplan/.integrity-manifest.json` to `.gitignore`.
- [x] Update `cmd_selftest` to exit non-zero with exemption message in framework repo.
- [x] Resolve untracked/ignored status of `SPEC.md` and document choice in `README.md`.

## Non-goals

- Changing manifest or hash logic for real installs.

## Test plan

| Level | File | Intent |
|-------|------|--------|
| Unit | `tests/test_verify_workflow.py` | `--selftest` in the framework repo exits non-zero with the exemption message. |
| Unit | `tests/test_verify_workflow.py` | `--selftest` on a fresh bootstrapped install still exits 0. |
| Unit | `tests/test_verify_workflow.py` | Tampering with one installed script still yields a hash-mismatch failure. |
| Unit | `tests/test_install_docs.py` | No path under `scripts/megaplan/` is tracked in the framework repo. |

## Verification & Acceptance Criteria

- [x] `git ls-files scripts/megaplan/` returns nothing.
- [x] `python scripts/megaplan.py selftest` in framework repo exits non-zero with exemption message.
- [x] `pytest` passes; `ruff check .` clean.
- [x] Status `review` in both files, same commit.

## Notes

- Bootstrapping honesty: D-B2 ran under current weak gates before D-B3 landed.

## Traceability

- Pedigree: C-B1 (verification hardening) — self-test bypass replaced by committed self-install.
