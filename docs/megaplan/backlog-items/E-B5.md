# E-B5: a status change is read from `## Metadata`, not from a diff line

## Metadata

| Field | Value |
|-------|-------|
| ID | E-B5 |
| Status | pending |
| Workflow Step | document (pre) |
| Owner | — |
| Verification | TDD |
| Depends on | E-B1 |
| Target | `scripts/validate_backlog.py`, `tests/test_setup_hooks.py`, `tests/test_validate_backlog.py` |
| Last updated | 2026-07-31 |
| Validated-by | — |

## Outcome

Writing *about* a status no longer counts as changing one. The inline bug tables the
methodology itself prescribes stop tripping the framework's own hook.

## Scope

- [ ] `staged_status_changes` parses the staged file's `## Metadata` section — the way
      `parse_detail_metadata` already does correctly — instead of pattern-matching raw diff
      lines.
- [ ] Prose and fenced blocks that quote the `| Status | … |` pattern are inert. This is the
      documented bug-tracking convention, so the framework must survive its own advice.
- [ ] **Class check**: grep for every other consumer that reads metadata off raw diff lines
      rather than off a parsed section, and convert them. This is the third time a parser has
      been fixed at the caller rather than in its contract — see `D-B4.B1`, `D-B6.B1`.
- [ ] Remove the `D-B12` workaround note that explains why the bug tables live in the wrong
      file, and say in `## Notes` that they may now be moved back — but **do not move them**;
      that is bookkeeping for a later item and would put two concerns in one commit.

## Non-goals

- Moving the ten `D-B12`-filed bug tables to their parent items.
- Any change to the inline-bug-item convention itself.

## Test plan

| Level | File | Intent |
|-------|------|--------|
| Unit | `tests/test_setup_hooks.py` | A `\| Status \| open \|` row inside `## Notes` is not read as a status change. |
| Unit | `tests/test_setup_hooks.py` | The same row inside a fenced code block is not read as a status change. |
| Unit | `tests/test_setup_hooks.py` | A real `## Metadata` status change is still detected and still requires the matching ID. |
| Unit | `tests/test_setup_hooks.py` | Regression: the exact `D-B12`/`D-B5` message from the bug report no longer occurs. |

## Verification & Acceptance Criteria

- [ ] The `D-B10.B3` reproduction commits cleanly. Paste the transcript.
- [ ] The class grep is recorded in `## Notes`, with what it found.
- [ ] `pytest` passes; `ruff check .` clean; `compile_agents.py --check` clean.
- [ ] Status `review` in both files, same commit.

## Traceability

- Fixes: `D-B10.B3` (medium). Filed by `D-B12`.

## Notes

[Free-form context, hardening concerns, migration notes, known drift]
