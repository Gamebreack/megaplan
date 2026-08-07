# E-B8: validation is read-only; a timeout is not a failure

## Metadata

| Field | Value |
|-------|-------|
| ID | E-B8 |
| Status | review |
| Workflow Step | document (post) |
| Owner | — |
| Verification | TDD |
| Depends on | E-B1 |
| Target | `scripts/validate_backlog.py`, `scripts/verify_workflow.py`, `tests/test_validate_backlog.py`, `tests/test_verify_workflow.py` |
| Last updated | 2026-08-07 |
| Validated-by | — |

## Outcome

Validating the record does not execute the project, and a timeout is reported as a timeout.
The recursion, the per-commit cost hidden inside a validator, and the
timeout-reported-as-failure all go away.

**Rescoped 2026-08-07.** This item originally also carried "the pre-commit hook runs the
gate". That half is now `E-B15`, with `E-B14` (a pre-commit bypass) as its prerequisite. The
split is explained in `E-B15`'s *Why this is deferred*; in short, the hook half must be
written against the final shape of `check_step_gate`, and shipping it before a bypass exists
would force the next cycle onto `--no-verify` and leave it unaudited.

What remains here is the part that survives every planned change to the gate machinery, and
it is a straight refactor plus a bug fix.

**Operator decision, 2026-07-31.** Offered three routes — accept a weaker hook, have the hook
run `check`, or fix only the timeout reporting — the operator chose **the hook runs `check`**.
That decision stands; it is carried by `E-B15`, not withdrawn.

## Live evidence, 2026-07-31

While closing Cycle D, twelve consecutive commits landed on a **red suite**. Every one passed
the pre-commit hook, because the hook runs `validate_backlog`, and no item was `in-progress`,
so nothing executed the tests. The breakage was found only because the reviewer ran `pytest`
by hand afterwards. **`E-B15` is the fix for that.** This item removes the accidental
mechanism that made it confusing — validation quietly executing the suite as a side effect.

## Scope

- [x] `validate_tree` checks the record only. Remove the workflow-gate execution from the
      `in-progress` branch. Validation becomes a pure function of the files — which is what
      makes it safe to call from a test, from the hook, and from itself.
- [x] `run_command` distinguishes a timeout from a non-zero exit. A timeout reports
      `test command timed out after <n>s` and never `Tests failed`. A false failure that
      names the wrong cause is worse than no check.
- [x] Make the timeout configurable alongside the test command, with the current 120s as the
      default. Measured in `D-B12`: a 15.6-second validation took 120.1 seconds and failed.

## Non-goals

- Changing what `megaplan check` asserts at any step.
- Raising the default timeout without making it configurable.
- Making the pre-commit hook run the gate — `E-B15`.
- Adding a bypass of any kind — `E-B14`.

## Test plan

| Level | File | Intent |
|-------|------|--------|
| Unit | `tests/test_validate_backlog.py` | `validate_tree` on an `in-progress` item runs no subprocess. |
| Unit | `tests/test_verify_workflow.py` | A timed-out command reports a timeout, not a test failure. |
| Unit | `tests/test_verify_workflow.py` | The timeout is read from configuration, default 120s. |

## Verification & Acceptance Criteria

- [x] `time python scripts/validate_backlog.py .` with an `in-progress` item runs no
      subprocess and completes in well under the old 120s.

      ```
      $ time python scripts/validate_backlog.py . --all     # E-B8 at in-progress
      Backlog validation passed successfully in 2 tree(s).
      real    0m0.057s
      ```

      `D-B12` measured the same validation at **120.1s** (a 15.6s suite hitting the 120s
      cap and reported as `Tests failed`). 0.057s vs 120.1s — the subprocess is gone.

- [x] A command that exceeds the timeout produces a message naming the timeout and its
      duration, and never the words `Tests failed`.

      ```
      >>> vw.get_configured_timeout(d)          # .megaplan.json {"verifiers":{"timeout":1}}
      1.0
      >>> vw.run_command_full('sleep 5', cwd=d)
      (False, '', 'test command timed out after 1s', -2)   # -2 == TIMEOUT_RETURNCODE
      >>> vw.get_configured_timeout(unconfigured_dir)
      120.0
      ```

- [x] `pytest` passes (239 passed, 1 skipped); `ruff check .` clean;
      `compile_agents.py --check` clean.
- [x] Status `review` in both files, same commit.

## Traceability

- Fixes: `D-B3.B4` (medium). Filed by `D-B12`.
- Split 2026-08-07: the hook half became `E-B15`, blocked by new item `E-B14`.
- The twelve-red-commit hole of 2026-07-31 is closed by `E-B15`, not by this item.

## Bugs

| ID | Severity | Symptom | Cause | Status |
|----|----------|---------|-------|--------|
| `E-B8.B1` | low | A timeout inside `check_layer2_verifier` is still reported as `Layer 2 Stage 1 FAIL: Tests failed` / `Stage 2 FAIL: Lint/static analysis failed` — the same false cause this item fixed at the `red -> green` site. | `check_layer2_verifier` (`verify_workflow.py:297,314`) calls `run_command`, which drops the return code, so it cannot see `TIMEOUT_RETURNCODE`. | open |

**Filed, not fixed, deliberately.** Cycle E operating rule 5 says a bug is fixed at its class,
not its instance — so this belongs in `E-B8`'s scope. It was found during `blue`, after the
red record was taken. Rather than widen a green item's behaviour without a failing test
first (or silently reword the criterion, which rule 6 forbids), it is filed with its exact
reproduction and fixed as its own red-green item. `describe_command_failure` — extracted
during this item's `blue` — is the seam it plugs into: the fix is to switch both call sites
to `run_command_full` and route their messages through it.

## Notes

**On the original scope's claim about the hatch.** The item as first written stated that
"`[megaplan skip]` remains the documented hatch" for the per-commit test cost. That was false:
`SKIP_TOKEN` is read only by `check_commit_msg` (`validate_backlog.py:387`), and the generated
pre-commit script (`setup_hooks.py:13-60`) has no skip handling at all. The error is recorded
here rather than quietly corrected, and `E-B14` exists to make the claim true before `E-B15`
relies on it.
