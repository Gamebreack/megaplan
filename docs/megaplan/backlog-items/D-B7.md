# D-B7: Extract Layer 3 / the AI wiki

## Metadata

| Field | Value |
|-------|-------|
| ID | D-B7 |
| Status | pending |
| Workflow Step | document (pre) |
| Owner | — |
| Verification | TDD |
| Wiki-Impact | none |
| Depends on | — |
| Target | `scripts/ingest_wiki.py`, `scripts/validate_wiki.py`, `scripts/_wiki_map.py`, `templates/wiki/`, `scripts/validate_backlog.py`, `scripts/verify_workflow.py`, `scripts/compile_spec.py`, `templates/backlog-item.md`, `docs/methodology.md`, `AGENTS.md` |
| Last updated | 2026-07-30 |

## Outcome

The wiki subsystem is removed from core megaplan and preserved as an optional add-on in `contrib/wiki/`.

## Scope

- [ ] Move `ingest_wiki.py`, `validate_wiki.py`, `_wiki_map.py`, `templates/wiki/` and their tests to `contrib/wiki/`.
- [ ] Remove wiki sections from `docs/methodology.md` and `AGENTS.md`; leave pointer at `contrib/wiki/README.md`.
- [ ] Retire `Wiki-Impact` field from `templates/backlog-item.md` and `validate_backlog.py`.
- [ ] Remove `waiver_advisory()`, `freshness_advisory()`, and Layer 3 wiki reminder. Mark `ADR-001` superseded.
- [ ] Remove wiki context from `compile_spec.py` output and `check_step_gate`.
- [ ] Make `--with-wiki` flag in bootstraps an error pointing to `contrib/`.

## Non-goals

- Deleting git history or unvalidating wiki hypothesis.

## Test plan

| Level | File | Intent |
|-------|------|--------|
| Unit | `tests/test_validate_backlog.py` | Item with no `Wiki-Impact` field validates cleanly. |
| Unit | `tests/test_verify_workflow.py` | `document (post)` → `COMPLETE` runs with no wiki present. |
| Unit | `tests/test_compile_spec.py` | `SPEC.md` contains no wiki context section. |
| Unit | `tests/test_bootstrap.py` | `--with-wiki` exits non-zero with pointer message. |
| Unit | `tests/test_install_docs.py` | No core script imports anything under `contrib/`. |

## Verification & Acceptance Criteria

- [ ] `grep -rn "wiki" scripts/ templates/ AGENTS.md` returns only the pointer.
- [ ] Core script LOC drops by ≥ 450; record before/after in `## Notes`.
- [ ] `pytest` passes; `ruff check .` clean.
- [ ] Status `review` in both files, same commit.
