# D-B6: megaplan review — the operator's review packet

## Metadata

| Field | Value |
|-------|-------|
| ID | D-B6 |
| Status | review |
| Workflow Step | complete |
| Owner | — |
| Verification | TDD |
| Wiki-Impact | none |
| Depends on | D-B3, D-B5 |
| Target | scripts/megaplan.py, scripts/review_packet.py, scripts/_mdparse.py, scripts/verify_workflow.py, scripts/validate_backlog.py, tests/test_review_packet.py, tests/test_mdparse.py, tests/test_validate_backlog.py |
| Last updated | 2026-07-30 |

## Outcome

`megaplan.py review <item>` prints everything the operator needs to accept or reject an item in one pass.

## Scope

- [x] `review <item>` prints Claims, Evidence, Diff, Checks, and Gaps.
- [x] Exit 0 when Gaps section is empty, exit 1 when Gaps is non-empty.
- [x] `--format md` option for thread pasting.

Amendment (round 2) — `D-B6.B1` and the unimplemented spec:

- [x] `D-B6.B1`: read `Target` without emphasis-stripping, so snake_case paths are not
      reported as false gaps.
- [x] `D-B6.B1`: convert every other `parse_metadata_table` caller that consumes a value
      where `_` is significant, and make the emphasis-stripping variant the
      explicitly-named one so the safe read is the default.
- [x] `## Diff` is `git diff --stat <recorded_at_commit>..<tip>`, flagging any changed
      file not listed in `Target`.
- [x] `## Gaps` includes Scope bullets with no matching Test plan row.

## Non-goals

- Rendering an automated decision or LLM inference.

## Test plan

| Level | File | Intent |
|-------|------|--------|
| Unit | `tests/test_review_packet.py` | Clean item produces empty Gaps and exit 0. |
| Unit | `tests/test_review_packet.py` | Missing `Target` path appears in Gaps. |
| Unit | `tests/test_review_packet.py` | Unchecked Scope box appears in Gaps. |
| Unit | `tests/test_review_packet.py` | Absent `.workflow-state.json` entry is reported cleanly. |
| Unit | `tests/test_review_packet.py` | `--format md` adds header. |
| Unit | `tests/test_review_packet.py` | snake_case `Target` paths are not reported missing (`D-B6.B1`). |
| Unit | `tests/test_mdparse.py` | `parse_metadata_table` keeps `_`; the stripping variant is explicitly named. |
| Unit | `tests/test_validate_backlog.py` | A `glossary-map.md` path containing `_` resolves. |
| Unit | `tests/test_review_packet.py` | A changed file outside `Target` appears in Gaps; the CLI exits 1. |
| Unit | `tests/test_review_packet.py` | `## Diff` renders `git diff --stat` over the recorded range, not a commit log. |
| Unit | `tests/test_review_packet.py` | A Scope bullet with no Test plan row appears in Gaps. |
| Regression | `tests/test_review_packet.py` | `C-B4` at `6d3e879`: Gaps names the non-existent `examples/todo-app`. |

## Verification & Acceptance Criteria

- [x] `pytest` passes; `ruff check .` clean.
- [x] Status `review` in both files, same commit.

## Notes

- Bootstrapping honesty: Subject to D-B3, D-B4, D-B5 gates (all landed). The finishing
  work also ran under the D-B10 `commit-msg` hook and the D-B11 `--all` pre-commit hook.

### `D-B6.B1` — the packet reported false gaps for every snake_case path

The packet read `Target` through `parse_metadata_table`, which strips `*`, `_` and
backticks from *values* to normalise markdown emphasis. On D-B7 that produced:

```
**Missing Target paths:** scripts/validatebacklog.py, scripts/verifyworkflow.py,
scripts/compilespec.py, scripts/bootstrap.ps1, scripts/mdparse.py
```

Four of the five exist. A tool whose only job is telling the operator what to distrust
was itself untrustworthy.

**This was the second time the same parser caused the same bug** (D-B4.B1 was the first,
and the raw-value helper written to fix it was adopted only by `verify_workflow.py`), and
the audit found a **third** live instance. So the contract changed rather than the caller:

| Before | After |
|---|---|
| `parse_metadata_table` stripped `_` from values | returns values **as authored** — the safe read is the default |
| the safe read was a private helper in `verify_workflow.py` | `parse_metadata_table_stripped` is the explicitly-named opt-in |
| — | `parse_detail_metadata`'s docstring now warns it strips too |

Every caller was audited, not only the reporting one:

