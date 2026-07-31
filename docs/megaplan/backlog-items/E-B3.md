# E-B3: the integrity manifest hashes what the framework owns

## Metadata

| Field | Value |
|-------|-------|
| ID | E-B3 |
| Status | pending |
| Workflow Step | document (pre) |
| Owner | — |
| Verification | TDD |
| Depends on | E-B1 |
| Target | `scripts/bootstrap.py`, `scripts/verify_workflow.py`, `tests/test_bootstrap.py`, `tests/test_smoke_end_to_end.py`, `README.md`, `docs/methodology.md` |
| Last updated | 2026-07-31 |
| Validated-by | — |

## Outcome

`megaplan selftest` stays green through normal use and goes red only when something the user
does not own has changed. The trust check reports tampering; it stops reporting authorship.

## Scope

- [ ] Split the manifest into **framework-owned** files, which are hashed, and
      **user-owned** files, which are recorded as *present* and not hashed.
- [ ] Framework-owned = `scripts/megaplan/*.py` and the two git hooks. That is exactly the
      signal `B-B2` was built for — the bug report's own words are "the real signal (a
      tampered *script* or hook) is lost in the noise".
- [ ] User-owned = everything under `docs/megaplan/` and every laid-out template. The
      bootstrap's own "Next steps" instructs the user to edit `backlog.md`, `glossary.md` and
      `megaplan.md`; hashing files you have just told someone to edit guarantees a false
      alarm.
- [ ] `AGENTS.md` and `docs/methodology.md` are **user-owned**, not framework-owned, despite
      `AGENTS.md` being generated: a project may legitimately edit the methodology and
      regenerate. Their integrity is already covered by `D-B9`'s freshness gate, which is the
      right tool and is not duplicated here.
- [ ] A missing user-owned file is still an error — presence is checked, content is not.
- [ ] Update the README's description of what `selftest` proves. It currently over-claims.

## Non-goals

- Signing, checksums-of-checksums, or any cryptographic identity.
- A `--strict` mode that hashes everything. If the noisy check is worth keeping, it is worth
  keeping on by default; if it is not, it is not worth an option.

## Test plan

| Level | File | Intent |
|-------|------|--------|
| Unit | `tests/test_bootstrap.py` | The manifest contains hashes for scripts and hooks, and presence entries for `docs/megaplan/` files. |
| Unit | `tests/test_bootstrap.py` | Editing `docs/megaplan/backlog.md` after install leaves `selftest` passing. |
| Unit | `tests/test_bootstrap.py` | Editing an installed script makes `selftest` fail and names the file. |
| Unit | `tests/test_bootstrap.py` | Deleting a user-owned file makes `selftest` fail on absence. |
| Unit | `tests/test_install_docs.py` | The README describes what `selftest` actually checks. |
| Integration | `tests/test_smoke_end_to_end.py` | The documented first-use sequence — install, add a backlog row, add a glossary term — leaves `selftest` green. |

## Verification & Acceptance Criteria

- [ ] The `D-B12` reproduction — install, add one index row, `selftest .` — exits 0. Paste it.
- [ ] Tampering with an installed script is still caught. Paste that transcript too.
- [ ] `test_finding_selftest_fails_after_the_first_legitimate_edit` is inverted, and the
      inversion is explained in `## Notes`.
- [ ] `pytest` passes; `ruff check .` clean; `compile_agents.py --check` clean.
- [ ] Status `review` in both files, same commit.

## Traceability

- Fixes: `B-B2.B1` (high). Filed by `D-B12`, against Cycle B.
- Supersedes nothing; `ADR` not required unless the framework/user split proves contentious,
  in which case write one.

## Notes

[Free-form context, hardening concerns, migration notes, known drift]
