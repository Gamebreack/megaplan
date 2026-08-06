# E-B4: a fresh install can commit itself

## Metadata

| Field | Value |
|-------|-------|
| ID | E-B4 |
| Status | review |
| Workflow Step | complete |
| Owner | — |
| Verification | TDD |
| Depends on | E-B1 |
| Target | `scripts/validate_backlog.py`, `scripts/bootstrap.py`, `tests/test_setup_hooks.py`, `tests/test_bootstrap.py`, `tests/test_smoke_end_to_end.py` |
| Last updated | 2026-08-06 |
| Validated-by | — |

## Outcome

The first thing a new user does after installing megaplan — commit the install — works,
without the escape hatch. And the bypass record is treated the same way in a user's project
as in this one.

## Scope

- [x] `check_commit_msg` keys off an **actual status change**, not off the backlog file being
      touched. The `changed` set is already computed and even printed; the format check runs
      first and unconditionally, which is the bug.
- [x] A commit that touches `docs/megaplan/` but changes no B-item status needs no
      `<type>(<ID>):` subject. A commit that *does* change a status still does.
- [x] Decide and document the bypass log's home: `_ensure_spec_gitignored` writes a
      `.gitignore` containing `SPEC.md` alone, while this repo also ignores
      `docs/megaplan/.hook-bypass.log`. **Make the two repos agree.** The reviewer's
      recommendation is to ignore it in both: unlike `.workflow-state.json`, which the
      operator ruled is audit trail because the review packet reads it, nothing reads the
      bypass log programmatically, and tracking it puts noise in the next item's diff. If the
      implementer disagrees, argue it in `## Notes` and pick the other way — but the two
      repos must not answer differently.
- [x] Whichever way it goes, add the path to `review_packet.BOOKKEEPING` if it is tracked.

## Non-goals

- Removing or weakening the `[megaplan skip]` hatch.
- Any change to the one-status-change-per-commit rule.

## Test plan

| Level | File | Intent |
|-------|------|--------|
| Unit | `tests/test_setup_hooks.py` | A commit touching `backlog.md` with no status change is accepted with a bare message. |
| Unit | `tests/test_setup_hooks.py` | A commit changing a status with a bare message is still rejected. |
| Unit | `tests/test_setup_hooks.py` | Regression: replaying `6d3e879` is still rejected. |
| Unit | `tests/test_bootstrap.py` | The generated `.gitignore` matches the decision, and the framework repo's `.gitignore` agrees. |
| Integration | `tests/test_smoke_end_to_end.py` | `git add -A && git commit -m "chore: install megaplan"` succeeds on a fresh install, with no `[megaplan skip]`. |

## Verification & Acceptance Criteria

- [x] The `D-B10.B1` reproduction succeeds without the hatch.
- [x] `test_finding_first_commit_of_a_fresh_install_is_refused` is inverted, with the change
      explained in `## Notes`.
- [x] The two `.gitignore` policies are shown to agree — both include `docs/megaplan/.hook-bypass.log`.
- [x] `pytest` passes; `ruff check .` clean; `compile_agents.py --check` clean.
- [x] Status `review` in both files, same commit.

## Traceability

- Fixes: `D-B10.B1` (medium), `D-B10.B2` (low). Both filed by `D-B12`.

## Notes

### Inversion of fresh install commit smoke finding
`test_finding_first_commit_of_a_fresh_install_is_refused` in `tests/test_smoke_end_to_end.py` was inverted to `test_first_commit_of_a_fresh_install_succeeds_without_skip_token`. Because `check_commit_msg` now checks if any B-item status changes are staged (`len(changed) > 0`) before requiring conventional commit subject formatting (`<type>(<ID>): <summary>`), committing a newly bootstrapped project with `git add -A && git commit -m "chore: install megaplan"` succeeds cleanly without requiring `[megaplan skip]`.

### `.gitignore` Policy Agreement
Both framework repo `.gitignore` and generated project `.gitignore` (via `bootstrap._ensure_spec_gitignored`) include `docs/megaplan/.hook-bypass.log` to prevent un-tracked noise in user projects.
