# Cycle E — Make the gates tell the truth (repair cycle)

| Field | Value |
|-------|-------|
| Cycle | E |
| Opened | 2026-07-31 |
| Predecessor | Cycle D (twelve items at `review`, one criterion ruled unmet) |
| Scope decided by | the operator, 2026-07-31: *all ten filed bugs plus the mechanism fix* |
| Author | reviewer |

## Why this cycle exists

Cycle D built the reliability layer and then, for the first time, drove the **installed
product** through a full lifecycle (`D-B12`). That test filed **ten defects and fixed none**,
by design. This cycle fixes them.

The defects are not a random tail. Sorted by what they say about the framework, they fall
into three groups, and the grouping is the argument for this cycle's shape:

1. **The product does not work through its own front door.** `megaplan review` — the whole
   deliverable of `D-B6` — raises `ModuleNotFoundError` in every installed project. The
   self-test the README tells you to run "any time" goes permanently red after the *second
   documented step of first use*. The first commit of a fresh install is refused by the
   framework's own hook. None of this was visible from the source tree, and all of it was
   visible within ten minutes of installing.
2. **Three gates pass when they should block.** An empty `tests/` directory satisfies
   mandatory red. The most canonical red in all of TDD — a test importing the module it is
   about to create — records no evidence. A dependency at `review` blocks its dependents,
   which means a cycle whose items all await the operator cannot be worked on at all.
3. **The record can still say things that are not true.** `Validated-by` accepts any string
   from anyone. A checkbox was marked `[x]` in Cycle D against a `grep` that returns a hit.
   The template shipped to every new project still carries the pre-`review` vocabulary that
   `ADR-003` exists to forbid.

Group 3 is the one that matters most. This project's whole thesis (design intent #4) is that
the problem being solved is **unreliability, not memory** — and a framework whose own record
of itself contains false claims is not yet solving it.

**The honest framing of Cycle D, carried forward:** its two worst defects were in the gate
logic itself, and they were found by an end-to-end product test, not by a gate. Cycle E's job
is to make the gates catch what that test caught.

## Operating rules for this cycle (non-negotiable)

1. **red → green → blue is mandatory.** Every item lands a failing test first, in its own
   `test(...)` commit, with the failure recorded in `.workflow-state.json`.
2. **One commit per B-item**, enforced by the `commit-msg` hook.
3. **No item may reach `document (post)` with an open operator question.** If a decision is
   the operator's, the agent stops and asks — it does not park the question in a checkbox.
   This is an operator ruling of 2026-07-31 and `E-B10` builds the mechanism for it; until
   `E-B10` lands, the rule is enforced socially.
4. **Every Scope bullet has a Test plan row.** The absence of this correspondence is the
   shape of every defect that has escaped this project.
5. **Fixing a bug means fixing its class, not its instance.** Three of Cycle D's defects were
   the *same* underscore-stripping bug found in three callers. Where a defect has a class,
   the item's Scope says so and the tests cover the class.
6. **A criterion is not met by rewriting it.** Cycle D corrected three targets mid-flight and
   then had to rule the fourth honestly failed. If an acceptance criterion turns out to be
   wrong, say so in the record and leave the box open — do not restate it to match what
   shipped.

## Sequencing — and why `E-B1` is what it is

`D-B5.B3` is a deadlock, not an inconvenience. Reproduced 2026-07-31 against the live repo:

```
$ python scripts/validate_backlog.py .
Backlog validation failed with the following errors:
  - Dependency violation: Item D-B10 is 'in-progress', but its dependency 'D-B5' is
    'review' (must be 'done' or 'superseded').
```

The pre-commit hook runs that validator. All twelve Cycle D items are at `review`. Therefore
**the first Cycle E item that declares a dependency on a Cycle D item and moves to
`in-progress` blocks every commit in this repository.** There are exactly two ways out, and
the operator picks:

- **(a)** Validate Cycle D to `done` before Cycle E starts — dependencies are then satisfied
  and any item can go first. `D-B5.B3` still gets fixed, because it will bite the next cycle
  and every cycle after it.
- **(b)** Cycle E opens with `E-B1`, worked with `Depends on: —`, and everything else follows.

This plan assumes **(b)**, because it is correct under either choice and because a framework
that cannot be worked on while its own last cycle awaits validation is exactly the class of
defect this cycle is about. If the operator takes (a), `E-B1` is unchanged; only its urgency
drops.

After `E-B1`, the phases are ordered so that each one can be trusted by the next: the product
must run before its gates can be judged, and the gates must be honest before the record can
be believed.

| Phase | Items | Theme |
|-------|-------|-------|
| 0 | `E-B1` | Unblock the repository |
| 1 | `E-B2` … `E-B5` | Make the installed product work through its front door |
| 2 | `E-B6` … `E-B8` | Make the gates measure the world |
| 3 | `E-B9` … `E-B11` | Make the record incapable of lying |
| 4 | `E-B12` | Verify the product, as published |

---

# Phase 0 — Unblock the repository

## E-B1: `review` satisfies a dependency

| Field | Value |
|-------|-------|
| ID | E-B1 |
| Status | pending |
| Workflow Step | document (pre) |
| Owner | — |
| Verification | TDD |
| Validated-by | — |
| Depends on | — |
| Target | `scripts/validate_backlog.py`, `tests/test_validate_backlog.py`, `docs/methodology.md` |

### Outcome

An item may be worked on while its dependencies sit at `review`. The dependency check
enforces *"the thing I depend on has been built"*, which is what `review` means, rather than
*"the thing I depend on has been accepted by a human"*, which is not a precondition for
writing code against it.

### Scope

- [ ] The satisfied-dependency set becomes `review`, `done`, `superseded`. `D-B5` added
      `review` between `in-progress` and `done` and left this set untouched — the fix is one
      set literal plus the tests that pin it.
- [ ] Grep for every other place the status vocabulary is enumerated (`validate_backlog.py`,
      `verify_workflow.py`, `templates/`, `docs/methodology.md`) and confirm each one was
      updated when `review` was introduced. **This is a class fix**: `review` was added to a
      vocabulary that is written down in more than one place, and rule 5 says find the rest.
      Record what the grep found, including "nothing further" if that is the answer.
