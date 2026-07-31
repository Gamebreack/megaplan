# D-B3: Red/green evidence gates; verifier always on

## Metadata

| Field | Value |
|-------|-------|
| ID | D-B3 |
| Status | done |
| Workflow Step | complete |
| Owner | — |
| Verification | TDD |
| Validated-by | operator-authorized 2026-07-31 (agent-transcribed) |
| Wiki-Impact | none |
| Depends on | D-B1 |
| Target | `scripts/verify_workflow.py`, `docs/megaplan/.workflow-state.json`, `templates/backlog-item.md`, `AGENTS.md`, `docs/methodology.md`, `docs/megaplan/adr/002-red-green-observed.md`, `docs/megaplan/glossary.md`, `tests/test_verify_workflow.py`, `tests/test_validate_backlog.py`, `tests/test_install_docs.py` |
| Last updated | 2026-07-31 |

## Outcome

`red` and `green` are enforced by running the test suite live, not by reading prose. An agent cannot enter `green` without megaplan having observed a failing test and then observed that same test pass. The verifier is no longer opt-in.

## Scope

- [x] `document (pre)` → `red`: run resolved test command; require exit non-zero.
- [x] Write `docs/megaplan/.workflow-state.json` on successful red.
- [x] `red` → `green`: re-run test command live; require recorded failing test to pass.
- [x] Resolve test command through `load_custom_verifiers()` falling back to auto-detection.
- [x] Remove `--run-verifier` as a gate switch (test and lint run on every check).
- [x] Node-ID fallback to suite-level with advisory message when node IDs cannot be parsed.
- [x] Replace `Verification: manual` blanket bypass with `Verification: none` pre-declared rule.
- [x] Update `AGENTS.md`, `docs/methodology.md`, `templates/backlog-item.md`.
- [x] Operator decision: `docs/megaplan/.workflow-state.json` is **committed**, not
      ignored — no `.gitignore` rule may match it.
- [x] Document the parallel-agent conflict hazard on that file in `docs/methodology.md`.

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
| Unit | `tests/test_install_docs.py` | No `.gitignore` rule matches `docs/megaplan/.workflow-state.json`. |
| Unit | `tests/test_install_docs.py` | `docs/methodology.md` records the file as committed and names the conflict hazard. |

## Verification & Acceptance Criteria

- [x] Every row in the Test plan exists and passes.
- [x] `grep -n "if run_verifier" scripts/verify_workflow.py` returns nothing.
- [x] `pytest` passes; `ruff check .` clean.
- [x] Status `review` in both files, same commit.

## Notes

- Bootstrapping honesty: Subject to D-B1 gates landed.

### Round-2 `Target` correction (found by `megaplan review D-B3`)

The packet reported three files commit `6e1634e` changed but never declared, two of them
this item's own Traceability deliverables:

| Path | Why it belongs in `Target` |
|---|---|
| `docs/megaplan/adr/002-red-green-observed.md` | this item's Traceability section requires `ADR-002` |
| `docs/megaplan/glossary.md` | same section requires the `red`, `green`, `world-gate`, `declaration-gate` entries |
| `tests/test_validate_backlog.py` | changed by the status/step work, not named by any Test-plan row |

`tests/test_verify_workflow.py` and `tests/test_install_docs.py` are added too; every
Test-plan row names one of them.

### Operator decision — `.workflow-state.json` is committed

Settled by the operator in the round-2 amendments to `cycles/cycle-d.md`: the red/green
evidence is part of the audit trail and D-B6's review packet is specified to read it, so
the file is committed rather than ignored. Accepted cost: **parallel agents will conflict
on it.** Recorded in `docs/methodology.md` (agent-marked, so it reaches `AGENTS.md`).
No `.gitignore` rule matches it — locked by a test.

### `check` demonstrably blocks a fabricated green (cycle exit criterion)

Three transcripts, run against this repo and a scratch repo, verbatim.

**1. `document (pre)` → `red` records the observation.** Only the new failing test was
observed:

```
$ python scripts/megaplan.py check docs/megaplan/backlog-items/D-B3.md
GATE PASSED — Safe to advance from 'document (pre)' to 'red'.

$ python -c "import json; print(json.load(open('docs/megaplan/.workflow-state.json'))['D-B3'])"
{'step': 'red', 'verification': 'tdd', 'test_cmd': 'pytest',
 'failing': ['tests/test_install_docs.py::test_methodology_documents_the_workflow_state_conflict_hazard'],
 'sha': '814474f8f529ab76f7fab24d7a3113e6d91a6230',
 'recorded_at_commit': '814474f8f529ab76f7fab24d7a3113e6d91a6230'}
```

**2. `red` → `green` blocked while the recorded test still failed** (this repo, before
the fix landed):

```
$ python scripts/megaplan.py check docs/megaplan/backlog-items/D-B3.md
GATE BLOCKED — Cannot advance from 'red' to 'green':
  - Gate FAIL: Tests failed for red -> green transition (pytest)
exit=1
```

**3. A hand-edited `.workflow-state.json` cannot fake the pass.** Scratch repo, one
failing test, state file edited by hand to `{"step": "green", "failing": []}`:

```
$ python scripts/verify_workflow.py check docs/megaplan/backlog-items/0-B1.md
GATE BLOCKED — Cannot advance from 'red' to 'green':
  - Gate FAIL: Tests failed for red -> green transition (pytest)
exit=1
```

And with the state file deleted entirely — no red on record:

```
$ python scripts/verify_workflow.py check docs/megaplan/backlog-items/0-B1.md
GATE BLOCKED — Cannot advance from 'red' to 'green':
  - no red recorded for 0-B1 — cannot enter green.
exit=1
```

### Known deviation from the plan's spec (not fixed here)

`cycles/cycle-d.md` specifies that `red` → `green` must "require every recorded failing
node ID to now pass, and no new failures". The shipped gate requires the **whole suite**
to pass, which implies both but is coarser: it also blocks on unrelated pre-existing
failures. Left as-is — narrowing it is a behaviour change, not part of this amendment.

## Traceability

- ADR: `ADR-002: red/green is enforced by observation, not declaration`.
