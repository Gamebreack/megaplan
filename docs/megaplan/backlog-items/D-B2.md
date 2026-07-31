# D-B2: Remove the committed self-install; framework repo explicitly exempt

## Metadata

| Field | Value |
|-------|-------|
| ID | D-B2 |
| Status | done |
| Workflow Step | complete |
| Owner | — |
| Verification | TDD |
| Validated-by | operator-authorized 2026-07-31 (agent-transcribed) |
| Wiki-Impact | none |
| Depends on | — |
| Target | `-scripts/megaplan/`, `-docs/megaplan/methodology.md`, `-docs/megaplan/.integrity-manifest.json`, `scripts/verify_workflow.py`, `scripts/setup_hooks.py`, `.gitignore`, `README.md` |
| Last updated | 2026-07-31 |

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
| Unit | `tests/test_install_docs.py` | Neither `docs/megaplan/methodology.md` nor `docs/megaplan/.integrity-manifest.json` is tracked. |
| Unit | `tests/test_install_docs.py` | `SPEC.md` is ignored and untracked, and `README.md` documents the choice. |

## Verification & Acceptance Criteria

- [x] `git ls-files scripts/megaplan/` returns nothing.
- [x] `python scripts/megaplan.py selftest` in framework repo exits non-zero with exemption message.
- [x] `pytest` passes; `ruff check .` clean.
- [x] Status `review` in both files, same commit.

## Notes

- Bootstrapping honesty: D-B2 ran under current weak gates before D-B3 landed.

### Round-2 amendment — `Target` declares the deletions

Three of this item's six `Target` entries are paths whose **removal** is the deliverable,
so under D-B4's original "every `Target` path must exist on disk" rule the item could
never satisfy its own gate. They now carry the `-` prefix from the D-B4 round-2 amendment:
`-scripts/megaplan/`, `-docs/megaplan/methodology.md`,
`-docs/megaplan/.integrity-manifest.json` — each asserts *absence*.

`scripts/megaplan/` is the interesting case: it is absent from the repo but a local
bootstrap install may sit at that path, git-ignored. The gate treats a git-ignored path as
absent, which matches this item's own acceptance criterion
(`git ls-files scripts/megaplan/` returns nothing) rather than a bare `os.path.exists`.

### `Target` gains `scripts/setup_hooks.py` (found by `megaplan review D-B2`)

Commit `4bbc8a6` changed the pre-commit hook template to fall back from
`scripts/megaplan/validate_backlog.py` to `scripts/validate_backlog.py` — a necessary
consequence of deleting the self-install this item removes, and it was never declared.

### Three Scope bullets had no Test plan row (cycle rule 4)

`megaplan review D-B2` surfaced it: the two `git rm` bullets and the `SPEC.md`
tracked-vs-ignored bullet were verified once by hand and never locked. Two guard tests
now cover all three.

These are **regression guards for already-delivered behaviour, so there is no honest
red-then-green for them** — the world was already correct when they were written. Instead
they were mutation-tested: the deleted files were re-added to the index and the guards were
observed failing, then the mutation was reverted.

```
$ cp docs/methodology.md docs/megaplan/methodology.md
$ git add -N docs/megaplan/methodology.md && git add -f -N SPEC.md
$ pytest tests/test_install_docs.py -k "duplicated_methodology or spec_md_is_ignored"
FAILED tests/test_install_docs.py::test_duplicated_methodology_and_manifest_are_not_tracked
FAILED tests/test_install_docs.py::test_spec_md_is_ignored_not_tracked_and_the_choice_is_documented
2 failed, 27 deselected

$ git reset -- docs/megaplan/methodology.md SPEC.md && rm docs/megaplan/methodology.md
$ pytest tests/test_install_docs.py -k "duplicated_methodology or spec_md_is_ignored"
2 passed, 27 deselected
```

### Still-open gap, reported not hidden

`megaplan review D-B2` reports **No .workflow-state.json entry for D-B2**. That is a true
gap, not a false one: this item predates D-B3, which created the evidence file, so no red
was ever observed for it. Cycle rule 8 (bootstrapping honesty) covers it. It was **not**
back-filled — a fabricated red record is exactly the kind of declaration this cycle exists
to abolish.

## Traceability

- Pedigree: C-B1 (verification hardening) — self-test bypass replaced by committed self-install.
