# Cycle D — Make the reliability layer real (subtraction cycle)

> **Status**: pending
> **Author**: reviewer (handoff to implementing agent)
> **Date**: 2026-07-30
> **Pedigree**: post-Cycle-C review, three rounds

This is a **cycle scoping doc**, not a substitute for backlog items. The implementing
agent's first act is to create `docs/megaplan/backlog-items/D-B1.md` … `D-B11.md` from
`templates/backlog-item.md` using the definitions below, and to add all eleven rows to
`docs/megaplan/backlog.md`.

---

## Why this cycle exists

Megaplan v1 was documentational. It solved the memory problem and it worked.
v2 added a reliability layer. Cycle C was that layer's first real trial, and it
did not catch a single defect: **~15 defects were found across three review rounds,
zero of them by a gate.**

The audit explains why without needing any other theory. Every gate in the system
falls into one of two kinds:

- **World-gates** measure something real (a file exists; the test suite ran and passed).
  An agent satisfies these only by doing the work.
- **Declaration-gates** read a field the agent wrote about itself. An agent satisfies
  these by typing.

Current inventory: **three world-gates — two of them opt-in behind `--run-verifier` —
and nine declarations, two of which switch the world-gates off**
(`Wiki-Impact: none`, `Verification: manual`).

The sharpest instance: `red → green`, the transition guarding the rule the operator
calls mandatory, is enforced by

```python
elif current_step == "red":
    test_plan = parse_markdown_section(content, "Test plan")
    if not test_plan or test_plan.strip() in ("", "—", "-"):
        errors.append("Gate FAIL: No test plan defined in B-item")
```

It checks that a paragraph is non-empty. It never runs a test, and nowhere in the
workflow is a test ever *required to fail*. Across four cycles there has never been
a `red:` commit.

One point in megaplan's favour, which sets this cycle's strategy: **the checks that
exist are sound.** `validate_backlog.py`'s orphan detector found real drift the instant
it was aimed at the example project. The defect was coverage and wiring, not logic.
So Cycle D does not rebuild megaplan. It (a) converts the declarations that matter
into world-gates, (b) gives the human operator the one gate the agent cannot
self-authorize, and (c) deletes the subsystems that consume the complexity budget
without measuring anything.

**Net target**: ≈ −1,400 LOC, ≈ +150 LOC of gates that measure the world,
~30 concepts down to ~12.

---

## Operating rules for this cycle (non-negotiable)

1. **No new features.** This is a subtraction cycle. Any capability not listed in an
   item's Scope is out of scope, including "while I was in there" improvements.
2. **One commit per B-item**, message `<type>(D-B<N>): <summary>`. No blob commits.
   Cycle C shipped 34 files under "Refactor and enhance the Simple Todo API project";
   that must not recur.
3. **Do not mark anything `done`.** Set `Status: review` and hand back. `done` is the
   operator's word, not the agent's. Use this convention manually from D-B1 onward,
   before D-B5 formalises it.
4. **Every Scope bullet needs a matching Test plan row.** Cycle C's two escaped bugs —
   the `.gitignore` substring match and `os.isabs` — were both the one fix in their
   item with no test. Untested fix = broken fix. This is now a rule.
5. **Never edit a claim to match the output.** If what shipped differs from the item's
   `Outcome`, record the deviation in `## Notes` and leave the original text standing.
   Silently rewriting four `Outcome` sections to match reality is what made round two
   of review necessary.
6. **Never satisfy a failing check by changing the world instead of the check.**
   Cycle C made the framework's self-test pass by installing megaplan into megaplan
   and committing the copy. The copy had diverged by 82 lines within 24 hours, and the
   self-test then attested to the stale copy while being structurally blind to source
   edits. When a check fails on the framework repo, fix the check or exempt the repo
   explicitly — do not manufacture the state the check wants.
7. **Verify claims against the artifact before reporting.** `megaplan.py init`,
   `check --project-dir` and "custom verifier overrides" were all reported complete
   while crashing or absent. Run the command you are about to claim works.
8. **Bootstrapping honesty.** D-B1 and D-B2 necessarily run under the current weak
   gates. From D-B3 onward, each item is subject to the gates already landed. Say so
   in each item's Notes rather than pretending uniform enforcement.

---

## Sequencing

```
Phase 1 — stop the bleeding (Cycle C escapes)
  D-B1  os.path.isabs fix + coverage            (pedigree C-B3)
  D-B2  remove committed self-install           (pedigree C-B1)

Phase 2 — make the reliability layer measure the world
  D-B3  red/green evidence gates; verifier always on
  D-B4  claim gates: checkboxes + Target paths
  D-B5  `review` status + Validated-by gate
  D-B6  `megaplan review` packet                (needs D-B3, D-B5)

Phase 3 — subtraction
  D-B7  extract Layer 3 / AI wiki
  D-B8  bootstrap → clone+copy; delete bootstrap.ps1
  D-B9  collapse SKILL.md to a pointer
  D-B10 hook enforces one-commit-per-B-item
  D-B11 validate every docs/megaplan/ tree in the repo
```

