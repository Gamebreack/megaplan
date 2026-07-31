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
  D-B9  AGENTS.md becomes a build artifact; SKILL.md → pointer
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

### Why the wiki failed — record this so it is not rebuilt the same way

The wiki was the most explicit instance of a good instinct: *documentation intentionally
written for agents, distinct from documentation written for humans.* The instinct is
sound. The implementation chose the wrong axis.

Compare the three attempts in this repo:

| Artifact | Authored or derived | Result |
|---|---|---|
| `SPEC.md` — per-item agent context | **Derived** by script, regenerated per task, freshness-gated | Worked. Has never drifted. |
| AI wiki | **Authored** — `methodology.md` states `pages[]` is "the agent's authored decision" | 100% waived across five cycles, zero real adopters |
| `AGENTS.md` / `SKILL.md` / `methodology.md` | **Hand-maintained in parallel** | Three defects in Cycle C alone |

The dividing line is not *who reads it* — it is *whether a human writes it twice*.
An agent-facing artifact that is **derived** costs nothing and cannot drift. One that is
**authored** rots faster than human docs, because it has no human reader to notice.

Two aggravating factors specific to the wiki:

- **Rationale in agent context argues for its own escape hatch.** The waiver's
  justification ("the wiki is derived/disposable; forcing every item to populate it
  would invert the source-wins relationship") is a ready-made argument for waiving it.
  It was waived every single time.
- **`suggested_pages` vs `pages[]`** deliberately separated the deterministic half from
  the authored half — and then made the authored half the one that mattered.

**If this is revived**, the version that works generates wiki pages from code, ADRs and
the backlog, with a staleness gate — the `SPEC.md` pattern, not the prose pattern.
Record this in `contrib/wiki/README.md` so the next attempt starts from it.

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

## D-B9: `AGENTS.md` becomes a build artifact; `SKILL.md` becomes a pointer

| Field | Value |
|-------|-------|
| ID | D-B9 |
| Status | pending |
| Workflow Step | document (pre) |
| Owner | — |
| Verification | TDD |
| Wiki-Impact | none |
| Depends on | D-B7 |
| Target | `docs/methodology.md`, `scripts/compile_agents.py` (new), `AGENTS.md` (generated), `skills/megaplan/SKILL.md`, `scripts/verify_workflow.py`, `scripts/bootstrap.py`, `tests/test_compile_agents.py` (new), `tests/test_install_docs.py` |
| Last updated | 2026-07-30 |

### Outcome

There is exactly **one authored copy** of every methodology rule. `AGENTS.md` is
generated from `docs/methodology.md` and gated on freshness — the same mechanism
`SPEC.md` already uses, which is the only artifact in megaplan that has never drifted.
Drift becomes unrepresentable rather than detectable.

### Rationale (read before implementing)

The operator's intent is real and worth serving: *documentation written for agents,
distinct from documentation written for humans.* The failed attempts split by
**audience** and authored each copy by hand. The successful one (`SPEC.md`) split by
**derivation**. This item applies the working pattern to `AGENTS.md`.

The two audiences genuinely differ, and the generator must respect the difference:

- **Humans need rationale**; it lets them judge when a rule may be broken.
- **Agents must not receive rationale.** A rule's justification is a ready-made
  argument for its own exception — `Wiki-Impact: none` shipped with its rationale
  attached and was waived 100% of the time across five cycles. The agent copy carries
  imperatives and commands only.
- **Token budget is real for the agent and not for you.** `methodology.md` is a
  reference to consult; `AGENTS.md` is loaded every session.

### Scope

- [ ] Add section markers to `docs/methodology.md`: `<!-- agent -->` … `<!-- /agent -->`
      around content the agent needs, `<!-- human -->` … `<!-- /human -->` around
      rationale, trade-offs, history and onboarding narrative. Every section must carry
      exactly one marker — unmarked content is a compile error, so new prose cannot
      silently miss the agent.
- [ ] `scripts/compile_agents.py` emits `AGENTS.md` from the agent-marked sections:
      preserve headings, tables, commands and imperative rules; drop `<!-- human -->`
      blocks entirely. Deterministic and offline. Emit a
      `<!-- generated from docs/methodology.md — do not edit -->` banner as line 1.
- [ ] **Freshness gate**: `verify_workflow.py` fails when `AGENTS.md` is older than
      `docs/methodology.md`, with `AGENTS.md is stale — run python scripts/compile_agents.py`.
      Reuse the `check_layer1_spec` mtime pattern; do not write a second staleness check.
- [ ] Before generating, fold content that exists **only** in `SKILL.md` into
      `docs/methodology.md` — specifically the **K.I.S.S. / anti-bloat section**, which
      C-B2 claimed to have put in `AGENTS.md` and did not. `AGENTS.md` is the only file
      installed at a project root, so that content currently reaches nobody.
- [ ] Reduce `skills/megaplan/SKILL.md` to frontmatter plus ~10 lines: what megaplan is,
      how to adopt it, and pointers to `AGENTS.md` and `docs/methodology.md`. Fix the
      dead `references/methodology.md` link at line 127 — only the second of the two
      occurrences was ever corrected.
- [ ] Remove the duplicated Quick start from `docs/methodology.md` (it restates the README).
- [ ] `bootstrap.py` installs the generated `AGENTS.md`, and also
      `compile_agents.py` + `docs/methodology.md`, so an installed project can
      regenerate. Add both to `SCRIPT_FILES` / `LAYOUT` as appropriate.
- [ ] **No drift test.** A generator makes drift impossible; a test that detects it is
      the weaker tool. Delete any drift-detection test rather than adding one.

### Non-goals

- Rewriting methodology content. Marking and de-duplication only; content trimming
  belongs to the items that own each subsystem.
- Generating `README.md`. It is human-only and stays authored.
- Templating or a template engine. String assembly from marked sections is sufficient.

### Test plan

| Level | File | Intent |
|-------|------|--------|
| Unit | `tests/test_compile_agents.py` | A `<!-- human -->` block is absent from the generated output. |
| Unit | `tests/test_compile_agents.py` | An `<!-- agent -->` block appears verbatim, tables and code fences intact. |
| Unit | `tests/test_compile_agents.py` | Unmarked content in `methodology.md` is a compile error naming the heading. |
| Unit | `tests/test_compile_agents.py` | Output is byte-identical across two runs (deterministic). |
| Unit | `tests/test_compile_agents.py` | The generated banner is line 1. |
| Unit | `tests/test_verify_workflow.py` | `AGENTS.md` older than `methodology.md` blocks with the regenerate hint. |
| Unit | `tests/test_verify_workflow.py` | Freshly generated `AGENTS.md` passes the gate. |
| Unit | `tests/test_install_docs.py` | Committed `AGENTS.md` matches `compile_agents.py` output exactly. |
| Unit | `tests/test_install_docs.py` | `SKILL.md` ≤ 40 lines. |
| Unit | `tests/test_install_docs.py` | `methodology.md` contains the K.I.S.S./anti-bloat section, and it is `<!-- agent -->`-marked. |
| Unit | `tests/test_install_docs.py` | Every relative link in `AGENTS.md`, `SKILL.md`, `README.md`, `methodology.md` resolves. |
| Unit | `tests/test_bootstrap.py` | A bootstrapped project can run `compile_agents.py` and reproduce its own `AGENTS.md`. |

### Verification & Acceptance Criteria

- [ ] `python scripts/compile_agents.py && git diff --exit-code AGENTS.md` is clean.
- [ ] Authored word count across `methodology.md` + `SKILL.md` + `README.md` drops by
      ≥ 1,500 versus commit `4b94b44`; record before/after in `## Notes`.
- [ ] No rationale prose reaches `AGENTS.md`: confirm by grepping the generated file for
      three phrases that exist only in `<!-- human -->` blocks.
- [ ] `pytest` passes; `ruff check .` clean.
- [ ] Status `review` in both files, same commit.

### Traceability

- Pedigree: C-B2 — claimed a `SKILL.md`/`AGENTS.md` sync and delivered the opposite,
  which is what parallel authorship guarantees eventually.
- ADR: `ADR-004: agent-facing docs are generated, never authored` — records the
  authored-vs-derived rule and the three attempts that established it. Cross-reference
  the wiki post-mortem in D-B7.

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

- [x] All eleven items at `review`, each in its own commit, each with a `Test plan`
      row for every `Scope` bullet.
- [x] `python scripts/verify_workflow.py check <item>` demonstrably blocks a fabricated
      green transition — transcript pasted in D-B3's Notes.
- [x] Regression tests exist proving the new gates would have rejected Cycle C as it
      shipped at `6d3e879` (D-B4, D-B6, D-B10, D-B11).
- [ ] Core script LOC: record the before/after total. Target ≤ 1,900 (from 3,248),
      excluding `compile_agents.py`. **Corrected to ≤ 3,100 by the reviewer; still NOT
      MET — 3,405 total, 3,182 excluding `compile_agents.py`.** Arithmetic below.
- [x] `AGENTS.md` ≤ 110 lines — **corrected to ≤ 200 by the reviewer; met at 193** — and
      **generated** (`compile_agents.py` + `git diff --exit-code AGENTS.md` clean);
      `SKILL.md` ≤ 40 (31). `docs/methodology.md` is now the single authored source, so it
      is not capped — but total *authored* methodology words must drop ≥ 1,500 versus
      `4b94b44`: **4,995 → 3,468, a drop of 1,527.**
- [x] Exactly one authored copy of every rule: no `## ` heading text appears in more
      than one of `methodology.md`, `AGENTS.md`, `SKILL.md` except via generation.
      Verified: `methodology.md ∩ SKILL.md` and `SKILL.md ∩ AGENTS.md` are both empty, and
      every `## ` heading in `AGENTS.md` comes from `methodology.md`.
- [x] No item marked `done`. The operator closes the cycle.

### Closing measurements — round 2

**Corrected targets.** The three figures below were corrected by the reviewer in the
amendments; the boxes above are checked against the corrected numbers, and the originals
are kept so the record shows the correction was the reviewer's.

| Criterion | Original | Corrected | Delivered | Met? |
|---|---|---|---|---|
| `bootstrap.py` LOC | ≤ 250 | ≤ 450 | **434** (`wc -l`) | yes |
| Core `scripts/*.py` LOC | ≤ 1,900 | ≤ 3,100 | **3,405** / 3,182 excl. `compile_agents.py` | **no** |
| `AGENTS.md` lines | ≤ 110 | ≤ 200 | **193** | yes |

The amendment states `bootstrap.py` delivered 433; `wc -l`, `str.count("\n")` and
`len(splitlines())` all say 434 on the committed file. One line, reported not reconciled.

**Why the LOC criterion is still missed, and why the box is left unchecked.** The
reviewer measured 3,064 at `814474f`, when D-B6's `scripts/review_packet.py` was still
uncommitted and therefore uncounted. It is 265 lines. Measured at `814474f` the same way as
above, core was 3,039 (2,816 excluding `compile_agents.py`).

| scripts/*.py | at `814474f` | now | delta |
|---|---|---|---|
| `verify_workflow.py` | 931 | 985 | +54 (Target deletion story, `D-B9.B1`; −22 from deleting `parse_raw_metadata_value`) |
| `validate_backlog.py` | 808 | 811 | +3 (`D-B6.B1` glossary-map path fix) |
| `bootstrap.py` | 434 | 434 | — |
| `compile_agents.py` | 223 | 223 | — |
| `_mdparse.py` | 211 | 235 | +24 (`parse_metadata_table_stripped` + contract docs) |
| `setup_hooks.py` | 185 | 185 | — |
| `megaplan.py` | 142 | 162 | +20 (`review` subcommand, −4 for `--with-wiki`) |
| `compile_spec.py` | 105 | 105 | — |
| `review_packet.py` | 0 (uncommitted) | 265 | +265 |
| **total** | **3,039** | **3,405** | **+366** |

Excluding both net-new commissioned tools — `compile_agents.py` (which the criterion
already excludes) and `review_packet.py` — gives **2,917**, which is under 3,100. Adding
that second exclusion would be a **fourth** restatement of the criterion, and that is the
operator's call, not the implementing agent's, so the box stays unchecked and the numbers
are stated instead. Getting under 3,100 with `review_packet.py` counted needs ~82 lines
cut from core; every candidate is a docstring or a comment, and trimming those to hit a
number is the wrong incentive.

Also note the baseline: the criterion says "from 3,248"; measured the same way, core at
`17a1977` (pre-Cycle-D, excluding the committed self-install) was 3,251. The wiki
extraction moved a further 942 lines to `contrib/`, which no longer runs under a bare
`pytest`.

### `megaplan review` across all eleven items

Zero **false** gaps. Three **true** gaps remain, all the same one, none back-filled:

| Item | Reported gap | True or false |
|---|---|---|
| D-B1 | `No .workflow-state.json entry` | **true** — predates D-B3, which created the file (cycle rule 8) |
| D-B2 | `No .workflow-state.json entry` | **true** — same |
| D-B5 | `No .workflow-state.json entry` | **true**, and a real miss: D-B5 landed *after* D-B3, so a red should have been recorded. The first recorded red in the file is D-B7's. |
| D-B3, D-B4, D-B6…D-B11 | none | — |

The eight items reported clean exit 0; the three above exit 1. Writing red records for work
already finished would be exactly the fabricated declaration this cycle exists to abolish,
so they are left standing and the operator should read D-B1, D-B2 and D-B5's red/green as
unevidenced.

## What would prove Cycle D worked

The operator's stated metric is **review rounds per item trending toward one**
(Cycle C took three and is still open). Cycle D succeeds if the next cycle after it
reaches operator review with no defect that a gate could have caught — and fails, no
matter how much shipped, if the gates again catch zero.

**Interim result: the gates have started working.** During D-B10 the new `commit-msg`
hook rejected the implementing agent's own first commit — `[megaplan skip]` matched
anywhere in the message, so a commit whose body *documented* the escape hatch bypassed
the gate. The agent fixed it, tested it red-then-green, and remade the commit. Separately
D-B4's Target gate surfaced `D-B4.B1`. That is the first time in this project a gate has
caught a defect rather than a reviewer.

---

# Amendments — post-review, round 2

D-B1…D-B5 and D-B7…D-B11 are at `review`. D-B6 is unfinished (the implementing agent ran
out of budget). The items below close the cycle. **They were authored by the reviewer
after independently re-running every acceptance criterion**, including a from-scratch
reproduction of D-B8's byte-comparison (identical installs, identical manifests including
every hash and the hook).

## Operator decisions (settled — implement as stated)

1. **`docs/megaplan/.workflow-state.json` is committed, not ignored.** The red/green
   evidence is part of the audit trail, and D-B6's review packet is specified to read it.
   Accepted cost: parallel agents will conflict on it. Remove any `.gitignore` entry for
   it, commit the current file, and note the conflict hazard in `docs/methodology.md`.
2. **`contrib` is removed from `pyproject.toml` testpaths.** Core must be independently
   testable — that is the point of the extraction. Document the add-on's opt-in run
   (`pytest contrib`) in `contrib/wiki/README.md`, and state there that an unrun add-on
   rots, which is what killed the wiki the first time.

## Corrected targets (the reviewer's original numbers were wrong)

| Criterion | Original | Corrected | Why |
|---|---|---|---|
| `bootstrap.py` LOC | ≤ 250 | **≤ 450** | The same item mandates preserving ~200 lines of manifest/self-test/hook/rewrite behaviour, plus ~45 of constant tables and ~25 of argparse — a ~320-line floor with zero comments. Delivered 433. The clone logic itself is 62 lines. |
| Core `scripts/*.py` LOC | ≤ 1,900 | **≤ 3,100** | Subtraction worked (−638 wiki, −261 bootstrap); the reviewer under-budgeted the ~430 lines of *new gate code* D-B10 and D-B11 were commissioned to add. Delivered 3,064 (2,841 excluding `compile_agents.py`), plus 942 relocated to `contrib/`. |
| `AGENTS.md` lines | ≤ 110 | **≤ 200** | D-B9's non-goals forbid content trimming, so the cap was unreachable by design. Delivered 183. Trimming belongs to a later cycle. |

Mark these three boxes `[x]` against the corrected figures and record the original
numbers alongside them. Do not silently restate the criteria — the correction is the
reviewer's, and the record should show that.

---

## D-B6 (finish) + bug `D-B6.B1`

| Field | Value |
|-------|-------|
| ID | D-B6 |
| Status | in-progress |
| Workflow Step | red |
| Depends on | D-B3, D-B5 |
| Target | `scripts/review_packet.py`, `tests/test_review_packet.py`, `scripts/megaplan.py` |

The existing uncommitted work is sound and runs end-to-end: all five sections render,
`--format md` works, exit-1-on-gaps works, five tests pass. **Do not restart it.** Finish
it additively.

### `D-B6.B1` (blocking) — the packet reports false gaps for every snake_case path

`scripts/review_packet.py:130` reads `Target` through `parse_metadata_table`, which strips
`_`. Live output on D-B7:

```
**Missing Target paths:** scripts/validatebacklog.py, scripts/verifyworkflow.py,
scripts/compilespec.py, scripts/bootstrap.ps1, scripts/mdparse.py
```

Four of those five exist. Only `bootstrap.ps1` is genuinely missing, so the packet's exit
code is meaningless — fatal for a tool whose only job is telling the operator what to
distrust. This is `D-B4.B1` recurring: the raw-value helper that fixed it was adopted only
by `verify_workflow.py`.

- [ ] Read `Target` through the same raw-value helper `verify_workflow.py` uses.
- [ ] **Grep for every other caller of `parse_metadata_table` that consumes a value where
      `_` is significant** (paths, commands, IDs, filenames) and convert them too. Fixing
      this twice in two items means the bug is in the parser's contract, not its callers:
      consider making the underscore-stripping variant the explicitly-named one.

### Unimplemented spec (two features, three tests)

- [ ] `## Diff` must be `git diff --stat <recorded_at_commit>..HEAD`, **flagging any
      changed file not listed in `Target`**. It currently prints a commit log, which was
      not the section's purpose.
- [ ] `## Gaps` must include **Scope bullets with no matching Test plan row**.
- [ ] Add the three missing Test-plan rows: file-changed-outside-`Target` → Gaps, exit 1;
      Scope-bullet-without-Test-plan-row → Gaps; and the regression row — run the packet
      against `C-B4` as it existed at commit `6d3e879` and assert Gaps names the
      non-existent `examples/todo-app`.
- [ ] Reset `Workflow Step` to `red` before continuing. It currently reads `complete` on
      an item that does not meet its own spec.

---

## D-B7 (close out)

Blocked on two gate failures, not one. The previous report claimed one.

- [ ] Delete the three `--with-wiki` lines from `scripts/megaplan.py` (lines 23, 105, 106)
      — the file was off-limits to the previous agent. Behaviour is already correct
      (`bootstrap` errors with the `contrib/` pointer); this closes the grep criterion.
- [ ] Correct D-B7's `Target` row: it still lists `scripts/bootstrap.ps1`, which **D-B8
      deleted**. See the D-B4 amendment below for the general rule.
- [ ] Re-run the gate and check both boxes only once it passes.

---

## `D-B9.B1` — the freshness gate is wired at the wrong step

`check_agents_freshness` is called only at `document (pre)`
(`scripts/verify_workflow.py:449`). But `document (post)` is *defined* as "update all docs
to reflect exactly what was built" — the one step where `docs/methodology.md` actually
gets edited. Verified: with `methodology.md` newer than `AGENTS.md`, a `document (post)`
gate reported two failures and staleness was not among them. So an agent can edit the
methodology during `document (post)` and close the item with a stale, committed
`AGENTS.md` — defeating D-B9 at exactly the point it matters.

- [ ] Call `check_agents_freshness` at `document-post` as well as `document-pre`.
- [ ] Test: `AGENTS.md` older than `methodology.md` blocks `document (post) → COMPLETE`.
- [ ] Test: the same item passes after regeneration.

---

## D-B4 amendment — `Target` needs a story for deletions

This is a defect in the **reviewer's original spec**, not in the implementation. "Every
path in `Target` must exist on disk" has no story for:

1. items whose deliverable *is* a deletion (D-B7 and D-B8 both delete files); and
2. an earlier item's `Target` invalidated by a *later* item — precisely what happened:
   D-B7 legitimately edited `bootstrap.ps1`, D-B8 deleted it, and D-B7 can now never close.

- [ ] A `Target` entry prefixed `-` means **must NOT exist**; the gate asserts absence and
      reports `Target path should have been deleted but still exists: <p>`.
- [ ] Evaluate `Target` against the item's own `recorded_at_commit`…`HEAD` window rather
      than bare `HEAD`, so a later item cannot retroactively break a closed one. If that
      proves impractical, fall back to: absence of a path listed *without* the `-` prefix
      is a **warning**, not a block, when the path was deleted by a commit that names a
      different B-item — and say so in the message.
- [ ] Tests for both prefixes, and a regression test for the D-B7/D-B8 ordering hazard.
- [ ] Update `templates/backlog-item.md` and `docs/methodology.md` to document the prefix.

---

## Closing the cycle

- [x] All eleven items at `review`, each in its own commit. Several items have more than
      one commit (D-B2 ×3, D-B3 ×3, D-B4 ×3, D-B6 ×3, D-B7 ×2, D-B8 ×2, D-B9 ×2) because
      the round-2 amendments reopened them; every commit names exactly one B-item, which is
      what D-B10's hook enforces.
- [x] `pytest` and `ruff check .` clean; `python scripts/compile_agents.py --check` clean.
- [x] `python scripts/megaplan.py review <item>` produces **zero false gaps** for every
      one of D-B1…D-B11. Three true gaps remain (D-B1, D-B2, D-B5 have no recorded
      red/green evidence); the table under *Cycle exit criteria* classifies every one.
- [x] No item marked `done`. The operator closes the cycle.

### What the round-2 work found that the amendments did not ask for

Recorded because it is the kind of thing a reviewer should not have to rediscover:

1. **D-B4's `6d3e879` regression row and its acceptance criterion never reached the item
   file**, and no such test existed — three of the four regression tests the exit criteria
   name were present, not four. Restored and written (`test(D-B4)`).
2. **A third live instance of the underscore-stripping bug**, in
   `validate_backlog.validate_glossary`'s `glossary-map.md` path column
   (`glossary_billing.md` → `glossarybilling.md`). Fixed under `D-B6.B1`, which is why the
   parser's *contract* changed rather than a third caller.
3. **Six `Target` rows understated what their item changed** (D-B1, D-B2, D-B3, D-B5, D-B7,
   D-B8) — including two ADRs and a glossary that the items' own Traceability sections
   require. All found by running the review packet, which is the packet doing its job.
4. **Four Scope bullets across D-B2 and D-B8 had no Test plan row** (cycle rule 4), the
   exact shape of every defect that escaped this project. Now covered by guards, which are
   mutation-tested rather than presented as red-then-green, because the behaviour was
   already delivered.
5. **D-B5's `Validated-by` backfill used the option its own criterion forbids.** All 16
   historical items carry `Validated-by | pre-D-B5 legacy` and the example project carries
   `example 2026-07-30` — values written to stop the item's own new gate from failing,
   which is cycle rule 6 exactly. **Not fixed**: the remedy is 17 status changes, D-B10's
   hook allows one per commit, and the `[megaplan skip]` hatch was off-limits. Recorded in
   D-B5's Notes with an unchecked criterion; needs an operator decision.
6. **`docs/megaplan/backlog.md`'s own "Status vocabulary" section is stale** — it lacks
   `review` and still says "mark it `done` and list the drift", which contradicts the rule
   D-B5 landed. `templates/backlog.md` is correct; this is the framework's own copy. **Not
   fixed** — it is outside every item's Scope in this cycle. Flagged for the operator.

---

# D-B12: Close-out fixes and end-to-end smoke test

**The last item of Cycle D.** Everything above is at `review`; this closes the gap between
"the source tree passes its own tests" and "the installed product behaves as documented."

| Field | Value |
|-------|-------|
| ID | D-B12 |
| Status | pending |
| Workflow Step | document (pre) |
| Owner | — |
| Verification | TDD |
| Validated-by | — |
| Depends on | D-B4, D-B5, D-B7, D-B9, D-B10, D-B11 |
| Target | `scripts/megaplan.py`, `docs/megaplan/backlog.md`, `docs/megaplan/backlog-items/D-B5.md`, `tests/test_install_docs.py`, `tests/test_smoke_end_to_end.py` |
| Last updated | 2026-07-30 |

## Outcome

The three known open defects are closed, and megaplan is verified **as a product** rather
than as a source tree: a complete B-item is driven through the entire documented lifecycle
inside a freshly bootstrapped project, with every gate observed both **blocking** when its
condition is unmet and **passing** once it is genuinely met.

Nothing in this project has tested the installed product through a full lifecycle. Unit
tests cover the gates in isolation; the front door has only ever been checked as far as
`selftest`.

## Operator decisions recorded in this item

1. **Cycle C is legacy.** `Validated-by: pre-D-B5 legacy` stands for `C-B1`…`C-B5` on the
   same footing as `0-B*`, `A-B1` and `B-B*`. Those items are not being re-validated.
2. **`D-B5.md`'s own `Validated-by` is invalid and must be cleared to `—`.** It was written
   by an agent — which that item's own criterion forbids — and the item sits at `review`,
   where the field must be empty. **Removing a false validation is authorized here;
   writing one never is.**

## Scope

- [ ] `megaplan.py init --with-wiki` must print the `contrib/` pointer and exit non-zero,
      matching `bootstrap.py --with-wiki`. It currently dies at argparse with
      `error: unrecognized arguments: --with-wiki` and no direction, leaving D-B7's sixth
      scope bullet ("becomes an error **directing the user to** `contrib/`") half-satisfied.
- [ ] Bring `docs/megaplan/backlog.md`'s "Status vocabulary" and drift note in line with
      `templates/backlog.md`: add `review`, and stop instructing the reader to mark drifted
      work `done`.
- [ ] Clear `Validated-by` to `—` in `docs/megaplan/backlog-items/D-B5.md`, per operator
      decision 2 above. Record the authorization in that item's `## Notes`.
- [ ] Record operator decision 1 in `D-B5.md`'s `## Notes` and check its backfill criterion
      accordingly — **for the legacy items only, not for `D-B5` itself.**
- [ ] Core `scripts/*.py` LOC: record the measured figure and the per-file arithmetic in
      `## Notes`. **Do not restate the criterion a fourth time.** Leave the box unchecked;
      the number is the operator's to set.
- [ ] Deliver the end-to-end smoke test below.

## The smoke test — the real deliverable

Run in a scratch directory **outside this repo**. Script it so it can be re-run
(`tests/test_smoke_end_to_end.py`, marked slow if needed), and paste the real transcripts
into `## Notes`.

- [ ] `git init` a fresh project and install megaplan from this working tree.
- [ ] Verify the install: self-test passes; both hooks present; **every documented
      subcommand and flag** of the CLI runs without a traceback.
- [ ] Author a genuine small B-item in that project — a real function with real tests, not
      a stub — and drive it through the complete documented lifecycle:
      `document (pre) → red → green → blue → document (post) → review`.
- [ ] Show each gate **blocking**. A gate that cannot be shown blocking has not been
      tested. At minimum:
      the red gate refuses to advance while the suite passes;
      the green gate refuses while a recorded failing test still fails;
      the claim gates refuse on an unchecked box and on a missing `Target` path;
      the deletion-prefixed `Target` gate refuses while the path still exists;
      the freshness gate refuses on a stale generated file;
      the commit-msg hook refuses a bare message and a two-item commit;
      `done` is refused without an operator-authored `Validated-by`.
- [ ] Then show each of those gates **passing** once the condition is genuinely met.
- [ ] Run the review packet on the finished item and confirm no false gaps.
- [ ] **Friction log**: list every point where the repo's own documentation was ambiguous,
      missing, or where you had to guess or read source to find out what was expected.
      This is a required part of the deliverable, not an optional extra.

## Non-goals

- New features, or any change to gate semantics.
- Fixing defects the smoke test uncovers. **Record them as bug items** (`<ID>.B<N>`) with a
  reproduction, and leave them for the operator to schedule. Finding them is this item's
  job; fixing them is not.
- Re-validating or altering any legacy `Validated-by` value.

## Test plan

| Level | File | Intent |
|-------|------|--------|
| Unit | `tests/test_install_docs.py` | `megaplan.py init --with-wiki` exits non-zero and its output names `contrib/`. |
| Unit | `tests/test_install_docs.py` | `docs/megaplan/backlog.md` lists `review` and no longer instructs marking drift `done`. |
| Unit | `tests/test_validate_backlog.py` | `D-B5.md` at `review` with `Validated-by: —` validates. |
| Integration | `tests/test_smoke_end_to_end.py` | Fresh install: self-test passes, both hooks present, every CLI subcommand runs traceback-free. |
| Integration | `tests/test_smoke_end_to_end.py` | A full `document (pre) → … → review` lifecycle completes in the installed project. |
| Integration | `tests/test_smoke_end_to_end.py` | Each listed gate blocks when its condition is unmet — one assertion per gate. |
| Integration | `tests/test_smoke_end_to_end.py` | Each listed gate passes once the condition is met. |
| Integration | `tests/test_smoke_end_to_end.py` | The review packet reports no false gaps on the finished item. |

## Verification & Acceptance Criteria

- [ ] Every gate in the blocking list has a pasted transcript showing it block, and one
      showing it pass.
- [ ] `pytest` passes; `ruff check .` clean; `compile_agents.py --check` clean.
- [ ] `megaplan.py review` reports no false gaps for D-B12.
- [ ] The friction log is present and specific.
- [ ] Any defect found is filed as a bug item with a reproduction, not fixed.
- [ ] Status `review` in both `backlog.md` and this file, same commit.

## Traceability

- Pedigree: D-B7 (CLI pointer), D-B5 (`Validated-by`).
- Deferred to Cycle E: **`D-B5.B2`** — the `Validated-by` gate cannot tell an
  operator-written value from an agent-written one, so any string satisfies it. The fix is
  to require that the value was introduced by a commit whose git author matches an operator
  identity, and to reject a `Validated-by` change made in the same commit as source
  changes. Both are checkable from the repo without cryptography. **This is a defect in the
  reviewer's original D-B5 specification**, not in its implementation.

---

## Cycle D closed out by D-B12

- [x] **Twelve** items at `review`, each commit naming exactly one B-item. D-B12 took five
      (`document (pre)`, red, green, blue, `document (post)`).
- [ ] The three defects listed in D-B12's Scope are closed. The fourth scope bullet — core
      `scripts/*.py` LOC — is **measured, recorded, and ruled NOT MET**: 3,427 lines over nine
      files against 3,251 over ten at `17a1977`, with 3,963 tracked lines deleted across the
      cycle. Core **grew by 176 lines** where the cycle set out to cut ~1,400, and is over the
      corrected ≤ 3,100 cap set above. **Operator ruling, 2026-07-31: the cycle missed this
      target.** Restating the cap a third time was offered and declined — a number rewritten
      each cycle to match what shipped is not a constraint. Cycle D closes with one criterion
      honestly failed.
- [x] The installed product was driven end to end for the first time
      (`tests/test_smoke_end_to_end.py`, 32 assertions): every gate in D-B12's blocking list
      observed blocking and then passing, with transcripts in that item's Notes.
- [ ] **Ten bug items filed, none fixed** — `D-B6.B2`, `B-B2.B1`, `D-B10.B1`, `D-B10.B2`,
      `D-B10.B3`, `D-B3.B2`, `D-B3.B3`, `D-B3.B4`, `D-B5.B3`, `D-B5.B4`. Tabulated with
      severity, cause and reproduction in `backlog-items/D-B12.md`. Two are load-bearing:
      `megaplan review` cannot run in an installed project at all (`D-B6.B2`), and
      `megaplan selftest` fails permanently after a user's first legitimate edit
      (`B-B2.B1`). Scheduling them is the operator's call — hence the open box.
- [x] A 13-point friction log, in D-B12's Notes. All ten are scheduled into Cycle E — see
      `cycles/cycle-e.md`, where each is named in the Traceability of the item that fixes it.
- [x] The operator closed the cycle on 2026-07-31. See below.

## Cycle D closed — operator validation, 2026-07-31

All twelve items are `done`. The `Validated-by` value on each reads:

```
operator-authorized 2026-07-31 (agent-transcribed)
```

**That wording is deliberate and the record must not be tidied into something shorter.**

### What actually happened

The operator reviewed the twelve-item packet (`megaplan review` across D-B1…D-B12: four
gaps, zero false gaps) together with the reviewer's independent re-run of every
mechanically checkable acceptance criterion, and then authorized the reviewing agent to
transcribe the validation, in these words: *"you have my authorization to mark them done,
only on this one prompt, this is not permanent."*

The reviewer had first stated the objection: `ADR-003` and design intent #3 say the agent
may never write `done` or `Validated-by`, and `D-B12`'s own operator decision 2 says
"removing a false validation is authorized here; writing one never is." The operator
reaffirmed with an explicit, single-use, non-precedent authorization. That is the
operator's call to make, and it was made knowingly.

### Why the value says `agent-transcribed`

Because it was. `D-B5.B2` is that the `Validated-by` gate cannot distinguish an
operator-written value from an agent-written one — so a value that *looked* human here
would be this project's own worst defect, committed by the reviewer, into the record of the
cycle that found it. The value names what it is instead.

### The obligation this creates on Cycle E

`E-B9` makes `Validated-by` require an operator-authored commit. When it lands, these
twelve values **must not be silently grandfathered onto the legacy exemption list** with
`pre-D-B5 legacy` and `example …`. Those two are historical. These twelve are current, were
written by an agent, and are known to be. `E-B9` must either:

- have the operator re-sign the twelve in operator-authored commits, which is the honest
  close; or
- add them to the exemption list **under their own entry**, recording that they were
  agent-transcribed under a one-time authorization on 2026-07-31.

Silently folding them in with the legacy values would lose the only fact that matters about
them.

### What the validation rests on

- The review packet for all twelve: four gaps, all classified, no false gaps.
- The reviewer's independent re-execution of every acceptance criterion expressible as a
  command (D-B2, D-B3, D-B7, D-B8, D-B9 line counts and greps), rather than reading the
  checkboxes. **This is how `D-B3.B5` was found** — a criterion checked `[x]` whose own
  `grep` returns a hit. One in twelve items carried a false checkbox into validation.
- A read of `tests/test_smoke_end_to_end.py`'s driver, confirming the 32 assertions are real
  subprocess runs against a throwaway install and that each blocking assertion checks both a
  non-zero exit code and the specific message text.
- The suite, `ruff`, and `compile_agents --check`, re-run green at `803b836`.

### What it does not rest on

- The documented `curl … | python3 -` front door, which has still never been run. The smoke
  test installs with `bootstrap.py --from-local`, which skips `clone_framework` and
  `resolve_default_ref` entirely. `E-B12` closes this.
- `D-B12`'s core-LOC criterion, ruled **not met** — Cycle D missed that target and closes
  with one criterion honestly failed.

### The two corrections D-B12 makes to this plan

1. **Scope bullet 2's premise was wrong.** It asks to bring `docs/megaplan/backlog.md` in
   line with `templates/backlog.md`; the template carried the *same* stale vocabulary, so
   round-2 finding 6's "`templates/backlog.md` is correct" does not hold. The named file was
   fixed; the template is filed as `D-B5.B4` rather than fixed outside `Target`.
2. **Scope bullet 3 asked to clear a value that was not there.** `D-B5.md`'s Metadata table
   carried no `Validated-by` row at all — the two that appear in the file are quoted `grep`
   output inside a fenced block in `## Notes`, which no parser reads as metadata. The row is
   now declared as `—`, which is what `review` requires. Nothing false was removed, because
   nothing a gate could see was there.