| Caller | Value | Action |
|---|---|---|
| `review_packet.py` | `Target` (paths) | now the default raw read — the bug |
| `verify_workflow.check_step_gate` | `Target` (paths) | raw read; `parse_raw_metadata_value` deleted as redundant (−22 lines) |
| `verify_workflow.check_step_gate` | `Verification` | `parse_metadata_table_stripped` — emphasis is noise |
| `verify_workflow.cmd_check` / `cmd_status` | `Status`, `Workflow Step` | `parse_metadata_table_stripped` — behaviour unchanged |
| `validate_backlog.validate_glossary` | `glossary-map.md` **File** column | third live instance: `glossary_billing.md` became `glossarybilling.md`. Fixed by keeping `_`; test added |
| `validate_backlog.parse_detail_metadata` | statuses, steps, `Validated-by` | left stripping (correct for those), docstring warns |

### Unimplemented spec, now shipped

- `## Diff` was a `git log --oneline -5`. It is now `git diff --stat <base>..<tip>` with
  the range printed, plus a **Changed but not in `Target`** line feeding Gaps.
- `## Gaps` now folds wrapped Scope bullets before matching them against the Test plan,
  and treats a bullet naming `scripts/x.py` as covered by a row naming `tests/test_x.py`.

### Deviations from the spec — read these

1. **The diff range is `<recorded_at_commit>..<tip>`, not `..HEAD`.** `tip` is the newest
   commit after `recorded_at_commit` whose subject names the item, falling back to `HEAD`.
   When the item is the tip of the branch — the case the packet is written for — the two
   are identical. When it is not, bare `HEAD` attributes every *later* item's files to
   this one: reviewing D-B7 with `..HEAD` reported 30-odd files from D-B8…D-B11 as
   undeclared. The literal spec would have made the section useless in retrospect.
2. **A file named in the item's `## Test plan` counts as declared**, as does the item's own
   detail file, `backlog.md`, `.workflow-state.json`, `SPEC.md` and `docs/megaplan/cycles/`.
   The Test plan is the item's own declaration of which files it touches, and the rest is
   bookkeeping every item edits. Without this the packet flagged every test file in the
   cycle.
3. **Two of the original spec's five Gaps inputs are NOT implemented**, deliberately:
   - *"`Target` paths absent from the diff"* — an item with more than one commit (D-B4 now
     has two) has a `recorded_at_commit` from the latest red only, so paths touched by the
     item's earlier commit fall outside the window and would be reported as untouched.
     It would have produced false gaps, which is the bug this item was reopened to fix.
   - *"acceptance boxes checked but unbacked by evidence"* — has no deterministic meaning
     available offline. The packet lists the boxes and the evidence side by side and lets
     the operator judge, which is this item's stated non-goal ("does not decide").
4. **`## Gaps` already included Scope-bullets-without-a-Test-plan-row** before this
   session, contrary to the amendment's statement that it was unimplemented. The test row
   was missing, and the matcher folded no continuation lines; both are now fixed. Recorded
   because the amendment's premise was inaccurate, not because the work was skipped.

### Red → green, verbatim

`document (pre)` → `red` (three rows failing; state recorded at `86a581a`):

```
$ python scripts/megaplan.py check docs/megaplan/backlog-items/D-B6.md
GATE PASSED — Safe to advance from 'document (pre)' to 'red'.
"failing": [
  "tests/test_review_packet.py::test_diff_section_uses_git_diff_stat_over_the_recorded_range",
  "tests/test_review_packet.py::test_file_changed_outside_target_is_a_gap_and_exits_one",
  "tests/test_review_packet.py::test_snake_case_target_paths_are_not_reported_missing"
]
```

Plus three further rows observed failing before the parser contract changed:

```
FAILED tests/test_mdparse.py::test_parse_metadata_table_keeps_underscores
FAILED tests/test_mdparse.py::test_parse_metadata_table_stripped_is_the_explicitly_named_variant
FAILED tests/test_validate_backlog.py::test_glossary_map_path_with_underscore_resolves
E       AssertionError: ["Glossary file 'docs/megaplan/glossarybilling.md' not found."]
```

`red` → `green` after the fix:

```
$ python scripts/megaplan.py check docs/megaplan/backlog-items/D-B6.md
GATE PASSED — Safe to advance from 'red' to 'green'.
exit=0
```

The `Workflow Step` was reset to `red` for this work, as the amendment required, and
returned to `complete` only once the item met its own spec.

## Traceability

- Related items: D-B3, D-B5.