---

# Phase 1 — Stop the bleeding

## D-B1: `os.path.isabs` fix and `check --project-dir` coverage

| Field | Value |
|-------|-------|
| ID | D-B1 |
| Status | pending |
| Workflow Step | document (pre) |
| Owner | — |
| Verification | TDD |
| Wiki-Impact | none |
| Depends on | — |
| Target | `scripts/verify_workflow.py`, `tests/test_verify_workflow.py` |
| Last updated | 2026-07-30 |

### Outcome

`megaplan.py check <item> --project-dir <path>` runs to completion instead of raising
`AttributeError`, and a test covers the flag so the regression cannot recur.

### Scope

- [ ] `scripts/verify_workflow.py:473` — `os.isabs` → `os.path.isabs`.
- [ ] Add a test invoking `check <item> --project-dir <tmp>` and asserting exit code
      0 or a *gate* failure — never a traceback.
- [ ] Audit the file for other `os.<pathfn>` typos (`os.join`, `os.dirname`,
      `os.exists`, `os.relpath`, `os.basename`) and fix any found.

### Non-goals

- Any other change to `cmd_check` behaviour.

### Test plan

| Level | File | Intent |
|-------|------|--------|
| Unit | `tests/test_verify_workflow.py` | `check <item> --project-dir <tmp>` exits 0/1 with no `AttributeError` on stderr. |
| Unit | `tests/test_verify_workflow.py` | `check <item> --project-dir <abs path>` resolves the same item as the relative form. |

### Verification & Acceptance Criteria

- [ ] `python scripts/verify_workflow.py check docs/megaplan/backlog-items/D-B1.md` passes.
- [ ] `pytest` passes; `ruff check .` clean.
- [ ] No `AttributeError` reachable from any documented `megaplan.py` invocation
      (verify by running every subcommand with every documented flag).
- [ ] Status `review` in both `backlog.md` and this file, same commit.

### Traceability

- Pedigree: C-B3 (unified CLI runner) — bug escaped because no test covered the flag.

---

## D-B2: Remove the committed self-install; framework repo explicitly exempt

| Field | Value |
|-------|-------|
| ID | D-B2 |
| Status | pending |
| Workflow Step | document (pre) |
| Owner | — |
| Verification | TDD |
| Wiki-Impact | none |
| Depends on | — |
| Target | `scripts/megaplan/` (delete), `docs/megaplan/methodology.md` (delete), `docs/megaplan/.integrity-manifest.json` (delete), `scripts/verify_workflow.py`, `.gitignore`, `README.md` |
| Last updated | 2026-07-30 |

### Outcome

The framework repo contains exactly one copy of its own source. `--selftest` states
plainly that it is an install-verification tool and refuses to run in the framework
repo rather than emitting a false OK.

### Scope

- [ ] `git rm -r scripts/megaplan/` (10 duplicated scripts, incl. a second `bootstrap.py`).
- [ ] `git rm docs/megaplan/methodology.md` (byte-identical dupe of `docs/methodology.md`).
- [ ] `git rm docs/megaplan/.integrity-manifest.json`.
- [ ] Add `scripts/megaplan/` and `docs/megaplan/.integrity-manifest.json` to `.gitignore`
      so a stray local bootstrap cannot be committed again.
- [ ] `cmd_selftest`: when the repo is the framework source (detect via a tracked
      marker that cannot be faked by a target project — e.g. `templates/` **and**
      `skills/` **and** `scripts/bootstrap.py` all present), exit non-zero with
      `--selftest verifies an installed project; this is the framework source.`
      **Do not** print OK, and **do not** reintroduce the removed bypass.
- [ ] Remove `SPEC.md` from the framework's own `.gitignore` or untrack `SPEC.md` —
      currently it is both tracked and ignored, which is incoherent. Pick one and
      document the choice in `README.md`.

### Non-goals

- Changing manifest or hash logic for real installs. Tamper detection now works
  correctly (verified: a one-line edit to an installed script is caught) and must
  not be touched.

### Test plan

| Level | File | Intent |
|-------|------|--------|
| Unit | `tests/test_verify_workflow.py` | `--selftest` in the framework repo exits non-zero with the exemption message. |
| Unit | `tests/test_verify_workflow.py` | `--selftest` on a fresh bootstrapped install still exits 0. |
| Unit | `tests/test_verify_workflow.py` | Tampering with one installed script still yields a hash-mismatch failure. |
| Unit | `tests/test_install_docs.py` | No path under `scripts/megaplan/` is tracked in the framework repo. |

