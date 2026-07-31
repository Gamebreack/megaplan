# D-B9: `AGENTS.md` becomes a build artifact; `SKILL.md` becomes a pointer

## Metadata

| Field | Value |
|-------|-------|
| ID | D-B9 |
| Status | done |
| Workflow Step | document (post) |
| Owner | — |
| Verification | TDD |
| Depends on | D-B7 |
| Target | `docs/methodology.md`, `scripts/compile_agents.py`, `AGENTS.md`, `skills/megaplan/SKILL.md`, `scripts/verify_workflow.py`, `scripts/bootstrap.py`, `tests/test_compile_agents.py`, `tests/test_install_docs.py`, `tests/test_verify_workflow.py`, `tests/test_bootstrap.py`, `README.md`, `docs/megaplan/adr/004-agent-facing-docs-are-generated.md` |
| Last updated | 2026-07-31 |
| Validated-by | operator-authorized 2026-07-31 (agent-transcribed) |

## Outcome

There is exactly **one authored copy** of every methodology rule. `AGENTS.md` is
generated from `docs/methodology.md` and gated on freshness — the same mechanism
`SPEC.md` already uses, which is the only artifact in megaplan that has never drifted.
Drift becomes unrepresentable rather than detectable.

## Rationale (read before implementing)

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

## Scope

- [x] Add section markers to `docs/methodology.md`: `<!-- agent -->` … `<!-- /agent -->`
      around content the agent needs, `<!-- human -->` … `<!-- /human -->` around
      rationale, trade-offs, history and onboarding narrative. Every section must carry
      exactly one marker — unmarked content is a compile error, so new prose cannot
      silently miss the agent.
- [x] `scripts/compile_agents.py` emits `AGENTS.md` from the agent-marked sections:
      preserve headings, tables, commands and imperative rules; drop `<!-- human -->`
      blocks entirely. Deterministic and offline. Emit a
      `<!-- generated from docs/methodology.md — do not edit -->` banner as line 1.
- [x] **Freshness gate**: `verify_workflow.py` fails when `AGENTS.md` is older than
      `docs/methodology.md`, with `AGENTS.md is stale — run python scripts/compile_agents.py`.
      Reuse the `check_layer1_spec` mtime pattern; do not write a second staleness check.
- [x] Before generating, fold content that exists **only** in `SKILL.md` into
      `docs/methodology.md` — specifically the **K.I.S.S. / anti-bloat section**, which
      C-B2 claimed to have put in `AGENTS.md` and did not. `AGENTS.md` is the only file
      installed at a project root, so that content currently reaches nobody.
- [x] Reduce `skills/megaplan/SKILL.md` to frontmatter plus ~10 lines: what megaplan is,
      how to adopt it, and pointers to `AGENTS.md` and `docs/methodology.md`. Fix the
      dead `references/methodology.md` link at line 127 — only the second of the two
      occurrences was ever corrected.
- [x] Remove the duplicated Quick start from `docs/methodology.md` (it restates the README).
- [x] `bootstrap.py` installs the generated `AGENTS.md`, and also
      `compile_agents.py` + `docs/methodology.md`, so an installed project can
      regenerate. Add both to `SCRIPT_FILES` / `LAYOUT` as appropriate.
- [x] **No drift test.** A generator makes drift impossible; a test that detects it is
      the weaker tool. Delete any drift-detection test rather than adding one.

Amendment (round 2) — bug `D-B9.B1`:

- [x] `check_agents_freshness` runs at `document (post)` as well as `document (pre)`.
      `document (post)` is *defined* as "update all docs to reflect exactly what was
      built" — the one step where `docs/methodology.md` actually gets edited.

## Non-goals

- Rewriting methodology content. Marking and de-duplication only; content trimming
  belongs to the items that own each subsystem.
- Generating `README.md`. It is human-only and stays authored.
- Templating or a template engine. String assembly from marked sections is sufficient.

## Test plan

