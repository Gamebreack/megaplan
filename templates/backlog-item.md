# <ID>: <Title>

## Metadata

| Field | Value |
|-------|-------|
| ID | — |
| Status | pending |
| Workflow Step | document (pre) |
| Owner | — |
| Verification | TDD |
| Depends on | — |
| Target | — |
| Last updated | YYYY-MM-DD |
| Validated-by | — |

<!-- Target: comma-separated paths this item touches; each must exist when the item
     closes. Prefix a path with `-` when the deliverable is its deletion — `-old.py`
     means the path must NOT exist. -->

## Outcome

[One sentence — who benefits and what they can now do]

## Scope

- [ ] Item 1
- [ ] Item 2

## Non-goals

- What is explicitly out of scope

## Dependencies / blockers

- None

## Test plan

| Level | File | Intent |
|-------|------|--------|
| Unit | `src/path/to/file.test.ext` | happy path + edge cases |
| E2E | `tests/path/to/file.spec.ext` | full user journey |

## Verification & Acceptance Criteria

- [ ] `python scripts/megaplan.py check <this_file>` gate passes at each step transition
- [ ] Verification test suite passes (`<test command>`, e.g., `pytest`, `npm test`)
- [ ] Linter / static analysis clean (`<lint command>`, e.g., `ruff check .`, `eslint .`)
- [ ] Documentation updated (if applicable)
- [ ] Status set to `review` in both `backlog.md` and this file (same commit)
- [ ] `SPEC.md` compiled and current (`python scripts/compile_spec.py <this_file>`)

## Traceability

- Glossary: [link]
- ADR: [link or —]
- Related items: [IDs or —]

## Notes

[Free-form context, hardening concerns, migration notes, known drift]
