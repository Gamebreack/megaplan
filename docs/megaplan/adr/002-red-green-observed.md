# ADR-002: Red/green is enforced by observation, not declaration

## Context

In Megaplan v1 and v2 prior to Cycle D, the transition from `document (pre)` to `red` and `red` to `green` was checked by reading prose in the B-item detail file (`## Test plan` section). The framework never executed tests at `red`, nor did it observe a test failing and then passing. Consequently, agents could skip writing failing tests or mark items green without running tests.

## Decision

The `red` and `green` workflow steps are now enforced by live test execution:
1. `document (pre)` → `red` requires executing the resolved test command and observing a **non-zero exit code** (failing test). Upon observing a failing test, Megaplan records the failure event and node IDs in `docs/megaplan/.workflow-state.json`.
2. `red` → `green` requires a recorded `red` state for the item and re-running the test command **live**, observing a zero exit code (passing test).
3. The `--run-verifier` flag is deprecated; test and lint verifiers run automatically on workflow checks.
4. The blanket `Verification: manual` bypass is replaced by a narrow `Verification: none` escape hatch, which must be declared during `document (pre)` before red and requires documented manual validation output in `## Notes`.

## Consequences

- Agents can no longer fake TDD or advance to green without a live test pass.
- Workflow checks run tests live, ensuring actual codebase state matches claimed status.
- Re-opening an item requires re-recording the red/green loop.
