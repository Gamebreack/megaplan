# C-B3: Unified CLI runner & configurable verifiers

## Metadata

| Field | Value |
|-------|-------|
| ID | C-B3 |
| Status | done |
| Workflow Step | complete |
| Owner | — |
| Verification | TDD |
| Wiki-Impact | none |
| Depends on | C-B1 |
| Target | `scripts/megaplan.py`, `scripts/verify_workflow.py` |
| Last updated | 2026-07-30 |
| Validated-by | pre-D-B5 legacy |

## Outcome

1. A single unified entrypoint `scripts/megaplan.py` (installed as `scripts/megaplan/megaplan.py`) exposing subcommands: `init`, `check`, `next`, `status`, `selftest`.
2. Verifier commands support custom overrides in `megaplan.md` or `.megaplan.json`.
3. `verify_workflow.py --selftest` passes when dogfooding inside the framework repo itself.

## Scope

- [x] Implement `scripts/megaplan.py` CLI runner with subcommands: `init`, `check`, `next`, `status`, `selftest`.
- [x] Support custom test/lint command overrides in `.megaplan.json` or `megaplan.md` for Layer 2 gates.
- [x] Fix framework `--selftest` detection and `.integrity-manifest.json` generation.

## Test plan

| Level | File | Intent |
|-------|------|--------|
| Unit | `tests/test_verify_workflow.py` | Verify CLI subcommands and framework `--selftest`. |

## Verification & Acceptance Criteria

- [x] `python scripts/megaplan/megaplan.py check docs/megaplan/backlog-items/C-B3.md` gate passes.
- [x] `pytest` passes cleanly.
