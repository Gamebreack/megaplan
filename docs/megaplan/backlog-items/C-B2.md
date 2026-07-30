# C-B2: Template ergonomics, skill sync & anti-bloat

## Metadata

| Field | Value |
|-------|-------|
| ID | C-B2 |
| Status | done |
| Workflow Step | complete |
| Owner | — |
| Verification | TDD |
| Wiki-Impact | none |
| Depends on | C-B1 |
| Target | `templates/backlog-item.md`, `AGENTS.md`, `skills/megaplan/SKILL.md`, `scripts/bootstrap.py` |
| Last updated | 2026-07-30 |
| Validated-by | pre-D-B5 legacy |

## Outcome

1. `templates/backlog-item.md` sets default `Workflow Step` to `document (pre)` and replaces hardcoded `npm` commands with generic placeholders.
2. `bootstrap.py` copies only `AGENTS.md` to project root (no `SKILL.md` duplication at target root).
3. `AGENTS.md` includes K.I.S.S. anti-bloat principles.
4. `~/.gemini/config/skills/megaplan/SKILL.md` is synchronized with `skills/megaplan/SKILL.md`.

## Scope

- [x] Update `templates/backlog-item.md` default metadata values and placeholder verification commands.
- [x] Update `bootstrap.py` file layout list to omit root `SKILL.md`.
- [x] Add K.I.S.S. principles to `AGENTS.md`.
- [x] Copy updated `skills/megaplan/SKILL.md` to `~/.gemini/config/skills/megaplan/SKILL.md`.

## Test plan

| Level | File | Intent |
|-------|------|--------|
| Unit | `tests/test_bootstrap.py` | Verify `bootstrap.py` does not place `SKILL.md` in project root. |
| Unit | `tests/test_install_docs.py` | Verify template metadata placeholders. |

## Verification & Acceptance Criteria

- [x] `python scripts/verify_workflow.py check docs/megaplan/backlog-items/C-B2.md` gate passes.
- [x] `pytest` passes cleanly.
