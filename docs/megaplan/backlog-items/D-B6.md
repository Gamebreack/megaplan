# D-B6: megaplan review — the operator's review packet

## Metadata

| Field | Value |
|-------|-------|
| ID | D-B6 |
| Status | pending |
| Workflow Step | document (pre) |
| Owner | — |
| Verification | TDD |
| Wiki-Impact | none |
| Depends on | D-B3, D-B5 |
| Target | `scripts/megaplan.py`, `scripts/review_packet.py` |
| Last updated | 2026-07-30 |

## Outcome

`megaplan.py review <item>` prints everything the operator needs to accept or reject an item in one pass.

## Scope

- [ ] `review <item>` prints Claims, Evidence, Diff, Checks, and Gaps.
- [ ] Exit 0 when Gaps section is empty, exit 1 when Gaps is non-empty.
- [ ] `--format md` option for thread pasting.

## Non-goals

- Rendering an automated decision or LLM inference.

## Test plan

| Level | File | Intent |
|-------|------|--------|
| Unit | `tests/test_review_packet.py` | Clean item produces empty Gaps and exit 0. |
| Unit | `tests/test_review_packet.py` | File changed outside `Target` appears in Gaps; exit 1. |
| Unit | `tests/test_review_packet.py` | Scope bullet with no Test plan row appears in Gaps. |
| Unit | `tests/test_review_packet.py` | Missing `Target` path appears in Gaps. |
| Unit | `tests/test_review_packet.py` | Absent `.workflow-state.json` entry is reported cleanly. |
| Regression | `tests/test_review_packet.py` | Run against C-B4 at 6d3e879: Gaps names non-existent `examples/todo-app`. |

## Verification & Acceptance Criteria

- [ ] C-B4 regression test proves review packet catches real Cycle C defect.
- [ ] `pytest` passes; `ruff check .` clean.
- [ ] Status `review` in both files, same commit.