- [ ] Document in `docs/methodology.md` that `review` satisfies a dependency, and why: an
      agent may not write `done`, so requiring `done` makes every cycle self-blocking.

### Non-goals

- Any change to what `review` means, or to who may write `done`.
- Relaxing the dependency check for `pending` or `in-progress` dependencies.

### Test plan

| Level | File | Intent |
|-------|------|--------|
| Unit | `tests/test_validate_backlog.py` | An `in-progress` item whose dependency is `review` validates. |
| Unit | `tests/test_validate_backlog.py` | An `in-progress` item whose dependency is `pending` still fails, with the dependency named. |
| Unit | `tests/test_validate_backlog.py` | Regression: the exact `D-B10`/`D-B5` pair from the reproduction above validates. |
| Unit | `tests/test_install_docs.py` | `docs/methodology.md` states that `review` satisfies a dependency. |

### Verification & Acceptance Criteria

- [ ] With any Cycle D item set to `in-progress`, `python scripts/validate_backlog.py .`
      passes. Paste the transcript.
- [ ] The vocabulary grep from Scope bullet 2 is recorded in `## Notes`.
- [ ] `pytest` passes; `ruff check .` clean; `compile_agents.py --check` clean.
- [ ] Status `review` in both `backlog.md` and this file, same commit.

### Traceability

- Fixes: `D-B5.B3` (high). Filed by `D-B12`.
- Root cause is a gap in `D-B5`'s specification — the reviewer's — not in its implementation.

---

# Phase 1 — Make the installed product work through its front door

## E-B2: every module the CLI imports is installed

| Field | Value |
|-------|-------|
| ID | E-B2 |
| Status | pending |
| Workflow Step | document (pre) |
| Owner | — |
| Verification | TDD |
| Validated-by | — |
| Depends on | E-B1 |
| Target | `scripts/bootstrap.py`, `tests/test_bootstrap.py`, `tests/test_smoke_end_to_end.py` |

### Outcome

`megaplan review` runs in an installed project. More importantly, **a script that the CLI
imports but the bootstrap does not install becomes impossible to ship again** — the class,
not the instance.

### Scope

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

### Non-goals

- Any change to `review_packet.py` itself.
- Restructuring `scripts/` into a package.

### Test plan

| Level | File | Intent |
|-------|------|--------|
| Unit | `tests/test_bootstrap.py` | Every module reachable from `megaplan.py`, lazy imports included, is in `SCRIPT_FILES`. |
| Unit | `tests/test_bootstrap.py` | Regression: removing `review_packet.py` from `SCRIPT_FILES` makes that test fail. |
| Integration | `tests/test_smoke_end_to_end.py` | `megaplan.py review <item>` exits 0 in the installed project and prints all five sections. |
| Integration | `tests/test_smoke_end_to_end.py` | `test_finding_review_packet_is_not_installed_by_the_bootstrap` is inverted or removed, and the change is explained in `## Notes`. |

### Verification & Acceptance Criteria

- [ ] In a fresh install, `python scripts/megaplan/megaplan.py review <item>` exits 0 with no
      traceback. Paste the transcript.
- [ ] The import walk covers lazy imports — demonstrate by adding a throwaway lazy import in
      a scratch branch and showing the test fails. Describe the demonstration in `## Notes`.
- [ ] `pytest` passes; `ruff check .` clean; `compile_agents.py --check` clean.
- [ ] Status `review` in both files, same commit.

### Traceability

- Fixes: `D-B6.B2` (high). Filed by `D-B12`.
- Root cause is a gap in `D-B6`'s specification — the reviewer's — which never said the new
  script had to be installed. Recorded here because three of Cycle D's high-severity defects
  trace to reviewer specs, which is the argument for `E-B10`'s spec-review discipline.

---

## E-B3: the integrity manifest hashes what the framework owns

| Field | Value |
|-------|-------|
| ID | E-B3 |
| Status | pending |
| Workflow Step | document (pre) |
| Owner | — |
| Verification | TDD |
| Validated-by | — |
| Depends on | E-B1 |
| Target | `scripts/bootstrap.py`, `scripts/verify_workflow.py`, `tests/test_bootstrap.py`, `tests/test_smoke_end_to_end.py`, `README.md`, `docs/methodology.md` |

### Outcome

`megaplan selftest` stays green through normal use and goes red only when something the user
does not own has changed. The trust check reports tampering; it stops reporting authorship.

### Scope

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

### Non-goals

- Signing, checksums-of-checksums, or any cryptographic identity.
- A `--strict` mode that hashes everything. If the noisy check is worth keeping, it is worth
  keeping on by default; if it is not, it is not worth an option.

### Test plan

| Level | File | Intent |
|-------|------|--------|
| Unit | `tests/test_bootstrap.py` | The manifest contains hashes for scripts and hooks, and presence entries for `docs/megaplan/` files. |
| Unit | `tests/test_bootstrap.py` | Editing `docs/megaplan/backlog.md` after install leaves `selftest` passing. |
| Unit | `tests/test_bootstrap.py` | Editing an installed script makes `selftest` fail and names the file. |
| Unit | `tests/test_bootstrap.py` | Deleting a user-owned file makes `selftest` fail on absence. |
| Unit | `tests/test_install_docs.py` | The README describes what `selftest` actually checks. |
| Integration | `tests/test_smoke_end_to_end.py` | The documented first-use sequence — install, add a backlog row, add a glossary term — leaves `selftest` green. |

### Verification & Acceptance Criteria

- [ ] The `D-B12` reproduction — install, add one index row, `selftest .` — exits 0. Paste it.
- [ ] Tampering with an installed script is still caught. Paste that transcript too.
- [ ] `test_finding_selftest_fails_after_the_first_legitimate_edit` is inverted, and the
      inversion is explained in `## Notes`.
- [ ] `pytest` passes; `ruff check .` clean; `compile_agents.py --check` clean.
- [ ] Status `review` in both files, same commit.

### Traceability

- Fixes: `B-B2.B1` (high). Filed by `D-B12`, against Cycle B.
- Supersedes nothing; `ADR` not required unless the framework/user split proves contentious,
  in which case write one.

---

## E-B4: a fresh install can commit itself