| Level | File | Intent |
|-------|------|--------|
| Unit | `tests/test_compile_agents.py` | A `<!-- human -->` block is absent from the generated output. |
| Unit | `tests/test_compile_agents.py` | An `<!-- agent -->` block appears verbatim, tables and code fences intact. |
| Unit | `tests/test_compile_agents.py` | Unmarked content in `methodology.md` is a compile error naming the heading. |
| Unit | `tests/test_compile_agents.py` | Output is byte-identical across two runs (deterministic). |
| Unit | `tests/test_compile_agents.py` | The generated banner is line 1. |
| Unit | `tests/test_verify_workflow.py` | `AGENTS.md` older than `methodology.md` blocks with the regenerate hint. |
| Unit | `tests/test_verify_workflow.py` | Freshly generated `AGENTS.md` passes the gate. |
| Unit | `tests/test_verify_workflow.py` | `AGENTS.md` older than `methodology.md` blocks `document (post)` → COMPLETE (`D-B9.B1`). |
| Unit | `tests/test_verify_workflow.py` | The same item passes at `document (post)` after regeneration. |
| Unit | `tests/test_install_docs.py` | Committed `AGENTS.md` matches `compile_agents.py` output exactly. |
| Unit | `tests/test_install_docs.py` | `SKILL.md` ≤ 40 lines. |
| Unit | `tests/test_install_docs.py` | `methodology.md` contains the K.I.S.S./anti-bloat section, and it is `<!-- agent -->`-marked. |
| Unit | `tests/test_install_docs.py` | Every relative link in `AGENTS.md`, `SKILL.md`, `README.md`, `methodology.md` resolves. |
| Unit | `tests/test_bootstrap.py` | A bootstrapped project can run `compile_agents.py` and reproduce its own `AGENTS.md`. |

## Verification & Acceptance Criteria

- [x] `python scripts/compile_agents.py && git diff --exit-code AGENTS.md` is clean.
- [x] Authored word count across `methodology.md` + `SKILL.md` + `README.md` drops by
      ≥ 1,500 versus commit `4b94b44`; record before/after in `## Notes`.
- [x] No rationale prose reaches `AGENTS.md`: confirm by grepping the generated file for
      three phrases that exist only in `<!-- human -->` blocks.
- [x] `pytest` passes; `ruff check .` clean.
- [x] Status `review` in both files, same commit.

## Traceability

- Pedigree: C-B2 — claimed a `SKILL.md`/`AGENTS.md` sync and delivered the opposite,
  which is what parallel authorship guarantees eventually.
- ADR: `ADR-004: agent-facing docs are generated, never authored` — records the
  authored-vs-derived rule and the three attempts that established it. Cross-reference
  the wiki post-mortem in D-B7.

## Notes

### Authored word count — before / after

`wc -w` on the three authored docs, versus commit `4b94b44`:

| File | `4b94b44` | now |
|---|---|---|
| `docs/methodology.md` | 2916 | 2256 |
| `skills/megaplan/SKILL.md` | 1125 | 170 |
| `README.md` | 954 | 942 |
| **total** | **4995** | **3368** |

**Drop: 1,627 words (≥ 1,500 required.)** `AGENTS.md` is excluded from the count
because it is no longer authored.

### Generation is real, verified live

```
$ python scripts/compile_agents.py
Compiled 'docs/methodology.md' -> 'AGENTS.md'
$ python scripts/compile_agents.py --check
AGENTS.md is current.          # exit 0
$ python scripts/compile_agents.py && diff <first run> AGENTS.md
identical across runs          # deterministic
```

No rationale reached the agent copy — three phrases that exist only inside
`<!-- human -->` blocks:

```
absent: An AI session starts with zero memory
absent: Canonical patterns
absent: Why it works for AI agents
```

`AGENTS.md` is 183 lines; `SKILL.md` is 31 lines (≤ 40 required).

### Bug D-B5.B1 and bug D-B3.B1 — discovered by generating

Generating `AGENTS.md` from `docs/methodology.md` exposed that two earlier items
listed `docs/methodology.md` in their scope and updated only `AGENTS.md`. Left
alone, generation would have **regressed** `AGENTS.md` to the stale text. Each
was ported from the (correct) hand-written `AGENTS.md` into the authored source:

| Bug | Symptom in `methodology.md` | Ported |
|---|---|---|
| D-B3.B1 | Workflow table said "Run the test suite — it must fail" with no mention that the gate observes it; `Verification: manual`/`CI` was still the documented bypass; Layer 2 still told the reader to pass `--run-verifier` | Live-observation wording; `Verification: none` escape with its `## Notes` requirement; `--run-verifier` removed |
| D-B5.B1 | Status table had no `review`; carried the "projects can extend … `ready`/`blocked`/`external`" note D-B5 said to drop; said nothing about `done`/`Validated-by` being the operator's | `review` row added, extension note dropped, "an agent must never write `done` or `Validated-by`" added, plus an anti-pattern row |

Both are recorded here rather than in D-B3.md / D-B5.md: those items are another
agent's committed work and were not edited. Severity: medium (documentation
only, but it is the file the agent copy is now generated from).

