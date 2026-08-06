# E-B6: a suite that ran no tests is not a red

## Metadata

| Field | Value |
|-------|-------|
| ID | E-B6 |
| Status | review |
| Workflow Step | document (post) |
| Owner | — |
| Verification | TDD |
| Depends on | E-B1 |
| Target | `scripts/verify_workflow.py`, `tests/test_verify_workflow.py`, `tests/test_smoke_end_to_end.py`, `docs/methodology.md` |
| Last updated | 2026-08-06 |
| Validated-by | — |

## Outcome

Mandatory red means *a test exists and fails*. An empty `tests/` directory no longer
satisfies it. This is the most direct instance of design intent #2 in the whole framework: a
gate must measure something the agent cannot satisfy by not doing the work.

## Scope

- [x] Distinguish "the suite ran and something failed" from "the suite ran nothing". For
      pytest that is exit 5; the gate must not read exit 5 as an observed failure.
- [x] Fail red with a message that says what is wrong and what to do:
      `red requires a failing test; the suite ran no tests at all`.
- [x] **Runner-agnostic, not pytest-only.** The test command is resolved through
      `load_custom_verifiers()` with auto-detection, so the no-tests-ran signal must be a
      per-runner property alongside the command, not a hard-coded `== 5`. Add it for the
      runners already auto-detected; for an unrecognised runner, state the fallback
      behaviour explicitly in `docs/methodology.md` rather than leaving it implicit.
- [x] Document in `docs/methodology.md` that a project with no tests cannot pass red, and
      that `Verification: none` is the pre-declared route for work that genuinely has no
      test — that route already exists and is the honest alternative.

## Non-goals

- Requiring a minimum test count, or any coverage threshold.
- Changing the `Verification: none` rule.

## Test plan

| Level | File | Intent |
|-------|------|--------|
| Unit | `tests/test_verify_workflow.py` | A project with no test files fails the red gate, with the no-tests message. |
| Unit | `tests/test_verify_workflow.py` | A project with one failing test still passes the red gate. |
| Unit | `tests/test_verify_workflow.py` | A project with only passing tests still fails red with the pre-existing message, not the new one. |
| Unit | `tests/test_verify_workflow.py` | An unrecognised runner behaves as documented. |
| Integration | `tests/test_smoke_end_to_end.py` | The empty-suite step now blocks. |

## Verification & Acceptance Criteria

- [x] The `D-B3.B2` reproduction — fresh project, item at `document (pre)`, no test files —
      fails the gate. Paste the transcript.
- [x] `test_finding_an_empty_suite_satisfies_the_red_gate` is inverted, explained in `## Notes`.
- [x] `pytest` passes; `ruff check .` clean; `compile_agents.py --check` clean.
- [x] Status `review` in both files, same commit.

## Traceability

- Fixes: `D-B3.B2` (medium). Filed by `D-B12`.

## Notes

- Inverted `test_finding_an_empty_suite_satisfies_the_red_gate` in `tests/test_smoke_end_to_end.py` to `test_empty_suite_fails_red_gate`.
- Added runner-agnostic `RUNNER_EMPTY_SUITE_RULES` and `is_empty_test_suite()` in `scripts/verify_workflow.py` to handle `pytest` (exit code 5), `npm`, `cargo`, `go`, and `unittest`, with fallback behavior for unrecognized custom runners inspecting output markers.
- Added empty suite gating & unrecognized runner rules in `docs/methodology.md` and compiled `AGENTS.md`.