| Field | Value |
|-------|-------|
| ID | E-B4 |
| Status | pending |
| Workflow Step | document (pre) |
| Owner | — |
| Verification | TDD |
| Validated-by | — |
| Depends on | E-B1 |
| Target | `scripts/validate_backlog.py`, `scripts/bootstrap.py`, `tests/test_setup_hooks.py`, `tests/test_bootstrap.py`, `tests/test_smoke_end_to_end.py` |

### Outcome

The first thing a new user does after installing megaplan — commit the install — works,
without the escape hatch. And the bypass record is treated the same way in a user's project
as in this one.

### Scope

- [ ] `check_commit_msg` keys off an **actual status change**, not off the backlog file being
      touched. The `changed` set is already computed and even printed; the format check runs
      first and unconditionally, which is the bug.
- [ ] A commit that touches `docs/megaplan/` but changes no B-item status needs no
      `<type>(<ID>):` subject. A commit that *does* change a status still does.
- [ ] Decide and document the bypass log's home: `_ensure_spec_gitignored` writes a
      `.gitignore` containing `SPEC.md` alone, while this repo also ignores
      `docs/megaplan/.hook-bypass.log`. **Make the two repos agree.** The reviewer's
      recommendation is to ignore it in both: unlike `.workflow-state.json`, which the
      operator ruled is audit trail because the review packet reads it, nothing reads the
      bypass log programmatically, and tracking it puts noise in the next item's diff. If the
      implementer disagrees, argue it in `## Notes` and pick the other way — but the two
      repos must not answer differently.
- [ ] Whichever way it goes, add the path to `review_packet.BOOKKEEPING` if it is tracked.

### Non-goals

- Removing or weakening the `[megaplan skip]` hatch.
- Any change to the one-status-change-per-commit rule.

### Test plan

| Level | File | Intent |
|-------|------|--------|
| Unit | `tests/test_setup_hooks.py` | A commit touching `backlog.md` with no status change is accepted with a bare message. |
| Unit | `tests/test_setup_hooks.py` | A commit changing a status with a bare message is still rejected. |
| Unit | `tests/test_setup_hooks.py` | Regression: replaying `6d3e879` is still rejected. |
| Unit | `tests/test_bootstrap.py` | The generated `.gitignore` matches the decision, and the framework repo's `.gitignore` agrees. |
| Integration | `tests/test_smoke_end_to_end.py` | `git add -A && git commit -m "chore: install megaplan"` succeeds on a fresh install, with no `[megaplan skip]`. |

### Verification & Acceptance Criteria

- [ ] The `D-B10.B1` reproduction succeeds without the hatch. Paste the transcript.
- [ ] `test_finding_first_commit_of_a_fresh_install_is_refused` is inverted, with the change
      explained in `## Notes`.
- [ ] The two `.gitignore` policies are shown to agree — paste both files' relevant lines.
- [ ] `pytest` passes; `ruff check .` clean; `compile_agents.py --check` clean.
- [ ] Status `review` in both files, same commit.

### Traceability

- Fixes: `D-B10.B1` (medium), `D-B10.B2` (low). Both filed by `D-B12`.

---

## E-B5: a status change is read from `## Metadata`, not from a diff line

| Field | Value |
|-------|-------|
| ID | E-B5 |
| Status | pending |
| Workflow Step | document (pre) |
| Owner | — |
| Verification | TDD |
| Validated-by | — |
| Depends on | E-B1 |
| Target | `scripts/validate_backlog.py`, `tests/test_setup_hooks.py`, `tests/test_validate_backlog.py` |

### Outcome

Writing *about* a status no longer counts as changing one. The inline bug tables the
methodology itself prescribes stop tripping the framework's own hook.

### Scope

- [ ] `staged_status_changes` parses the staged file's `## Metadata` section — the way
      `parse_detail_metadata` already does correctly — instead of pattern-matching raw diff
      lines.
- [ ] Prose and fenced blocks that quote the `| Status | … |` pattern are inert. This is the
      documented bug-tracking convention, so the framework must survive its own advice.
- [ ] **Class check**: grep for every other consumer that reads metadata off raw diff lines
      rather than off a parsed section, and convert them. This is the third time a parser has
      been fixed at the caller rather than in its contract — see `D-B4.B1`, `D-B6.B1`.
- [ ] Remove the `D-B12` workaround note that explains why the bug tables live in the wrong
      file, and say in `## Notes` that they may now be moved back — but **do not move them**;
      that is bookkeeping for a later item and would put two concerns in one commit.

### Non-goals

- Moving the ten `D-B12`-filed bug tables to their parent items.
- Any change to the inline-bug-item convention itself.

### Test plan

| Level | File | Intent |
|-------|------|--------|
| Unit | `tests/test_setup_hooks.py` | A `\| Status \| open \|` row inside `## Notes` is not read as a status change. |
| Unit | `tests/test_setup_hooks.py` | The same row inside a fenced code block is not read as a status change. |
| Unit | `tests/test_setup_hooks.py` | A real `## Metadata` status change is still detected and still requires the matching ID. |
| Unit | `tests/test_setup_hooks.py` | Regression: the exact `D-B12`/`D-B5` message from the bug report no longer occurs. |

### Verification & Acceptance Criteria

- [ ] The `D-B10.B3` reproduction commits cleanly. Paste the transcript.
- [ ] The class grep is recorded in `## Notes`, with what it found.
- [ ] `pytest` passes; `ruff check .` clean; `compile_agents.py --check` clean.
- [ ] Status `review` in both files, same commit.

### Traceability

- Fixes: `D-B10.B3` (medium). Filed by `D-B12`.

---

# Phase 2 — Make the gates measure the world

## E-B6: a suite that ran no tests is not a red

| Field | Value |
|-------|-------|
| ID | E-B6 |
| Status | pending |
| Workflow Step | document (pre) |
| Owner | — |
| Verification | TDD |
| Validated-by | — |
| Depends on | E-B1 |
| Target | `scripts/verify_workflow.py`, `tests/test_verify_workflow.py`, `tests/test_smoke_end_to_end.py`, `docs/methodology.md` |

### Outcome

Mandatory red means *a test exists and fails*. An empty `tests/` directory no longer
satisfies it. This is the most direct instance of design intent #2 in the whole framework: a
gate must measure something the agent cannot satisfy by not doing the work.

### Scope