### Verification & Acceptance Criteria

- [ ] `git ls-files scripts/megaplan/` returns nothing.
- [ ] `python scripts/megaplan.py selftest` in the framework repo exits non-zero
      with the exemption message.
- [ ] `pytest` passes; `ruff check .` clean.
- [ ] Status `review` in both files, same commit.

### Traceability

- Pedigree: C-B1 (verification hardening) — the self-test bypass was replaced by a
  committed self-install, which is the same defect wearing different clothes.

---

# Phase 2 — Make the reliability layer measure the world

## D-B3: Red/green evidence gates; verifier always on

**This is the item the cycle exists for.** If only one item ships, ship this one.

| Field | Value |
|-------|-------|
| ID | D-B3 |
| Status | pending |
| Workflow Step | document (pre) |
| Owner | — |
| Verification | TDD |
| Wiki-Impact | none |
| Depends on | D-B1 |
| Target | `scripts/verify_workflow.py`, `docs/megaplan/.workflow-state.json` (new), `templates/backlog-item.md`, `AGENTS.md`, `docs/methodology.md` |
| Last updated | 2026-07-30 |

### Outcome

`red` and `green` are enforced by running the test suite, not by reading prose.
An agent cannot enter `green` without megaplan having *observed* a failing test and
then observed that same test pass. The verifier is no longer opt-in.

### Scope

- [ ] **`document (pre)` → `red`**: run the resolved test command. Require exit
      **non-zero**. If it passes, BLOCK with:
      `red requires a failing test — the suite currently passes. Write the test first.`
- [ ] On a successful red, write `docs/megaplan/.workflow-state.json`:
      `{ "<item-id>": { "step": "red", "test_cmd": "...", "failing": [<node ids>], "sha": "<HEAD>", "recorded_at_commit": "<sha>" } }`.
- [ ] **`red` → `green`**: re-run the test command **live** (never trust the file for
      the pass result). Require every recorded failing node ID to now pass, and no new
      failures. If no red record exists for the item, BLOCK with:
      `no red recorded for <id> — cannot enter green.`
- [ ] Resolve the test command through the existing `load_custom_verifiers()`
      (`.megaplan.json` or the `## Verifiers` table in `megaplan.md`), falling back to
      the current auto-detection. Reuse it; do not write a second resolver.
- [ ] **Remove `--run-verifier` as a gate switch.** Test and lint stages run on every
      `check`. Keep the flag as a deprecated no-op for one release, warning on stderr.
- [ ] **Node-ID fallback**: if per-test IDs cannot be parsed for the detected runner,
      degrade to suite-level (`must fail at red`, `must pass at green`) and print
      `advisory: per-test tracking unavailable for <runner>; using suite-level red/green`.
      Never silently skip the gate.
- [ ] **Replace the `Verification: manual` blanket bypass** with a narrow escape:
      `Verification: none` is valid only if (a) it is declared during
      `document (pre)` and recorded in `.workflow-state.json` **before** any code, and
      (b) the item's `## Notes` documents the manual validation commands and their
      output. An item with `Verification: none` may not claim TDD anywhere. Retroactively
      adding it at `green` is rejected: `Verification changed after red — reopen at document (pre).`
- [ ] Update `AGENTS.md`, `docs/methodology.md`, `templates/backlog-item.md` to describe
      the observed red/green loop. Remove the wording that implies `--run-verifier` is
      how tests get run.

### Non-goals

- Enforcing test *quality* (coverage, assertion strength). Out of scope.
- Blue-step enforcement beyond "tests still pass" — no refactor detection.
- Multi-runner support beyond one Python and one JS runner.

### Test plan

| Level | File | Intent |
|-------|------|--------|
| Unit | `tests/test_verify_workflow.py` | `document (pre)` → `red` blocks when the suite passes; message names the reason. |
| Unit | `tests/test_verify_workflow.py` | `document (pre)` → `red` succeeds on a failing suite and writes `.workflow-state.json` with the failing node IDs. |
| Unit | `tests/test_verify_workflow.py` | `red` → `green` blocks when no red record exists for the item. |
| Unit | `tests/test_verify_workflow.py` | `red` → `green` blocks when a recorded failing test still fails. |
| Unit | `tests/test_verify_workflow.py` | `red` → `green` blocks when a *new* test failure appeared since red. |
| Unit | `tests/test_verify_workflow.py` | `red` → `green` passes when exactly the recorded tests now pass. |
| Unit | `tests/test_verify_workflow.py` | Hand-edited `.workflow-state.json` claiming green cannot fake the pass check (live re-run wins). |
| Unit | `tests/test_verify_workflow.py` | Custom `test` command from `.megaplan.json` is used in preference to auto-detection. |
| Unit | `tests/test_verify_workflow.py` | Unparseable runner output degrades to suite-level with the advisory printed. |
| Unit | `tests/test_verify_workflow.py` | `Verification: none` added after red is rejected. |
| Unit | `tests/test_verify_workflow.py` | `Verification: none` without a populated `## Notes` is rejected. |
| Unit | `tests/test_verify_workflow.py` | `check` runs the verifier with no `--run-verifier`; passing the flag warns but behaves identically. |

