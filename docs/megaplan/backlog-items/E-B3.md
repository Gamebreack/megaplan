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

**Folded in 2026-07-31 (reviewer): a fresh install can be born with a stale `AGENTS.md`.**
Found while scaffolding this cycle; full diagnosis in `cycles/cycle-e.md`, "Findings from
scaffolding this cycle", finding 3. It belongs here because the bullet above makes this item
the owner of the relationship between installed-file integrity and the freshness gate.

- [ ] **An installed project's freshness verdict must not be inherited from the machine that
      built it.** `scripts/bootstrap.py:170` copies with `shutil.copy2`, which preserves
      mtimes, so `AGENTS.md` and `docs/methodology.md` arrive carrying the framework
      checkout's timestamps. `check_agents_freshness` (`scripts/verify_workflow.py:186`)
      then compares them with `>`. A brand-new project can therefore fail its first
      `document (pre) → red` gate with `AGENTS.md is stale`, having done nothing wrong.
      Fix at the install boundary: after layout, stamp the generated artifact newer than its
      source. Do **not** weaken the comparison to `>=` — that hides real staleness within
      the same second.
- [ ] **Tests that run gates against `FRAMEWORK_REPO` must not inherit this working tree's
      mtimes.** `tests/test_verify_workflow.py::test_the_same_gates_pass_against_the_current_d_b4`
      runs the real `document-post` gate against this repo, so
      `touch docs/methodology.md` — no content change, nothing in `git status` — reddens the
      suite. Convert it, and any sibling with the same shape, to operate on a fixture copy
      with controlled timestamps. **Find the siblings**: this is a class fix, per cycle
      rule 5.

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
- [ ] **The intermittent smoke failure is gone.** Run the full suite **20 consecutive times**
      and paste the tally. Before this item, the four
      `tests/test_smoke_end_to_end.py` failures listed in `cycles/cycle-e.md` finding 3
      appeared roughly one run in six. Fewer than 20 runs does not distinguish a fix from
      luck.
- [ ] `touch docs/methodology.md && python -m pytest -q` passes. Paste it. This is the
      one-line reproduction of the second half of the fold.
- [ ] `pytest` passes; `ruff check .` clean; `compile_agents.py --check` clean.
- [ ] Status `review` in both files, same commit.

## Traceability

- Fixes: `B-B2.B1` (high). Filed by `D-B12`, against Cycle B.
- Supersedes nothing; `ADR` not required unless the framework/user split proves contentious,
  in which case write one.

## Notes

[Free-form context, hardening concerns, migration notes, known drift]