- [ ] Distinguish "the suite ran and something failed" from "the suite ran nothing". For
      pytest that is exit 5; the gate must not read exit 5 as an observed failure.
- [ ] Fail red with a message that says what is wrong and what to do:
      `red requires a failing test; the suite ran no tests at all`.
- [ ] **Runner-agnostic, not pytest-only.** The test command is resolved through
      `load_custom_verifiers()` with auto-detection, so the no-tests-ran signal must be a
      per-runner property alongside the command, not a hard-coded `== 5`. Add it for the
      runners already auto-detected; for an unrecognised runner, state the fallback
      behaviour explicitly in `docs/methodology.md` rather than leaving it implicit.
- [ ] Document in `docs/methodology.md` that a project with no tests cannot pass red, and
      that `Verification: none` is the pre-declared route for work that genuinely has no
      test — that route already exists and is the honest alternative.

### Non-goals

- Requiring a minimum test count, or any coverage threshold.
- Changing the `Verification: none` rule.

### Test plan

| Level | File | Intent |
|-------|------|--------|
| Unit | `tests/test_verify_workflow.py` | A project with no test files fails the red gate, with the no-tests message. |
| Unit | `tests/test_verify_workflow.py` | A project with one failing test still passes the red gate. |
| Unit | `tests/test_verify_workflow.py` | A project with only passing tests still fails red with the pre-existing message, not the new one. |
| Unit | `tests/test_verify_workflow.py` | An unrecognised runner behaves as documented. |
| Integration | `tests/test_smoke_end_to_end.py` | The empty-suite step now blocks. |

### Verification & Acceptance Criteria

- [ ] The `D-B3.B2` reproduction — fresh project, item at `document (pre)`, no test files —
      fails the gate. Paste the transcript.
- [ ] `test_finding_an_empty_suite_satisfies_the_red_gate` is inverted, explained in `## Notes`.
- [ ] `pytest` passes; `ruff check .` clean; `compile_agents.py --check` clean.
- [ ] Status `review` in both files, same commit.

### Traceability

- Fixes: `D-B3.B2` (medium). Filed by `D-B12`.

---

## E-B7: a collection error is per-test evidence

| Field | Value |
|-------|-------|
| ID | E-B7 |
| Status | pending |
| Workflow Step | document (pre) |
| Owner | — |
| Verification | TDD |
| Validated-by | — |
| Depends on | E-B6 |
| Target | `scripts/verify_workflow.py`, `tests/test_verify_workflow.py`, `tests/test_smoke_end_to_end.py` |

### Outcome

The textbook first red — a test module importing the module it is about to bring into
existence — produces real evidence instead of the `__SUITE__` placeholder. The most correct
TDD stops being the case the gate cannot track.

### Scope

- [ ] Parse pytest's collection errors (`ERROR <path>` and the `ERRORS` summary section) in
      addition to `FAILED <nodeid>`, and record them as evidence keyed by module, e.g.
      `tests/test_x.py::<collection-error>`.
- [ ] The green gate must then require that the module **collects** and its tests pass — a
      module that still fails to import is not green.
- [ ] Keep the `__SUITE__` fallback for genuinely unparseable output, but it must now be
      rare enough to be a real signal. Emit the advisory only when it is actually used.
- [ ] Remove the smoke project's workaround (imports inside each test body) so the smoke test
      exercises the canonical shape.

### Non-goals

- Parsing any other runner's error format in this item; `E-B6` establishes the per-runner
  table and this item fills in pytest's row.

### Test plan

| Level | File | Intent |
|-------|------|--------|
| Unit | `tests/test_verify_workflow.py` | A collection error records a module-keyed node id, not `__SUITE__`. |
| Unit | `tests/test_verify_workflow.py` | Green refuses while the module still fails to collect. |
| Unit | `tests/test_verify_workflow.py` | Green passes once the module imports and its tests pass. |
| Unit | `tests/test_verify_workflow.py` | Unparseable output still falls back to `__SUITE__`, with the advisory. |
| Integration | `tests/test_smoke_end_to_end.py` | The canonical red — import-first — is driven all the way to green with real node ids recorded. |

### Verification & Acceptance Criteria

- [ ] The `D-B3.B3` reproduction records real node ids. Paste `.workflow-state.json` before
      and after.
- [ ] `test_finding_a_collection_error_records_no_per_test_evidence` is inverted, explained.
- [ ] The review packet's "Failing tests at red" line shows the module, not a placeholder.
- [ ] `pytest` passes; `ruff check .` clean; `compile_agents.py --check` clean.
- [ ] Status `review` in both files, same commit.

### Traceability

- Fixes: `D-B3.B3` (medium). Filed by `D-B12`.

---

## E-B8: the hook runs the gate; validation is read-only; a timeout is not a failure

| Field | Value |
|-------|-------|
| ID | E-B8 |
| Status | pending |
| Workflow Step | document (pre) |
| Owner | — |
| Verification | TDD |
| Validated-by | — |
| Depends on | E-B1 |
| Target | `scripts/validate_backlog.py`, `scripts/verify_workflow.py`, `tests/test_validate_backlog.py`, `tests/test_verify_workflow.py`, `docs/methodology.md` |

### Outcome

Validating the record does not execute the project — and the pre-commit hook runs the real
gate instead of getting test execution as an accidental side effect of validation. A commit
proves *more* than it does today, not less. The recursion, the per-commit cost hidden inside
a validator, and the timeout-reported-as-failure all go away.

**Operator decision, 2026-07-31.** Offered three routes — accept a weaker hook, have the hook
run `check`, or fix only the timeout reporting — the operator chose **the hook runs `check`**,
accepting that every commit gets slower.

### Why the naive version of this is wrong

"Run the suite on every commit" fails at `red`, where the suite is *supposed* to fail. The
step gate already encodes what each step expects, which is exactly why the hook must invoke
`check` — the gate — rather than the test command directly.

### Live evidence, 2026-07-31

While closing Cycle D, twelve consecutive commits landed on a **red suite**. Every one passed
the pre-commit hook, because the hook runs `validate_backlog`, and no item was `in-progress`,
so nothing executed the tests. The breakage was found only because the reviewer ran `pytest`
by hand afterwards. This item is the fix for that, and the scenario is a required test.

### Scope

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