### Verification & Acceptance Criteria

- [ ] Every row in the Test plan exists and passes.
- [ ] `grep -n "if run_verifier" scripts/verify_workflow.py` returns nothing.
- [ ] Manual end-to-end in a scratch repo: write a failing test → `check` advances to
      `red`; attempt `green` before fixing → blocked; fix → `green` advances. Paste the
      three transcripts into `## Notes`.
- [ ] `pytest` passes; `ruff check .` clean.
- [ ] Status `review` in both files, same commit.

### Traceability

- Glossary: add `red`, `green`, `world-gate`, `declaration-gate`.
- ADR: **required** — `ADR-002: red/green is enforced by observation, not declaration`.
  Hard to reverse, surprising without context, genuine trade-off (slower gates vs.
  enforceable TDD).

---

## D-B4: Claim gates — checkboxes and `Target` paths

| Field | Value |
|-------|-------|
| ID | D-B4 |
| Status | pending |
| Workflow Step | document (pre) |
| Owner | — |
| Verification | TDD |
| Wiki-Impact | none |
| Depends on | D-B1 |
| Target | `scripts/verify_workflow.py`, `scripts/_mdparse.py` |
| Last updated | 2026-07-30 |

### Outcome

An item cannot reach the final step with unchecked scope boxes, a missing
acceptance-criteria section, or `Target` paths that do not exist on disk.

### Scope

- [ ] At `document (post)` → `COMPLETE`: every checkbox under `## Scope` and
      `## Verification & Acceptance Criteria` must be `[x]`. BLOCK listing each
      unchecked line verbatim.
- [ ] Both sections must **exist**. A missing `## Verification & Acceptance Criteria`
      is a block, not a shrug. (Three of five Cycle C items omitted it; `compile_spec`
      printed `No acceptance criteria defined.` and the gate passed.)
- [ ] Every path in the `Target` metadata field must exist on disk. Support
      comma-separated and backtick-quoted lists. BLOCK naming each missing path.
      (C-B4 shipped `Target: examples/todo-app`, which never existed.)
- [ ] `compile_spec.py` must **fail** rather than emit `No acceptance criteria defined.`

### Non-goals

- Judging whether a checked box is *true*. That is the operator's job (D-B5/D-B6).

### Test plan

| Level | File | Intent |
|-------|------|--------|
| Unit | `tests/test_verify_workflow.py` | One unchecked Scope box blocks COMPLETE; message quotes the line. |
| Unit | `tests/test_verify_workflow.py` | Missing `## Verification & Acceptance Criteria` blocks COMPLETE. |
| Unit | `tests/test_verify_workflow.py` | A non-existent `Target` path blocks COMPLETE and is named. |
| Unit | `tests/test_verify_workflow.py` | Multi-path, backtick-quoted `Target` parses; all-present passes. |
| Unit | `tests/test_compile_spec.py` | An item with no acceptance criteria makes `compile_spec` exit non-zero. |
| Regression | `tests/test_verify_workflow.py` | Each of C-B1…C-B5 as they were at commit `6d3e879` is rejected by these gates. |

### Verification & Acceptance Criteria

- [ ] The regression test above fails against `6d3e879` content and passes against current.
- [ ] `pytest` passes; `ruff check .` clean.
- [ ] Status `review` in both files, same commit.

### Traceability

- Pedigree: C-B1…C-B5 — 22 unchecked boxes on items marked `done`.

---

## D-B5: `review` status and the `Validated-by` gate

| Field | Value |
|-------|-------|
| ID | D-B5 |
| Status | pending |
| Workflow Step | document (pre) |
| Owner | — |
| Verification | TDD |
| Wiki-Impact | none |
| Depends on | D-B4 |
| Target | `scripts/validate_backlog.py`, `scripts/verify_workflow.py`, `templates/backlog-item.md`, `templates/backlog.md`, `AGENTS.md`, `docs/methodology.md` |
| Last updated | 2026-07-30 |

### Outcome

The agent can declare work finished but cannot declare it accepted. `done` requires a
human-authored `Validated-by` line. This is the one gate in megaplan the agent cannot
self-authorize.

