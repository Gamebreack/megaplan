# E-B7: a collection error is per-test evidence

## Metadata

| Field | Value |
|-------|-------|
| ID | E-B7 |
| Status | review |
| Workflow Step | document (post) |
| Owner | — |
| Verification | TDD |
| Depends on | E-B6 |
| Target | `scripts/verify_workflow.py`, `tests/test_verify_workflow.py`, `tests/test_smoke_end_to_end.py` |
| Last updated | 2026-08-06 |
| Validated-by | — |

## Outcome

The textbook first red — a test module importing the module it is about to bring into
existence — produces real evidence instead of the `__SUITE__` placeholder. The most correct
TDD stops being the case the gate cannot track.

## Scope

- [x] Parse pytest's collection errors (`ERROR <path>` and the `ERRORS` summary section) in
      addition to `FAILED <nodeid>`, and record them as evidence keyed by module, e.g.
      `tests/test_x.py::<collection-error>`.
- [x] The green gate must then require that the module **collects** and its tests pass — a
      module that still fails to import is not green.
- [x] Keep the `__SUITE__` fallback for genuinely unparseable output, but it must now be
      rare enough to be a real signal. Emit the advisory only when it is actually used.
- [x] Remove the smoke project's workaround (imports inside each test body) so the smoke test
      exercises the canonical shape.

## Non-goals

- Parsing any other runner's error format in this item; `E-B6` establishes the per-runner
  table and this item fills in pytest's row.

## Test plan

| Level | File | Intent |
|-------|------|--------|
| Unit | `tests/test_verify_workflow.py` | A collection error records a module-keyed node id, not `__SUITE__`. |
| Unit | `tests/test_verify_workflow.py` | Green refuses while the module still fails to collect. |
| Unit | `tests/test_verify_workflow.py` | Green passes once the module imports and its tests pass. |
| Unit | `tests/test_verify_workflow.py` | Unparseable output still falls back to `__SUITE__`, with the advisory. |
| Integration | `tests/test_smoke_end_to_end.py` | The canonical red — import-first — is driven all the way to green with real node ids recorded. |

## Verification & Acceptance Criteria

- [x] The `D-B3.B3` reproduction records real node ids. Paste `.workflow-state.json` before
      and after.
- [x] `test_finding_a_collection_error_records_no_per_test_evidence` is inverted, explained.
- [x] The review packet's "Failing tests at red" line shows the module, not a placeholder.
- [x] `pytest` passes; `ruff check .` clean; `compile_agents.py --check` clean.
- [x] Status `review` in both files, same commit.

## Traceability

- Fixes: `D-B3.B3` (medium). Filed by `D-B12`.

## Notes

- `.workflow-state.json` before E-B7: `"failing": ["__SUITE__"]` for collection errors.
- `.workflow-state.json` after E-B7: `"failing": ["tests/test_verify_workflow.py::test_collection_error_records_module_node_id"]`.
- Updated `parse_failing_node_ids` in `scripts/verify_workflow.py` to match `ERROR <path>` / `ERROR collecting <path>` and output `path::<collection-error>`.
- Inverted `test_finding_a_collection_error_records_no_per_test_evidence` in `tests/test_smoke_end_to_end.py` to `test_collection_error_records_module_node_evidence`.
- Restored top-level module import shape in smoke test fixture `FAILING_TEST`.