### Non-goals

- Changing what `megaplan check` asserts at any step.
- Raising the default timeout without making it configurable.
- A `--no-verify`-style bypass beyond the existing `[megaplan skip]`.

### Test plan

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

### Verification & Acceptance Criteria

- [ ] `time python scripts/validate_backlog.py .` with an `in-progress` item runs no
      subprocess and completes in well under the old 120s. Paste both timings.
- [ ] Reproduce 2026-07-31: break a test, commit with no item `in-progress`, and show the
      hook refusing. Paste the transcript.
- [ ] Show a commit at `red` with a failing suite still succeeding. Paste that too — this is
      the case the naive design gets wrong.
- [ ] `pytest` passes; `ruff check .` clean; `compile_agents.py --check` clean.
- [ ] Status `review` in both files, same commit.

### Traceability

- Fixes: `D-B3.B4` (medium). Filed by `D-B12`.
- Also closes the hole that let twelve red commits land on 2026-07-31, which was not among
  the ten filed bugs because it was created by the validation itself.

---

# Phase 3 — Make the record incapable of lying

## E-B9: `Validated-by` must be operator-authored

| Field | Value |
|-------|-------|
| ID | E-B9 |
| Status | pending |
| Workflow Step | document (pre) |
| Owner | — |
| Verification | TDD |
| Validated-by | — |
| Depends on | E-B1, E-B5 |
| Target | `scripts/validate_backlog.py`, `tests/test_validate_backlog.py`, `docs/methodology.md`, `docs/megaplan/adr/003-done-is-operators-word.md` |

### Outcome

`done` requires a `Validated-by` that a human actually wrote. Today any string satisfies the
gate, so the single rule the whole two-stage `done` design rests on is enforced by nothing but
good manners.

### Scope

- [ ] A `Validated-by` value is accepted only if the commit that introduced it has a git
      author matching a configured operator identity. Configuration lives with the project —
      a `megaplan.operators` git-config key, or a committed `docs/megaplan/operators.md`
      whose format is documented. Pick one and say why in `## Notes`.
- [ ] The commit that writes `Validated-by` must change **no source files** — validation is
      an act, not a side effect of shipping code.
- [ ] Both checks are computable from the repository with `git log`/`git show`. **No
      cryptography, and no claim of tamper-proofing.**
- [ ] **State the limit plainly** in the ADR and in `docs/methodology.md`: an agent with
      shell access can set `user.email` and forge the author. This raises the cost of a false
      validation from *typing a string* to *deliberately impersonating the operator*, and it
      makes the forgery visible in `git log` afterwards. That is the honest claim; do not
      write a stronger one.
- [ ] Legacy values (`pre-D-B5 legacy`, `example …`) are grandfathered by an explicit,
      documented exemption list — not by a date cutoff, which would silently widen.

### Non-goals

- Signed commits, GPG, or any external identity provider.
- Re-validating any legacy item.

### Test plan

| Level | File | Intent |
|-------|------|--------|
| Unit | `tests/test_validate_backlog.py` | `Validated-by` written by a non-operator author is rejected, naming the commit. |
| Unit | `tests/test_validate_backlog.py` | `Validated-by` written by a configured operator is accepted. |
| Unit | `tests/test_validate_backlog.py` | A `Validated-by` change in the same commit as a source change is rejected. |
| Unit | `tests/test_validate_backlog.py` | Every grandfathered legacy value still validates. |
| Unit | `tests/test_install_docs.py` | The ADR states the forgery limit explicitly. |

### Verification & Acceptance Criteria

- [ ] An agent-authored `Validated-by` is rejected in a scratch repo. Paste the transcript.
- [ ] All 17 grandfathered items still validate. Paste `validate_backlog.py --all`.
- [ ] `pytest` passes; `ruff check .` clean; `compile_agents.py --check` clean.
- [ ] Status `review` in both files, same commit.

### Traceability

- Fixes: `D-B5.B2` (high). **Deferred from `D-B12`'s Traceability, not among the ten filed
  bug items** — the reviewer is adding it here because it is the mechanism half of the same
  problem. If the operator wants Cycle E held to exactly the ten, this is the item to cut.
- Root cause is a defect in `D-B5`'s original specification — the reviewer's.

---

## E-B10: an unanswered question blocks early; a ruled failure is representable

| Field | Value |
|-------|-------|
| ID | E-B10 |
| Status | pending |
| Workflow Step | document (pre) |
| Owner | — |
| Verification | TDD |
| Validated-by | — |
| Depends on | E-B1, E-B9 |
| Target | `scripts/verify_workflow.py`, `scripts/review_packet.py`, `scripts/validate_backlog.py`, `templates/backlog-item.md`, `docs/methodology.md`, `tests/test_verify_workflow.py`, `tests/test_review_packet.py`, `docs/megaplan/adr/005-checkbox-states.md` |

### Outcome

The two states the checkbox vocabulary cannot express — *this needs the operator* and *the
operator ruled this failed* — become explicit, and each is enforced at the step where it
matters. `D-B12`'s own condition becomes representable.

### Scope

**Part 1 — the operator ruling of 2026-07-31: forbid operator-pending decisions.**

- [ ] A Scope or criteria bullet may be written `- [?]`, meaning *this needs an operator
      answer*.
- [ ] Any `[?]` **blocks at `document (pre) → red`** — the earliest gate, not the last — with
      `this item has N unanswered operator questions; stop and ask before implementing`. The
      operator's ruling is that the agent stops and asks; blocking at the end would mean the
      work is already done by the time anyone notices.
- [ ] `megaplan review` lists every `[?]` in a dedicated section, so a question cannot be
      lost by being buried in Scope.

**Part 2 — a criterion the operator has ruled unmet.**

- [ ] A bullet may be written `- [~]`, meaning *ruled unmet by the operator*, and must be
      accompanied by a `Ruled: <date>` line in `## Notes`.
- [ ] `[~]` does not block `document (post)`, because the ruling is the decision. It is
      reported prominently by the review packet and listed in the cycle's exit criteria.
- [ ] A `[~]` may only be introduced by an operator-authored commit — reuse `E-B9`'s check.
      **This is why this item depends on `E-B9`**: without it, `[~]` is a box an agent can
      tick to make a failing criterion disappear, which is strictly worse than the problem it
      solves.