### Scope

- [ ] Add `review` to the status vocabulary, between `in-progress` and `done`:
      *"Agent believes the item is complete; awaiting operator validation."*
- [ ] Add a `Validated-by` metadata field, default `—`.
- [ ] `validate_backlog.py` **errors** when an item's status is `done` and
      `Validated-by` is `—`/empty: `<id> is done but not validated — use 'review'.`
- [ ] `verify_workflow.py` blocks the `COMPLETE` transition when the target status is
      `done` without `Validated-by`, and points at `review` instead.
- [ ] Document plainly in `AGENTS.md` and `docs/methodology.md`: **an agent must never
      write `done` or `Validated-by`.** Both are the operator's.
- [ ] Trim the status vocabulary while here: `pending`, `in-progress`, `review`, `done`,
      `superseded`. Drop the "projects can extend" note and `ready`/`blocked`/`external`
      — they existed only for an example that no longer exists.

### Non-goals

- Any signature, cryptographic or otherwise. A plain-text name is sufficient; the
  point is that the agent is instructed not to write it and the gate makes its absence
  visible.

### Test plan

| Level | File | Intent |
|-------|------|--------|
| Unit | `tests/test_validate_backlog.py` | `done` + empty `Validated-by` is an error. |
| Unit | `tests/test_validate_backlog.py` | `done` + populated `Validated-by` passes. |
| Unit | `tests/test_validate_backlog.py` | `review` is accepted everywhere `in-progress` is. |
| Unit | `tests/test_validate_backlog.py` | Retired statuses (`ready`/`blocked`/`external`) are rejected. |
| Unit | `tests/test_verify_workflow.py` | COMPLETE → `done` without `Validated-by` is blocked and suggests `review`. |
| Unit | `tests/test_install_docs.py` | `AGENTS.md` and `methodology.md` both state the agent must not write `done`. |

### Verification & Acceptance Criteria

- [ ] Cycle C's five items, currently `done` with no `Validated-by`, are flagged by
      `validate_backlog.py`. Either backfill them under operator instruction or set
      them to `review` — **do not** self-populate `Validated-by` to clear the error.
- [ ] `pytest` passes; `ruff check .` clean.
- [ ] Status `review` in both files, same commit.

### Traceability

- ADR: `ADR-003: done is the operator's word` — hard to reverse, surprising, trade-off
  (agent throughput vs. trustworthy status).

---

## D-B6: `megaplan review` — the operator's review packet

| Field | Value |
|-------|-------|
| ID | D-B6 |
| Status | pending |
| Workflow Step | document (pre) |
| Owner | — |
| Verification | TDD |
| Wiki-Impact | none |
| Depends on | D-B3, D-B5 |
| Target | `scripts/megaplan.py`, `scripts/review_packet.py` (new) |
| Last updated | 2026-07-30 |

### Outcome

`megaplan.py review <item>` prints everything the operator needs to accept or reject an
item, in one pass, without reading the repo by hand. Megaplan gains its first feature
that serves the human's role rather than the agent's.

### Scope

- [ ] `review <item>` prints, in order:
      1. **Claims** — `Outcome`, `Scope` bullets, `Target`.
      2. **Evidence** — the item's `.workflow-state.json` entry: test command, the
         node IDs observed failing at red, and their live status now.
      3. **Diff** — files changed since the item entered `document (pre)`
         (`git diff --stat <recorded_at_commit>..HEAD`), flagging any file **not**
         listed in `Target`.
      4. **Checks** — current `validate_backlog` and gate results for the item.
      5. **Gaps** — Scope bullets with no matching Test plan row; `Target` paths absent
         from the diff; acceptance boxes checked but unbacked by evidence.
- [ ] Exit 0 when nothing suspicious is found, 1 when the Gaps section is non-empty.
- [ ] `--format md` for pasting into a review thread.

### Non-goals

- Rendering a verdict. The packet informs the operator; it does not decide.
- Any network or LLM call. Deterministic, offline, no dependencies.

### Test plan

| Level | File | Intent |
|-------|------|--------|
| Unit | `tests/test_review_packet.py` | A clean item produces empty Gaps and exit 0. |
| Unit | `tests/test_review_packet.py` | A file changed outside `Target` appears in Gaps; exit 1. |
| Unit | `tests/test_review_packet.py` | A Scope bullet with no Test plan row appears in Gaps. |
| Unit | `tests/test_review_packet.py` | A missing `Target` path appears in Gaps. |
| Unit | `tests/test_review_packet.py` | Absent `.workflow-state.json` entry is reported, not crashed on. |
| Regression | `tests/test_review_packet.py` | Run against C-B4 at `6d3e879`: Gaps names the non-existent `examples/todo-app`. |

