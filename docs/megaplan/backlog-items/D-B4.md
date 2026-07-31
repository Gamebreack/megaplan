# D-B4: Claim gates — checkboxes and Target paths

## Metadata

| Field | Value |
|-------|-------|
| ID | D-B4 |
| Status | done |
| Workflow Step | complete |
| Owner | — |
| Verification | TDD |
| Validated-by | operator-authorized 2026-07-31 (agent-transcribed) |
| Wiki-Impact | none |
| Depends on | D-B1 |
| Target | scripts/verify_workflow.py, scripts/compile_spec.py, templates/backlog-item.md, docs/methodology.md, AGENTS.md, tests/test_verify_workflow.py, tests/test_install_docs.py |
| Last updated | 2026-07-31 |

## Outcome

An item cannot reach the final step with unchecked scope boxes, a missing acceptance-criteria section, or `Target` paths that do not exist on disk.

## Scope

- [x] `document (post)` → `COMPLETE`: every checkbox under Scope and Verification & Acceptance Criteria must be `[x]`.
- [x] Both `## Scope` and `## Verification & Acceptance Criteria` sections must exist.
- [x] Every path in `Target` metadata must exist on disk.
- [x] `compile_spec.py` must fail when acceptance criteria section is missing.

Amendment (round 2 — a defect in the reviewer's original spec, not in the implementation):

- [x] A `Target` entry prefixed `-` means **must NOT exist**; the gate asserts absence and
      reports `Target path should have been deleted but still exists: <p>`. A path present
      on disk but git-ignored counts as absent — it is not in the repo.
- [x] A plain `Target` path that is missing degrades from block to **warning** when git
      shows it was deleted by a commit naming a *different* B-item, so a later item
      cannot retroactively break a closed one. The message names the commit.
- [x] Document the `-` prefix in `templates/backlog-item.md` and `docs/methodology.md`.

## Non-goals

- Judging whether a checked box is true (handled by operator review in D-B5/D-B6).

## Test plan

| Level | File | Intent |
|-------|------|--------|
| Unit | `tests/test_verify_workflow.py` | One unchecked Scope box blocks COMPLETE; message quotes the line. |
| Unit | `tests/test_verify_workflow.py` | Missing `## Verification & Acceptance Criteria` blocks COMPLETE. |
| Unit | `tests/test_verify_workflow.py` | A non-existent `Target` path blocks COMPLETE and is named. |
| Unit | `tests/test_verify_workflow.py` | Multi-path, backtick-quoted `Target` parses; all-present passes. |
| Unit | `tests/test_compile_spec.py` | An item with no acceptance criteria makes `compile_spec` exit non-zero. |
| Unit | `tests/test_verify_workflow.py` | `-path` passes when the path is gone. |
| Unit | `tests/test_verify_workflow.py` | `-path` blocks when the path still exists, quoting the deletion message. |
| Unit | `tests/test_verify_workflow.py` | `-path` treats a git-ignored leftover as absent. |
| Regression | `tests/test_verify_workflow.py` | The D-B7/D-B8 ordering hazard: a path deleted by another item's commit warns instead of blocking. |
| Unit | `tests/test_verify_workflow.py` | A path deleted by the item's *own* commit still blocks — use the `-` prefix. |
| Unit | `tests/test_install_docs.py` | `templates/backlog-item.md` and `docs/methodology.md` document the `-` prefix. |
| Regression | `tests/test_verify_workflow.py` | Each of C-B1…C-B5 as they were at commit `6d3e879` is rejected by these gates. |
| Unit | `tests/test_verify_workflow.py` | The same gates pass against the current D-B4 content. |

## Verification & Acceptance Criteria

- [x] The regression test above fails against `6d3e879` content and passes against current.
- [x] `pytest` passes; `ruff check .` clean.
- [x] Status `review` in both files, same commit.

## Notes

- Bootstrapping honesty: Subject to D-B3 gates (which are now landed).
- Known pre-existing bug: `parse_metadata_table` strips underscores from values via `re.sub(r"[*_`]", "")`. This means Target paths containing underscores are silently mangled. Not fixed here (Rule 1: no new features). Filed for a future cycle.
  **Update:** fixed for this gate as `D-B4.B1` (raw read of the `Target` row), and the
  parser's *contract* was changed under `D-B6.B1` so the safe variant is the default.

### The plan's regression row and criterion were missing from this item

`cycles/cycle-d.md` gives D-B4 a `Regression` Test-plan row ("Each of C-B1…C-B5 as they
were at commit `6d3e879` is rejected by these gates") and an acceptance criterion ("fails
against `6d3e879` content and passes against current"). **Neither reached this item file
when it was first written**, and no such test existed — `grep -rn 6d3e879 tests/` found
regression tests for D-B6, D-B10 and D-B11 only, which is three of the four the cycle exit
criteria name. Both are now restored and the test is written, parametrised over all five
Cycle C items:

```
$ pytest tests/test_verify_workflow.py -k "6d3e879 or same_gates_pass"
6 passed, 45 deselected
```

It is a two-sided test, which is what the criterion asks for: the five historical items
must be **rejected** (C-B4 additionally by name — `examples/todo-app`), and the current
D-B4 content must **pass** the same gate. There is no red-then-green for it: the gates it
exercises were delivered in this item's first commit, and the assertion that old content
fails is the evidence. Recorded as such rather than presented as TDD.

### Round-2 amendment — `Target` had no story for deletions

The reviewer recorded this as a defect in the **original spec**, not in the
implementation: "every path in `Target` must exist on disk" has no answer for an item
whose deliverable *is* a deletion (D-B2, D-B7, D-B8 all delete files), nor for an
earlier item's `Target` invalidated by a later one.

Both mechanisms from the amendment are implemented, not just the fallback:

| Case | Behaviour |
|---|---|
| `-path`, path gone | passes — the deletion is the deliverable |
| `-path`, path still present and tracked | **blocks**: `Target path should have been deleted but still exists: <p>` |
| `-path`, path present but git-ignored | passes — a git-ignored path is not in the repo (this is D-B2's `scripts/megaplan/`, where a local bootstrap install may sit) |
| plain `path` missing, deleted by a commit naming a *different* B-item | **warning** on stderr, not a block — the D-B7/D-B8 ordering hazard |
| plain `path` missing, deleted by this item's own commit | blocks — declare it with `-` |

The amendment's first preference was to evaluate `Target` against the item's own
`recorded_at_commit`…`HEAD` window. That was **not** implemented; the amendment's stated
fallback was. Reason: the window is only available for items that have a
`.workflow-state.json` entry, which D-B1…D-B5 do not, so the window rule would have been
silently inert for exactly the items it was meant to protect. The commit-naming rule works
from git history alone and needs no recorded state. Recorded here as a deviation rather
than presented as the primary mechanism.

Red evidence: five of the six new rows failed before the change —
`test_target_deletion_prefix_is_documented_for_authors`,
`test_deletion_prefixed_target_passes_when_the_path_is_gone`,
`test_deletion_prefixed_target_blocks_when_the_path_still_exists`,
`test_deletion_prefixed_target_treats_a_gitignored_leftover_as_absent`,
`test_target_deleted_by_a_later_item_warns_instead_of_blocking`. The sixth
(`..._own_commit_still_blocks`) is a guard that passed on both sides by construction and
is called out here rather than claimed as red.

## Traceability

- Pedigree: C-B1…C-B5 — 22 unchecked boxes on items marked `done`.