- [ ] Retrofit `D-B12`'s core-LOC bullet to `[~]` with its recorded ruling, as the first real
      use. Verify `D-B12` then passes its own `document (post)` gate.
- [ ] Write `ADR-005` for the checkbox vocabulary: `[ ]` not done, `[x]` done, `[?]` needs the
      operator, `[~]` ruled unmet. Four states is the ceiling — say so in the ADR.
- [ ] Update `templates/backlog-item.md` and `docs/methodology.md`.

### Non-goals

- Any further checkbox state.
- A workflow for *changing* a ruling. If a ruling is revisited, the operator edits the record;
  that is not a gate's business.

### Test plan

| Level | File | Intent |
|-------|------|--------|
| Unit | `tests/test_verify_workflow.py` | A `[?]` bullet blocks `document (pre) → red`, with the count in the message. |
| Unit | `tests/test_verify_workflow.py` | A `[?]` bullet also blocks `document (post)`, as a backstop. |
| Unit | `tests/test_verify_workflow.py` | A `[~]` bullet does not block `document (post)`. |
| Unit | `tests/test_verify_workflow.py` | A `[~]` with no `Ruled:` line in `## Notes` blocks. |
| Unit | `tests/test_validate_backlog.py` | A `[~]` introduced by a non-operator commit is rejected. |
| Unit | `tests/test_review_packet.py` | The packet lists `[?]` bullets in their own section and flags `[~]` bullets. |
| Unit | `tests/test_verify_workflow.py` | Regression: `D-B12` with its retrofitted `[~]` passes `document (post)`. |

### Verification & Acceptance Criteria

- [ ] `python scripts/megaplan.py check docs/megaplan/backlog-items/D-B12.md` passes at
      `document (post)`, which it cannot today. Paste before and after.
- [ ] `ADR-005` exists and states the four-state ceiling.
- [ ] `pytest` passes; `ruff check .` clean; `compile_agents.py --check` clean.
- [ ] Status `review` in both files, same commit.

### Traceability