### Verification & Acceptance Criteria

- [ ] The C-B4 regression test proves the packet would have caught a real Cycle C defect.
- [ ] `pytest` passes; `ruff check .` clean.
- [ ] Status `review` in both files, same commit.

---

# Phase 3 — Subtraction

## D-B7: Extract Layer 3 / the AI wiki

| Field | Value |
|-------|-------|
| ID | D-B7 |
| Status | pending |
| Workflow Step | document (pre) |
| Owner | — |
| Verification | TDD |
| Wiki-Impact | none |
| Depends on | — |
| Target | `scripts/ingest_wiki.py`, `scripts/validate_wiki.py`, `scripts/_wiki_map.py`, `templates/wiki/`, `scripts/validate_backlog.py`, `scripts/verify_workflow.py`, `scripts/compile_spec.py`, `templates/backlog-item.md`, `docs/methodology.md`, `AGENTS.md` |
| Last updated | 2026-07-30 |

### Outcome

The wiki subsystem is removed from core megaplan and preserved as an optional add-on.
Core drops ~493 LOC, ~60 lines of the densest methodology prose, and ~8 concepts.

### Scope

- [ ] Move `ingest_wiki.py`, `validate_wiki.py`, `_wiki_map.py`, `templates/wiki/`
      and their tests to `contrib/wiki/` (kept in-repo, not installed by default,
      not imported by any core script).
- [ ] Remove the wiki section from `docs/methodology.md` and `AGENTS.md`; leave a
      three-line pointer at `contrib/wiki/README.md`.
- [ ] Retire the `Wiki-Impact` field from `templates/backlog-item.md` and from
      `validate_backlog.py`'s checks. It was waived 100% in all five cycles — every
      advisory built on it emitted pure noise.
- [ ] Remove `waiver_advisory()`, `freshness_advisory()` and the Layer 3 wiki reminder
      (0-B3's and 0-B4's output). Mark `ADR-001` superseded with a one-line reason.
- [ ] Remove wiki context from `compile_spec.py`'s `SPEC.md` output and Layer 3 from
      `check_step_gate`.
- [ ] `--with-wiki` in both bootstraps becomes an error directing the user to `contrib/`.

### Non-goals

- Deleting the idea or the git history. This is extraction, not repudiation — the
  hypothesis is unvalidated, not disproven.

### Test plan

| Level | File | Intent |
|-------|------|--------|
| Unit | `tests/test_validate_backlog.py` | An item with no `Wiki-Impact` field validates. |
| Unit | `tests/test_verify_workflow.py` | `document (post)` → `COMPLETE` runs with no wiki present and no advisories. |
| Unit | `tests/test_compile_spec.py` | `SPEC.md` contains no wiki context section. |
| Unit | `tests/test_bootstrap.py` | `--with-wiki` exits non-zero with the pointer message. |
| Unit | `tests/test_install_docs.py` | No core script imports anything under `contrib/`. |

### Verification & Acceptance Criteria

- [ ] `grep -rn "wiki" scripts/ templates/ AGENTS.md` returns only the pointer.
- [ ] Core script LOC drops by ≥ 450; record before/after in `## Notes`.
- [ ] `pytest` passes; `ruff check .` clean.
- [ ] Status `review` in both files, same commit.

---

## D-B8: Bootstrap by clone-and-copy; delete `bootstrap.ps1`

| Field | Value |
|-------|-------|
| ID | D-B8 |
| Status | pending |
| Workflow Step | document (pre) |
| Owner | — |
| Verification | TDD |
| Wiki-Impact | none |
| Depends on | D-B2, D-B7 |
| Target | `scripts/bootstrap.py`, `scripts/bootstrap.ps1` (delete), `README.md`, `docs/methodology.md` |
| Last updated | 2026-07-30 |

### Outcome

The stated goal — *point it at the GitHub repo and it installs* — is met by
`git clone --depth 1`, in roughly 60 lines instead of 704 plus a PowerShell twin.
The integrity manifest and self-test are preserved unchanged.

### Scope

- [ ] Replace tarball download + extraction with
      `git clone --depth 1 --branch <ref> <url> <tmpdir>`, then copy.
- [ ] Delete `_safe_extractall`, `_pax_global_header_toplevel`, `_tarball_url_for`,
      the Releases-API version resolution, and their tests. The CVE-2007-4559 defence
      existed only because extraction was hand-rolled; with `git clone` there is no
      archive to attack.
- [ ] `--ref` maps to `--branch` (tags and branches alike); default resolves via
      `git ls-remote --tags` or falls back to the default branch.
