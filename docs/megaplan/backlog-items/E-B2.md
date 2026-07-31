# E-B2: every module the CLI imports is installed

## Metadata

| Field | Value |
|-------|-------|
| ID | E-B2 |
| Status | pending |
| Workflow Step | document (pre) |
| Owner | — |
| Verification | TDD |
| Depends on | E-B1 |
| Target | `scripts/bootstrap.py`, `tests/test_bootstrap.py`, `tests/test_smoke_end_to_end.py` |
| Last updated | 2026-07-31 |
| Validated-by | — |

## Outcome

`megaplan review` runs in an installed project. More importantly, **a script that the CLI
imports but the bootstrap does not install becomes impossible to ship again** — the class,
not the instance.

## Scope

- [ ] Add `review_packet.py` to the bootstrap's `SCRIPT_FILES`.
- [ ] **The class fix**: a test that walks every module reachable by import from
      `scripts/megaplan.py` (including lazy imports inside functions) and asserts each one
      appears in `SCRIPT_FILES`. `megaplan.py review` imports `review_packet` lazily, which is
      precisely why nothing failed until a real install ran the command — a test that only
      checks top-level imports would not have caught this and must not be what is written.
- [ ] Un-skip or delete `tests/test_bootstrap.py:331` if the same walk now covers it; if it
      is genuinely a separate concern, say so in `## Notes` rather than leaving a skip whose
      message says "file a bug".
- [ ] Extend the smoke test's CLI surface sweep so `review` is asserted to succeed, not
      merely to run. It currently records the traceback as a finding.

## Non-goals

- Any change to `review_packet.py` itself.
- Restructuring `scripts/` into a package.

## Test plan

| Level | File | Intent |
|-------|------|--------|
| Unit | `tests/test_bootstrap.py` | Every module reachable from `megaplan.py`, lazy imports included, is in `SCRIPT_FILES`. |
| Unit | `tests/test_bootstrap.py` | Regression: removing `review_packet.py` from `SCRIPT_FILES` makes that test fail. |
| Integration | `tests/test_smoke_end_to_end.py` | `megaplan.py review <item>` exits 0 in the installed project and prints all five sections. |
| Integration | `tests/test_smoke_end_to_end.py` | `test_finding_review_packet_is_not_installed_by_the_bootstrap` is inverted or removed, and the change is explained in `## Notes`. |

## Verification & Acceptance Criteria

- [ ] In a fresh install, `python scripts/megaplan/megaplan.py review <item>` exits 0 with no
      traceback. Paste the transcript.
- [ ] The import walk covers lazy imports — demonstrate by adding a throwaway lazy import in
      a scratch branch and showing the test fails. Describe the demonstration in `## Notes`.
- [ ] `pytest` passes; `ruff check .` clean; `compile_agents.py --check` clean.
- [ ] Status `review` in both files, same commit.

## Traceability

- Fixes: `D-B6.B2` (high). Filed by `D-B12`.
- Root cause is a gap in `D-B6`'s specification — the reviewer's — which never said the new
  script had to be installed. Recorded here because three of Cycle D's high-severity defects
  trace to reviewer specs, which is the argument for `E-B10`'s spec-review discipline.

## Notes

[Free-form context, hardening concerns, migration notes, known drift]