- Implements the operator's ruling of 2026-07-31 (Part 1) and closes the gap that same
  ruling exposed (Part 2 — see `D-B12`'s "Operator ruling" note).
- **Part 2 is new since the scoping decision** and is the reviewer's addition. It is separable:
  cut it and `D-B12`'s box simply stays open forever.

---

## E-B11: the shipped template and the false criterion

| Field | Value |
|-------|-------|
| ID | E-B11 |
| Status | pending |
| Workflow Step | document (pre) |
| Owner | — |
| Verification | TDD |
| Validated-by | — |
| Depends on | E-B1 |
| Target | `templates/backlog.md`, `docs/megaplan/backlog-items/D-B3.md`, `scripts/verify_workflow.py`, `tests/test_install_docs.py`, `tests/test_verify_workflow.py` |

### Outcome

Every new project is laid out with the current status vocabulary, and Cycle D's record no
longer contains a checked box whose own command contradicts it.

### Scope

- [ ] `templates/backlog.md` gains `review` and drops the instruction to mark drifted work
      `done`. `docs/megaplan/backlog.md` was fixed by `D-B12`; the template — the copy that
      reaches **every** user — was not, because `D-B12`'s scope bullet was written on the
      false premise that the template was already correct.
- [ ] A test that asserts the two files' status-vocabulary sections agree, so they cannot
      diverge again. **This is the class fix** — the instance would be a one-line edit.
- [ ] Delete the deprecated `if run_verifier:` branch at `scripts/verify_workflow.py:475`
      and the `--run-verifier` argument it warns about. `D-B3` shipped with the acceptance
      criterion *"`grep -n "if run_verifier" scripts/verify_workflow.py` returns nothing"*
      checked `[x]`; the grep returns line 475. The behaviour is correct — the branch only
      prints a deprecation warning and gates nothing — so this is a false record, not a false
      product. Deleting the branch makes the checked box true.
- [ ] Record in `D-B3.md`'s `## Notes` that the criterion was checked while false, when it was
      caught (2026-07-31, reviewer, during Cycle D validation), and that it is now met.
      **Do not silently make it true** — the fact that a box survived a full cycle while its
      own command contradicted it is the most instructive thing in this cycle.

### Non-goals

- Removing `--run-verifier` from any documentation that describes it as removed.
- Auditing every other Cycle D criterion. `E-B12` covers the systematic re-check.

### Test plan

| Level | File | Intent |
|-------|------|--------|
| Unit | `tests/test_install_docs.py` | `templates/backlog.md` lists `review`. |
| Unit | `tests/test_install_docs.py` | `templates/backlog.md` does not send the reader to `done` for drift. |
| Unit | `tests/test_install_docs.py` | The template's and the framework's status vocabularies are identical. |
| Unit | `tests/test_verify_workflow.py` | `grep`-equivalent: no `run_verifier` branch remains in `verify_workflow.py`. |
| Unit | `tests/test_verify_workflow.py` | `check --run-verifier` is either accepted-and-ignored or rejected with a clear message — pick one and pin it. |

### Verification & Acceptance Criteria

- [ ] `grep -n "if run_verifier" scripts/verify_workflow.py` returns nothing. Paste it.
- [ ] A fresh install's `docs/megaplan/backlog.md` lists `review`. Paste it.
- [ ] `D-B3.md`'s Notes record the false-checkbox history.
- [ ] `pytest` passes; `ruff check .` clean; `compile_agents.py --check` clean.
- [ ] Status `review` in both files, same commit.

### Traceability

- Fixes: `D-B5.B4` (medium, filed by `D-B12`) and `D-B3.B5` (low).
- **`D-B3.B5` is new**, found by the reviewer on 2026-07-31 while re-running Cycle D's
  acceptance criteria for validation. It is not among the ten filed by `D-B12`.

---

# Phase 4 — Verify the product, as published

## E-B12: the documented front door, end to end

| Field | Value |
|-------|-------|
| ID | E-B12 |
| Status | pending |
| Workflow Step | document (pre) |
| Owner | — |
| Verification | TDD |
| Validated-by | — |
| Depends on | E-B2, E-B3, E-B4, E-B5, E-B6, E-B7, E-B8, E-B9, E-B10, E-B11 |
| Target | `tests/test_smoke_end_to_end.py`, `README.md`, `docs/megaplan/cycles/cycle-e.md` |

### Outcome

The install path the README actually tells people to use is verified against the published
repository — not against a local working tree. Cycle D's smoke test installed with
`bootstrap.py --from-local`, which skips `clone_framework` and `resolve_default_ref`
entirely (`scripts/bootstrap.py:370-387`). Both are unit-tested against a local git origin
(`tests/test_bootstrap.py:508-516`), so the mechanism is covered — but nobody has ever run
the documented one-liner and watched it work.

### Scope

- [ ] **Push to a branch, not to `main`** — operator decision, 2026-07-31. Publish the cycle
      to a non-default branch and verify against that. `main` continues to serve the old code
      until the verification passes, so a broken front door is never what the documented URL
      hands a stranger. This is what makes the ordering safe: the real clone path gets
      exercised without publishing anything unverified.
- [ ] Install from the published branch with `--ref <branch>`, which drives
      `clone_framework` and the real network round trip. Paste the full transcript into
      `## Notes`.
- [ ] Run the documented `curl … /<branch>/scripts/bootstrap.py | python3 -` form as well —
      the pipe-to-stdin path has its own argument handling and is what the README shows.
- [ ] Re-run the `D-B12` smoke lifecycle against **that** install — the one produced by the
      real front door — and confirm every gate blocks and passes as it does locally.
- [ ] **Only then merge to `main`**, and re-run the plain `curl … main/…` one-liner once as
      the final act of the cycle. Paste that transcript too: the branch install proves the
      mechanism, and this proves the thing the README actually says.
- [ ] Add a smoke variant that installs via `clone_framework` against a **local bare repo**
      fixture, so the clone path is covered by the automated suite from then on. The
      network-dependent run stays manual; the clone path does not.
- [ ] **Re-run every Cycle D acceptance criterion that is a literal command**, not just this
      cycle's. `D-B3.B5` proves that a checked box is not evidence. Record the result of each
      as met or not met.
- [ ] Friction log, as in `D-B12`. It is a required deliverable.
- [ ] File, do not fix, anything found.

### Non-goals

- Fixing defects this item uncovers.
- Any change to the install mechanism.

### Test plan

| Level | File | Intent |
|-------|------|--------|
| Integration | `tests/test_smoke_end_to_end.py` | An install via `clone_framework` from a local bare repo passes `selftest` and lays out the same tree as `--from-local`. |
| Integration | `tests/test_smoke_end_to_end.py` | The full lifecycle runs against a clone-installed project. |
| Manual | `## Notes` | The documented `curl` one-liner installs from the published repo. |

### Verification & Acceptance Criteria

- [ ] The real `curl` transcript is in `## Notes`, showing a successful install and a passing
      `selftest`.
- [ ] Every Cycle D literal-command criterion is re-run and its result recorded in a table.
- [ ] The friction log is present and specific.
- [ ] Anything found is filed as a bug item with a reproduction, not fixed.
- [ ] `pytest` passes; `ruff check .` clean; `compile_agents.py --check` clean.
- [ ] Status `review` in both files, same commit.

### Traceability

- **New item, not derived from a filed bug.** The reviewer's addition, from validating
  `D-B12`: the end-to-end claim covers layout, hooks, manifest and lifecycle, but not the
  clone. Cheap to add, and it is the one path every user takes.

---

## Cycle exit criteria

- [ ] All twelve items at `review`, each commit naming exactly one B-item.
- [ ] `pytest` passes; `ruff check .` clean; `compile_agents.py --check` clean.
- [ ] `python scripts/megaplan.py review <item>` reports zero gaps for every Cycle E item,
      and any remaining gap is classified in a table here.
- [ ] Every one of the ten bugs filed by `D-B12` is either fixed or explicitly deferred with
      a reason recorded in this document.
- [ ] Every `test_finding_*` pinning test from `D-B12` has been inverted or removed, and each
      change is explained in the fixing item's `## Notes`. A pinning test that still passes
      means the defect it pins is still there.
- [ ] The commits are pushed, and `E-B12` has verified the published front door.
- [ ] No item marked `done`. The operator closes the cycle.

## What would prove Cycle E worked

Cycle D's evidence was that prompt scaffolding fell as enforcement improved: three review
rounds and ~15 defects in Cycle C, down to a five-sentence brief in Cycle D round 2 that
produced the project's first genuine `red:` commit and ten filed-not-fixed defects. The
honest qualification was that the two worst defects were **in the gate logic itself**, and
were found by an end-to-end product test rather than by a gate.

So the test for this cycle is not "the bugs are fixed". It is:

1. **`E-B12` finds fewer defects than `D-B12` did, and none of them high.** Ten was the count
   for a product nobody had ever installed and driven. A comparable number the second time
   would mean the gates are not accumulating.
2. **No new defect is found in gate logic by a product test.** That is the specific failure
   mode Cycle D exposed: unit tests covered every gate in isolation and all three
   pass-when-they-should-block bugs survived.
3. **Review rounds per item trends toward one** (design intent #9). Cycle C: three, never
   converged. Cycle D: two. Cycle E should be one for most items.
4. **No acceptance criterion is found checked-but-false.** `E-B12` re-runs Cycle D's literal
   commands specifically to measure this. One was found in Cycle D — by a human, during
   validation, not by any gate.

## Operator decisions — settled 2026-07-31, before any item started

Rule 3 says these are answered before work begins rather than parked in a checkbox. All five
were put to the operator at scoping time and answered.

1. **Sequencing: both (a) and (b).** Cycle D was validated to `done` the same day — all
   twelve items, under a one-time authorization recorded in `cycles/cycle-d.md`. The
   dependency deadlock is therefore not blocking Cycle E. **`E-B1` stays first anyway**: the
   defect is real, it will block the next cycle and every cycle after it, and it is cheap.
   Its urgency dropped; its position did not.
2. **`E-B8`: the hook runs `check`.** The operator declined the weaker hook and the
   timeout-only fix, accepting slower commits in exchange for a commit that keeps proving
   something. The item was rewritten accordingly — including the case the naive version gets
   wrong (`red`, where the suite is meant to fail) and the case that actually bit
   (no item `in-progress`, so nothing ran the tests at all).
3. **`E-B9` is in.** `Validated-by` authorship is enforced.
4. **`E-B10` Part 2 is in.** The `[~]` ruled-unmet marker is built, and `D-B12`'s core-LOC
   bullet is its first real use.
5. **`E-B12`: push to a branch, verify, then merge.** The operator chose this over pushing
   to `main` first and over deferring the real install to Cycle F. `main` keeps serving the
   old code until the front door is proven, so the documented URL never hands a stranger a
   broken install. The scope was rewritten to match.

`D-B3.B5` — the checked-but-false criterion found while validating Cycle D — is also in,
inside `E-B11`.

## What Cycle E inherits that is not a filed bug

Recorded so it is not rediscovered:

1. **Twelve `Validated-by` values are agent-transcribed and known to be.** `E-B9` must not
   grandfather them silently alongside `pre-D-B5 legacy`. See `cycles/cycle-d.md`, "The
   obligation this creates on Cycle E".
2. **Cycle D's smoke test never touched the clone path.** `E-B12` closes it.
3. **A test that pins a status pins a moment.** `test_d_b5_at_review_declares_an_empty_validated_by`
   asserted D-B5 was at `review`; validating the cycle broke it. It was de-pinned to assert
   the invariant instead — that `Status` and `Validated-by` agree. Worth watching for the
   same shape elsewhere when items move.

## Findings from scaffolding this cycle, 2026-07-31

Creating the twelve item files exercised the framework on a shape it had never seen — a
bulk, multi-item, no-status-change commit — and produced three findings plus two live
confirmations. Recorded here rather than as inline bug tables, because `D-B10.B3` makes a
`| Status | … |` table in a detail file dangerous until `E-B5` lands.

**Live confirmations (no new item needed):**

- **`D-B10.B3`, reproduced by the item that documents it.** `E-B5.md`'s own Scope bullet
  contains the prose `` `| Status | … |` ``. Staged, that diff line reaches
  `validate_backlog.py:319`, splits to `cells[2] == "…"`, and the hook reported
  `status changes staged for: E-B5` on a commit that changed no status. **`E-B5` should use
  this as its regression fixture** — it is more convincing than a synthetic one.
- **`D-B10.B1` / `E-B4` scope bullet 1, confirmed live.** `validate_backlog.py:384` returns
  early only when *no* backlog path is staged; otherwise the `<type>(<ID>):` format check
  runs unconditionally, status change or not. A twelve-file scaffold commit with an honest
  descriptive subject was refused. The premise `E-B4` was written on is now observed, not
  inferred.

**New findings, not among the ten:**

1. **The pre-commit validator checks the working tree, not the index — so a multi-item
   scaffold is impossible.** While committing item 1 of 12, the other eleven files exist on
   disk with no index rows and are reported as orphaned B-items. The only ways through are
   to move the untracked files aside between commits, or to bypass. Cycle D's own items were
   created in one commit, before `D-B10` existed; that route is now closed and nothing
   replaced it. **Owner: `E-B4`**, which already owns install-and-commit hygiene. Add a scope
   bullet and a test: scaffolding N items must be possible without moving files or bypassing.
2. **A commit may name one B-item and touch any number of others** when no status changes.
   `effa4e7` is titled `docs(E-B1): …` and edits all twelve item files; the hook accepted it
   because `changed` was empty, so the named ID is validated against nothing. The effect is
   attribution: `review_packet._item_commits` matches on the subject, so `E-B1`'s Diff
   section now shows eleven other items' changes. It produces no false gap, because
   `BOOKKEEPING` exempts `backlog-items/`. **Owner: `E-B4`.** Low severity — record the
   limit, or require the named ID to be among the files touched.
3. **A fresh install can be born with a stale `AGENTS.md`** — new bug, severity **high**,
   found by chasing what first looked like test flakiness. **Owner: a new item in Phase 1;
   the reviewer suggests folding it into `E-B3`**, which already owns the
   framework-owned/user-owned split and the freshness gate's relationship to it.

   **Symptom.** `tests/test_smoke_end_to_end.py` intermittently reports 4 failed, 207 passed.
   The four are
   `test_gate_passes_once_its_condition_is_met[red-gate-passes-on-observed-failure]`,
   `…[deletion-target-passes-once-path-is-gone]`,
   `test_finding_an_empty_suite_satisfies_the_red_gate` and
   `test_finding_a_collection_error_records_no_per_test_evidence`. Every one fails on the
   same underlying assertion:

   ```
   GATE BLOCKED — Cannot advance from 'document (pre)' to 'red':
     - AGENTS.md is stale — run python scripts/megaplan/compile_agents.py
   ```

   **Cause.** `scripts/bootstrap.py:170` copies with `shutil.copy2`, which preserves mtimes.
   `AGENTS.md` and `docs/methodology.md` therefore land in the installed project carrying the
   **framework checkout's** timestamps, and `check_agents_freshness`
   (`scripts/verify_workflow.py:186`) compares them with `>`. Whether a brand-new project's
   freshness gate is green is thus inherited from whichever of two files happened to be
   touched last on the machine that produced the install — a property of someone else's disk,
   not of the user's project.

   **Why it looked flaky.** It is not a race. It tracks the relative mtimes of two files in
   this working tree, which drift as anyone edits or regenerates them. Confirmed by hand:
   `touch docs/methodology.md` then `pytest` deterministically fails
   `tests/test_verify_workflow.py::test_the_same_gates_pass_against_the_current_d_b4` — a
   *different* test, which runs the real `document-post` gate against this repo. That second
   failure is the same coupling seen from the other side, and it means **a bare `touch` with
   no content change and nothing in `git status` reddens the suite.**

   **Two defects, one root.** (a) Install freshness must not depend on the source checkout's
   timestamps — the bootstrap should stamp the generated artifact newer than its source, or
   the check should compare content rather than mtime. (b) Tests that run gates against
   `FRAMEWORK_REPO` inherit the working tree's mtimes and are not hermetic; they should
   operate on a fixture copy with controlled timestamps.

   **Note the irony for the record:** `D-B9` chose a generator over a drift *test* on the
   grounds that "drift becomes unrepresentable rather than detectable". The generator is
   sound; the *freshness gate* guarding it is the part that reports drift that does not
   exist.