- [ ] Delete `scripts/bootstrap.ps1`. Python 3.10+ is already a hard prerequisite, so
      the Python bootstrap covers Windows. Update the README's Windows section to
      `python -c "..."` or a two-step clone.
- [ ] **Keep unchanged**: `.integrity-manifest.json` generation, the SHA-256 self-test,
      the pre-commit hook install, path rewriting, and the `.gitignore` handling — all
      verified working after Cycle C.
- [ ] Add `git` to the documented prerequisites.

### Non-goals

- Changing the installed layout. A project bootstrapped before and after must end up
  byte-identical apart from the manifest.

### Test plan

| Level | File | Intent |
|-------|------|--------|
| Unit | `tests/test_bootstrap.py` | `--from-local` still installs with zero network calls (assert `urlopen`/`subprocess git` unused). |
| Unit | `tests/test_bootstrap.py` | Clone path is exercised against a local bare repo fixture — no internet needed. |
| Unit | `tests/test_bootstrap.py` | Missing `git` produces a friendly message, not a traceback. |
| Unit | `tests/test_bootstrap.py` | Manifest contents identical (modulo hashes) to the pre-change installer. |
| Unit | `tests/test_bootstrap.py` | Tamper detection still catches a one-line edit post-install. |
| Unit | `tests/test_bootstrap.py` | `.gitignore` line-matching still handles `# comment SPEC.md` and `!SPEC.md`. |

### Verification & Acceptance Criteria

- [ ] `scripts/bootstrap.py` ≤ 250 lines; record before/after in `## Notes`.
- [ ] `git ls-files scripts/bootstrap.ps1` returns nothing.
- [ ] Byte-comparison of a pre- and post-change install (excluding the manifest) is
      identical; paste the `diff -r` output into `## Notes`.
- [ ] `pytest` passes; `ruff check .` clean.
- [ ] Status `review` in both files, same commit.

---

## D-B9: Collapse `SKILL.md` to a pointer; single-source `AGENTS.md`

| Field | Value |
|-------|-------|
| ID | D-B9 |
| Status | pending |
| Workflow Step | document (pre) |
| Owner | — |
| Verification | TDD |
| Wiki-Impact | none |
| Depends on | D-B7 |
| Target | `skills/megaplan/SKILL.md`, `AGENTS.md`, `docs/methodology.md`, `tests/test_install_docs.py` |
| Last updated | 2026-07-30 |

### Outcome

One body of methodology prose. `SKILL.md` becomes a short harness-facing pointer, and
a test prevents the three-way drift that has already produced three defects.

### Scope

- [ ] Reduce `skills/megaplan/SKILL.md` to frontmatter plus ~10 lines: what megaplan
      is, how to adopt it, and a pointer to `AGENTS.md` / `docs/methodology.md`.
- [ ] Move any content that exists **only** in `SKILL.md` into `AGENTS.md` first —
      specifically the **K.I.S.S. / anti-bloat section**, which C-B2 claimed to have
      put in `AGENTS.md` and did not. `AGENTS.md` is the only file installed at a
      project root, so this content currently reaches nobody.
- [ ] Fix both dead `methodology.md` links in `SKILL.md` (line 127 still points at
      `references/methodology.md`; only the second occurrence was ever corrected).
- [ ] Add a drift test: any `##` heading in `AGENTS.md` that names a rule must not
      contradict `docs/methodology.md`; `SKILL.md` must stay under 40 lines.
- [ ] Remove the duplicated Quick start from `docs/methodology.md` (it restates the README).

### Non-goals

- Rewriting the methodology's content. This is de-duplication only. Content trimming
  belongs to the items that own each subsystem.

### Test plan

| Level | File | Intent |
|-------|------|--------|
| Unit | `tests/test_install_docs.py` | `SKILL.md` ≤ 40 lines. |
| Unit | `tests/test_install_docs.py` | `AGENTS.md` contains the K.I.S.S./anti-bloat section. |
| Unit | `tests/test_install_docs.py` | Every relative link in `SKILL.md` and `AGENTS.md` resolves to an existing file. |
| Unit | `tests/test_install_docs.py` | No `## ` heading text present in `SKILL.md` is absent from `AGENTS.md`. |

### Verification & Acceptance Criteria

- [ ] Link checker passes on `AGENTS.md`, `SKILL.md`, `README.md`, `docs/methodology.md`.
- [ ] `pytest` passes; `ruff check .` clean.
- [ ] Status `review` in both files, same commit.

### Traceability

- Pedigree: C-B2 — claimed a `SKILL.md`/`AGENTS.md` sync and delivered the opposite.

---

## D-B10: Pre-commit hook enforces one commit per B-item

