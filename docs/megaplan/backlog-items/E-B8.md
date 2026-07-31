# E-B8: the hook runs the gate; validation is read-only; a timeout is not a failure

## Metadata

| Field | Value |
|-------|-------|
| ID | E-B8 |
| Status | pending |
| Workflow Step | document (pre) |
| Owner | — |
| Verification | TDD |
| Depends on | E-B1 |
| Target | `scripts/validate_backlog.py`, `scripts/verify_workflow.py`, `tests/test_validate_backlog.py`, `tests/test_verify_workflow.py`, `docs/methodology.md` |
| Last updated | 2026-07-31 |
| Validated-by | — |

## Outcome

Validating the record does not execute the project — and the pre-commit hook runs the real
gate instead of getting test execution as an accidental side effect of validation. A commit
proves *more* than it does today, not less. The recursion, the per-commit cost hidden inside
a validator, and the timeout-reported-as-failure all go away.

**Operator decision, 2026-07-31.** Offered three routes — accept a weaker hook, have the hook
run `check`, or fix only the timeout reporting — the operator chose **the hook runs `check`**,
accepting that every commit gets slower.

## Why the naive version of this is wrong

"Run the suite on every commit" fails at `red`, where the suite is *supposed* to fail. The
step gate already encodes what each step expects, which is exactly why the hook must invoke
`check` — the gate — rather than the test command directly.

## Live evidence, 2026-07-31

While closing Cycle D, twelve consecutive commits landed on a **red suite**. Every one passed
the pre-commit hook, because the hook runs `validate_backlog`, and no item was `in-progress`,
so nothing executed the tests. The breakage was found only because the reviewer ran `pytest`
by hand afterwards. This item is the fix for that, and the scenario is a required test.

## Scope

- [ ] `validate_tree` checks the record only. Remove the workflow-gate execution from the
      `in-progress` branch. Validation becomes a pure function of the files — which is what
      makes it safe to call from a test, from the hook, and from itself.
- [ ] The pre-commit hook runs **`megaplan check`** for the active item, in addition to
      `validate_backlog --all`. The gate is invoked deliberately, at a defined point, with
      its own error messages — not reached sideways through a validator.
- [ ] **When no item is `in-progress`**, the hook still requires the project's test suite to
      pass. This is the case that let twelve red commits through on 2026-07-31, and it is the
      only part of this item that is not a straight refactor.
- [ ] **When more than one item is `in-progress`**, check each. Define and document the
      behaviour rather than leaving it to whichever the walker finds first.
- [ ] `run_command` distinguishes a timeout from a non-zero exit. A timeout reports
      `test command timed out after <n>s` and never `Tests failed`. A false failure that
      names the wrong cause is worse than no check.
- [ ] Make the timeout configurable alongside the test command, with the current 120s as the
      default. Measured in `D-B12`: a 15.6-second validation took 120.1 seconds and failed.
- [ ] **Record the cost honestly** in `docs/methodology.md`: every commit now runs the suite,
      and on a large project that is seconds to minutes. `[megaplan skip]` remains the
      documented hatch, and the configurable timeout is the documented adjustment. Do not
      add a second, quieter bypass.

## Non-goals

- Changing what `megaplan check` asserts at any step.
- Raising the default timeout without making it configurable.
- A `--no-verify`-style bypass beyond the existing `[megaplan skip]`.

## Test plan

| Level | File | Intent |
|-------|------|--------|
| Unit | `tests/test_validate_backlog.py` | `validate_tree` on an `in-progress` item runs no subprocess. |
| Unit | `tests/test_validate_backlog.py` | A test that validates its own repo does not recurse. |
| Unit | `tests/test_setup_hooks.py` | The pre-commit hook invokes `check` for an `in-progress` item and blocks when the gate fails. |
| Unit | `tests/test_setup_hooks.py` | With an item at `red`, a legitimately failing suite does **not** block the commit. |
| Unit | `tests/test_setup_hooks.py` | **Regression for 2026-07-31**: with no item `in-progress` and a failing suite, the commit is blocked. |
| Unit | `tests/test_setup_hooks.py` | Two `in-progress` items: both are checked, per the documented behaviour. |
| Unit | `tests/test_verify_workflow.py` | A timed-out command reports a timeout, not a test failure. |
| Unit | `tests/test_verify_workflow.py` | The timeout is read from configuration, default 120s. |
| Unit | `tests/test_install_docs.py` | `docs/methodology.md` records the per-commit cost and the hatch. |

## Verification & Acceptance Criteria

- [ ] `time python scripts/validate_backlog.py .` with an `in-progress` item runs no
      subprocess and completes in well under the old 120s. Paste both timings.
- [ ] Reproduce 2026-07-31: break a test, commit with no item `in-progress`, and show the
      hook refusing. Paste the transcript.
- [ ] Show a commit at `red` with a failing suite still succeeding. Paste that too — this is
      the case the naive design gets wrong.
- [ ] `pytest` passes; `ruff check .` clean; `compile_agents.py --check` clean.
- [ ] Status `review` in both files, same commit.

## Traceability

- Fixes: `D-B3.B4` (medium). Filed by `D-B12`.
- Also closes the hole that let twelve red commits land on 2026-07-31, which was not among
  the ten filed bugs because it was created by the validation itself.

## Notes

[Free-form context, hardening concerns, migration notes, known drift]
