# D-B9: Collapse SKILL.md to a pointer; single-source AGENTS.md

## Metadata

| Field | Value |
|-------|-------|
| ID | D-B9 |
| Status | pending |
| Workflow Step | document (pre) |
| Owner | — |
| Verification | TDD |
| Wiki-Impact | none |
| Depends on | D-B7 |
| Target | `skills/megaplan/SKILL.md`, `AGENTS.md`, `docs/methodology.md`, `tests/test_install_docs.py` |
| Last updated | 2026-07-30 |

## Outcome

Single source of truth for methodology prose in `AGENTS.md`. `SKILL.md` becomes a short ~10 line pointer.

## Scope

- [ ] Reduce `skills/megaplan/SKILL.md` to frontmatter plus ~10 line pointer.
- [ ] Move K.I.S.S. anti-bloat section from `SKILL.md` into `AGENTS.md`.
- [ ] Fix relative markdown links in `SKILL.md`.
- [ ] Add drift test verifying `AGENTS.md` headings match `docs/methodology.md` and `SKILL.md` stays ≤ 40 lines.
- [ ] Remove duplicated Quick start from `docs/methodology.md`.

## Non-goals

- Rewriting methodology content.

## Test plan

| Level | File | Intent |
|-------|------|--------|
| Unit | `tests/test_install_docs.py` | `SKILL.md` ≤ 40 lines. |
| Unit | `tests/test_install_docs.py` | `AGENTS.md` contains K.I.S.S./anti-bloat section. |
| Unit | `tests/test_install_docs.py` | Every relative link in `SKILL.md` and `AGENTS.md` resolves to existing file. |
| Unit | `tests/test_install_docs.py` | No `## ` heading in `SKILL.md` is absent from `AGENTS.md`. |

## Verification & Acceptance Criteria

- [ ] Link checker passes on `AGENTS.md`, `SKILL.md`, `README.md`, `docs/methodology.md`.
- [ ] `pytest` passes; `ruff check .` clean.
- [ ] Status `review` in both files, same commit.