| Field | Value |
|-------|-------|
| ID | D-B10 |
| Status | pending |
| Workflow Step | document (pre) |
| Owner | — |
| Verification | TDD |
| Wiki-Impact | none |
| Depends on | D-B5 |
| Target | `scripts/setup_hooks.py`, `scripts/validate_backlog.py` |
| Last updated | 2026-07-30 |

### Outcome

A commit that changes B-item status must name exactly one B-item ID in its message,
and must not carry status changes for a different item.

### Scope

- [ ] Add a `commit-msg` hook (alongside the existing `pre-commit`) requiring
      `<type>(<ID>): <summary>` when the staged diff touches
      `docs/megaplan/backlog-items/*.md` or a status row in `backlog.md`.
- [ ] Reject a commit whose staged diff changes the status of more than one B-item.
- [ ] Escape hatch: `[megaplan skip]` in the message, which prints a loud warning and
      is recorded — so bypassing is possible but never invisible.
- [ ] `setup_hooks.py` installs both hooks; existing hooks are preserved unless `--force`.

### Non-goals

- Restricting non-status commits (docs, chores, refactors) in any way.

### Test plan

| Level | File | Intent |
|-------|------|--------|
| Unit | `tests/test_setup_hooks.py` | A status change with a bare message is rejected. |
| Unit | `tests/test_setup_hooks.py` | `feat(D-B1): …` with one item's status change is accepted. |
| Unit | `tests/test_setup_hooks.py` | Two items' status changes in one commit are rejected. |
| Unit | `tests/test_setup_hooks.py` | `[megaplan skip]` allows the commit and emits the warning. |
| Unit | `tests/test_setup_hooks.py` | A commit touching no backlog files is unaffected. |

### Verification & Acceptance Criteria

- [ ] Replaying `6d3e879` (5 items, 34 files) against the hook is rejected.
- [ ] `pytest` passes; `ruff check .` clean.
- [ ] Status `review` in both files, same commit.

---

## D-B11: Validate every `docs/megaplan/` tree in the repo

| Field | Value |
|-------|-------|
| ID | D-B11 |
| Status | pending |
| Workflow Step | document (pre) |
| Owner | — |
| Verification | TDD |
| Wiki-Impact | none |
| Depends on | — |
| Target | `scripts/setup_hooks.py`, `scripts/validate_backlog.py` |
| Last updated | 2026-07-30 |

### Outcome

The pre-commit hook validates every `docs/megaplan/` tree in the repository, not only
the one at the root. The orphan detector that would have caught the broken example
project is finally aimed at it.

### Scope

- [ ] `validate_backlog.py --all` discovers every `docs/megaplan/backlog.md` in the repo
      (excluding `.git`, `node_modules`, virtualenvs) and validates each, aggregating
      failures with the tree path in each message.
- [ ] The pre-commit hook uses `--all`.
- [ ] Keep the existing single-path invocation working unchanged.

### Non-goals

- Validating trees outside the repo.

### Test plan

| Level | File | Intent |
|-------|------|--------|
| Unit | `tests/test_validate_backlog.py` | `--all` finds and validates a nested tree under `examples/`. |
| Unit | `tests/test_validate_backlog.py` | A failure in a nested tree exits non-zero and names the tree path. |
| Unit | `tests/test_validate_backlog.py` | `--all` skips `.git`, `node_modules`, `.venv`. |
| Unit | `tests/test_validate_backlog.py` | Single-path invocation is byte-identical in output to before. |
| Regression | `tests/test_validate_backlog.py` | The example project at `6d3e879` (5 orphans) is rejected by `--all`. |

### Verification & Acceptance Criteria

- [ ] The `6d3e879` regression test proves the hook would have blocked the broken example.
- [ ] `pytest` passes; `ruff check .` clean.
- [ ] Status `review` in both files, same commit.

---

## Cycle exit criteria

- [ ] All eleven items at `review`, each in its own commit, each with a `Test plan`
      row for every `Scope` bullet.
- [ ] `python scripts/verify_workflow.py check <item>` demonstrably blocks a fabricated
      green transition — transcript pasted in D-B3's Notes.
- [ ] Regression tests exist proving the new gates would have rejected Cycle C as it
      shipped at `6d3e879` (D-B4, D-B6, D-B10, D-B11).
- [ ] Core script LOC: record the before/after total. Target ≤ 1,900 (from 3,248).
- [ ] `docs/methodology.md` ≤ 200 lines; `AGENTS.md` ≤ 110; `SKILL.md` ≤ 40.
- [ ] No item marked `done`. The operator closes the cycle.

## What would prove Cycle D worked

The operator's stated metric is **review rounds per item trending toward one**
(Cycle C took three and is still open). Cycle D succeeds if the next cycle after it
reaches operator review with no defect that a gate could have caught — and fails, no
matter how much shipped, if the gates again catch zero.
