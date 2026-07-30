# D-B3: Red/green evidence gates; verifier always on

## Metadata

| Field | Value |
|-------|-------|
| ID | D-B3 |
| Status | pending |
| Workflow Step | document (pre) |
| Owner | — |
| Verification | TDD |
| Wiki-Impact | none |
| Depends on | D-B1 |
| Target | `scripts/verify_workflow.py`, `docs/megaplan/.workflow-state.json`, `templates/backlog-item.md`, `AGENTS.md`, `docs/methodology.md` |
| Last updated | 2026-07-30 |

## Outcome

`red` and `green` are enforced by running the test suite live, not by reading prose. An agent cannot enter `green` without megaplan having observed a failing test and then observed that same test pass. The verifier is no longer opt-in.

## Scope

- [ ] `document (pre)` → `red`: run resolved test command; require exit non-zero.
- [ ] Write `docs/megaplan/.workflow-state.json` on successful red.
- [ ] `red` → `green`: re-run test command live; require recorded failing test to pass.
- [ ] Resolve test command through `load_custom_verifiers()` falling back to auto-detection.
- [ ] Remove `--run-verifier` as a gate switch (test and lint run on every check).
- [ ] Node-ID fallback to suite-level with advisory message when node IDs cannot be parsed.
- [ ] Replace `Verification: manual` blanket bypass with `Verification: none` pre-declared rule.
- [ ] Update `AGENTS.md`, `docs/methodology.md`, `templates/backlog-item.md`.

## Non-goals

- Enforcing test quality or coverage.
- Refactor detection at blue step.

## Test plan

| Level | File | Intent |
|-------|------|--------|
| Unit | `tests/test_verify_workflow.py` | `document (pre)` → `red` blocks when the suite passes. |
| Unit | `tests/test_verify_workflow.py` | `document (pre)` → `red` succeeds on a failing suite and writes `.workflow-state.json`. |
| Unit | `tests/test_verify_workflow.py` | `red` → `green` blocks when no red record exists for the item. |
| Unit | `tests/test_verify_workflow.py` | `red` → `green` blocks when a recorded failing test still fails. |
| Unit | `tests/test_verify_workflow.py` | `red` → `green` blocks when a new test failure appeared since red. |
| Unit | `tests/test_verify_workflow.py` | `red` → `green` passes when exactly the recorded tests now pass. |
| Unit | `tests/test_verify_workflow.py` | Hand-edited `.workflow-state.json` green status cannot fake live pass check. |
| Unit | `tests/test_verify_workflow.py` | Custom test command from `.megaplan.json` is used. |
| Unit | `tests/test_verify_workflow.py` | Unparseable runner output degrades to suite-level with advisory. |
| Unit | `tests/test_verify_workflow.py` | `Verification: none` added after red is rejected. |
| Unit | `tests/test_verify_workflow.py` | `Verification: none` without populated `## Notes` is rejected. |
| Unit | `tests/test_verify_workflow.py` | `check` runs verifier without `--run-verifier`; flag emits warning. |

## Verification & Acceptance Criteria

- [ ] Every row in the Test plan exists and passes.
- [ ] `grep -n "if run_verifier" scripts/verify_workflow.py` returns nothing.
- [ ] `pytest` passes; `ruff check .` clean.
- [ ] Status `review` in both files, same commit.

## Traceability

- ADR: `ADR-002: red/green is enforced by observation, not declaration`.