### Deviations from the spec

1. **`AGENTS.md` is 183 lines, not ≤ 110.** The 110-line cap is a *cycle* exit
   criterion, not one of this item's acceptance criteria, and this item's
   non-goals forbid "rewriting methodology content … content trimming belongs to
   the items that own each subsystem". 183 is under the 200-line K.I.S.S. limit
   the test suite enforces. Reaching 110 needs a content-trimming item.
2. **Two sections were reclassified from agent to human as de-duplication**, which
   is in scope: the Layer 1/2/3 prose restates the `### Verification gates` table
   operationally, and `### GLOSSARY-MAP.md` applies only to multi-domain projects.
   The agent copy keeps the table; the prose stays for humans.
3. **Section markers are per-heading-block, not per-`##`-section.** A `###` or
   `####` block carries its own marker, so `### Glossary (mandatory)` can be agent
   while `#### Why the glossary matters` is human. The plan said "every section" —
   finer granularity satisfies it strictly and keeps rationale out of the agent
   copy where a whole `##` section mixes both.
4. **A leading HTML comment and a thematic break (`---`) need no marker.** The
   version stamp and the section separators are document structure, not prose;
   the generator treats them as such and a test locks the rule for markers.
5. **The `## Quick start` removal deleted install instructions from `AGENTS.md`
   too.** `AGENTS.md` is installed *into* an already-bootstrapped project, so
   install instructions there were never actionable. The README carries them.
6. **`compile_agents.py --check` was added** beyond the plan: the gate needs a
   non-mutating way to ask "is it stale?", and CI can use the same entry point.
7. **`compile_agents.py` was added to the framework's `--selftest` inventory**
   (`REQUIRED_SELFTEST_FILES`) as well as to `SCRIPT_FILES`, or a bootstrapped
   install would report the new script as missing.
8. **Files touched beyond the plan's `Target`**, both added to `Target`:
   `README.md` (the file inventory now names `compile_agents.py` and marks
   `AGENTS.md` generated) and the new `ADR-004`, which the item's own
   Traceability section requires.
9. **No drift test was added, per the plan.** The only check on `AGENTS.md` is
   equality with the generator's output, which is the generator, not a detector.

### Bootstrapping honesty (cycle rule 8)

Ran under every gate landed so far. `document (pre)` → `red` was blocked until
14 new tests were observed failing.

### Bug `D-B9.B1` — the freshness gate was wired at the wrong step

| Field | Value |
|---|---|
| Severity | high — it defeated this item's central mechanism at the one step that matters |
| File | `scripts/verify_workflow.py` (`check_step_gate`) |
| Symptom | With `docs/methodology.md` newer than `AGENTS.md`, a `document (post)` gate reported its other failures and staleness was **not** among them. |
| Cause | `check_agents_freshness` was called only in the `document-pre` branch. But `document (post)` is *defined* as "update all docs to reflect exactly what was built" — it is the step where `docs/methodology.md` actually gets edited, so at `document (pre)` there is nothing stale to find yet. An agent could edit the methodology during `document (post)` and close the item with a stale, committed `AGENTS.md`. |
| Fix | `check_agents_freshness(repo_root)` is now also called in the `document-post` branch. Reuses the same function — no second staleness check. |
| Verification | `tests/test_verify_workflow.py::test_stale_agents_md_blocks_document_post` (observed failing before, passing after) and `::test_regenerated_agents_md_passes_document_post`. |
| Status | review |

Verified live on this repo, at `document (post)`:

```
$ touch docs/methodology.md
$ python scripts/megaplan.py check docs/megaplan/backlog-items/D-B9.md
GATE BLOCKED — Cannot advance from 'document (post)' to 'COMPLETE':
  - AGENTS.md is stale — run python scripts/compile_agents.py
exit=1

$ python scripts/compile_agents.py
Compiled 'docs/methodology.md' -> 'AGENTS.md'
$ python scripts/megaplan.py check docs/megaplan/backlog-items/D-B9.md
GATE PASSED — Safe to advance from 'document (post)' to 'COMPLETE'.
exit=0
```

Red evidence, verbatim — one row failing before the one-line wiring change:

```
FAILED tests/test_verify_workflow.py::test_stale_agents_md_blocks_document_post
1 failed, 163 passed, 1 skipped
```

The second row (`test_regenerated_agents_md_passes_document_post`) is the paired
pass-case guard and was green on both sides; it is called out here rather than counted as
red evidence.
