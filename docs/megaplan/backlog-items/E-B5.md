# E-B5: a status change is read from `## Metadata`, not from a diff line

## Metadata

| Field | Value |
|-------|-------|
| ID | E-B5 |
| Status | review |
| Workflow Step | complete |
| Owner | — |
| Verification | TDD |
| Depends on | E-B1 |
| Target | `scripts/validate_backlog.py`, `scripts/_mdparse.py`, `docs/megaplan/backlog-items/D-B5.md`, `tests/test_setup_hooks.py`, `tests/test_validate_backlog.py` |
| Last updated | 2026-08-06 |
| Validated-by | — |

## Outcome

Writing *about* a status no longer counts as changing one. The inline bug tables the
methodology itself prescribes stop tripping the framework's own hook.

## Scope

- [x] `staged_status_changes` parses the staged file's `## Metadata` section — the way
      `parse_detail_metadata` already does correctly — instead of pattern-matching raw diff
      lines.
- [x] Prose and fenced blocks that quote the `| Status | … |` pattern are inert. This is the
      documented bug-tracking convention, so the framework must survive its own advice.
- [x] **Class check**: grep for every other consumer that reads metadata off raw diff lines
      rather than off a parsed section, and convert them. This is the third time a parser has
      been fixed at the caller rather than in its contract — see `D-B4.B1`, `D-B6.B1`.
- [x] Remove the `D-B12` workaround note that explains why the bug tables live in the wrong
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

- [x] The `D-B10.B3` reproduction commits cleanly.
- [x] The class grep is recorded in `## Notes`, with what it found.
- [x] `pytest` passes; `ruff check .` clean; `compile_agents.py --check` clean.
- [x] Status `review` in both files, same commit.

## Traceability

- Fixes: `D-B10.B3` (medium). Filed by `D-B12`.

## Notes

### Class Check Findings
A codebase grep across all python scripts in `scripts/` was conducted to find any consumers parsing metadata or status tables from raw diff lines (`git diff` output):
1. `validate_backlog.py`: `staged_status_changes` was reading raw diff lines (`line.startswith("-")` / `line.startswith("+")`) looking for `| status |` and `_row_statuses` was reading index diff lines. Both were refactored to parse structural sections (`## Metadata` via `parse_detail_metadata_text` and `## Index` via `parse_backlog_index_text`) comparing staged vs HEAD objects (`git show :0:path` vs `git show HEAD:path`).
2. `review_packet.py`, `verify_workflow.py`, `bootstrap.py`: Use `git diff` strictly for file lists (`--name-only`) or summary stats (`--stat`), performing no line-by-line metadata parsing.

Conclusion: `validate_backlog.py` was the sole consumer parsing metadata off raw diff lines, and both detail file and index table status change calculations are now fully section-isolated.

### `D-B5` Workaround Note Removal
The workaround note in `docs/megaplan/backlog-items/D-B5.md` explaining why bug tables were filed in `D-B12` was removed. The inline bug tables may now be moved back to `D-B5.md` in a separate bookkeeping item without tripping `check_commit_msg`.
