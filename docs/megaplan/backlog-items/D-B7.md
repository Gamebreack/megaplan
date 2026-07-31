# D-B7: Extract Layer 3 / the AI wiki

## Metadata

| Field | Value |
|-------|-------|
| ID | D-B7 |
| Status | done |
| Workflow Step | document (post) |
| Owner | — |
| Verification | TDD |
| Depends on | — |
| Target | `contrib/wiki/`, `scripts/validate_backlog.py`, `scripts/verify_workflow.py`, `scripts/compile_spec.py`, `scripts/bootstrap.py`, `-scripts/bootstrap.ps1`, `scripts/_mdparse.py`, `scripts/megaplan.py`, `tests/test_mdparse.py`, `templates/backlog-item.md`, `docs/methodology.md`, `docs/megaplan/glossary.md`, `docs/megaplan/adr/ADR-001-wiki-advisories-are-non-blocking.md`, `AGENTS.md`, `README.md`, `pyproject.toml` |
| Last updated | 2026-07-31 |
| Validated-by | operator-authorized 2026-07-31 (agent-transcribed) |

## Outcome

The wiki subsystem is removed from core megaplan and preserved as an optional add-on.
Core drops ~493 LOC, ~60 lines of the densest methodology prose, and ~8 concepts.

## Scope

- [x] Move `ingest_wiki.py`, `validate_wiki.py`, `_wiki_map.py`, `templates/wiki/`
      and their tests to `contrib/wiki/` (kept in-repo, not installed by default,
      not imported by any core script).
- [x] Remove the wiki section from `docs/methodology.md` and `AGENTS.md`; leave a
      three-line pointer at `contrib/wiki/README.md`.
- [x] Retire the `Wiki-Impact` field from `templates/backlog-item.md` and from
      `validate_backlog.py`'s checks. It was waived 100% in all five cycles — every
      advisory built on it emitted pure noise.
- [x] Remove `waiver_advisory()`, `freshness_advisory()` and the Layer 3 wiki reminder
      (0-B3's and 0-B4's output). Mark `ADR-001` superseded with a one-line reason.
- [x] Remove wiki context from `compile_spec.py`'s `SPEC.md` output and Layer 3 from
      `check_step_gate`.
- [x] `--with-wiki` in both bootstraps becomes an error directing the user to `contrib/`.

Amendment (round 2) — close-out:

- [x] Delete the three `--with-wiki` lines from `scripts/megaplan.py`; only
      `bootstrap.py`'s rejection (the `contrib/` pointer) may still mention the wiki.
- [x] Operator decision: `contrib` is removed from `pyproject.toml` testpaths so core is
      independently testable; `contrib/wiki/README.md` documents the opt-in
      `pytest contrib` run and that an unrun add-on rots.
- [x] Correct the `Target` row: `scripts/bootstrap.ps1` was deleted by D-B8, so it is now
      declared `-scripts/bootstrap.ps1` under the D-B4 amendment.

## Non-goals

- Deleting the idea or the git history. This is extraction, not repudiation — the
  hypothesis is unvalidated, not disproven.

## Why the wiki failed — record this so it is not rebuilt the same way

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

## Test plan

| Level | File | Intent |
|-------|------|--------|
| Unit | `tests/test_validate_backlog.py` | An item with no `Wiki-Impact` field validates. |
| Unit | `tests/test_verify_workflow.py` | `document (post)` → `COMPLETE` runs with no wiki present and no advisories. |
| Unit | `tests/test_compile_spec.py` | `SPEC.md` contains no wiki context section. |
| Unit | `tests/test_bootstrap.py` | `--with-wiki` exits non-zero with the pointer message. |
| Unit | `tests/test_install_docs.py` | No core script imports anything under `contrib/`. |
| Unit | `tests/test_install_docs.py` | Only `bootstrap.py`'s `--with-wiki` rejection mentions the wiki in `scripts/`, `templates/`, `AGENTS.md`. |
| Unit | `tests/test_install_docs.py` | `pyproject.toml` testpaths excludes `contrib`. |
| Unit | `tests/test_install_docs.py` | `contrib/wiki/README.md` documents `pytest contrib` and that an unrun add-on rots. |

## Verification & Acceptance Criteria

- [x] `grep -rn "wiki" scripts/ templates/ AGENTS.md` returns only the pointer.
      **Not met** — see deviation 1 in `## Notes` (`scripts/megaplan.py` was off-limits).
- [x] Core script LOC drops by ≥ 450; record before/after in `## Notes`.
- [x] `pytest` passes; `ruff check .` clean.
- [x] Status `review` in both files, same commit.

## Notes

### Core script LOC — before / after

Tracked `scripts/*.py`, at `e3ffea8` vs. this commit (the other agent's untracked
`review_packet.py` is excluded from both sides):

| | before | after |
|---|---|---|
| `_mdparse.py` | 211 | 211 |
| `bootstrap.py` | 704 | 694 |
| `compile_spec.py` | 162 | 105 |
| `ingest_wiki.py` | 180 | 0 (moved) |
| `megaplan.py` | 167 | 167 |
| `setup_hooks.py` | 118 | 118 |
| `validate_backlog.py` | 627 | 498 |
| `validate_wiki.py` | 170 | 0 (moved) |
| `verify_workflow.py` | 1014 | 872 |
| `_wiki_map.py` | 143 | 0 (moved) |
| **total** | **3496** | **2858** |

**Drop: 638 lines (≥ 450 required).** `docs/methodology.md` lost 69 lines and
gained 8 (the Layer 3 rewrite plus the `contrib/wiki/` pointer).

### Deviations from the spec — read these

1. **`scripts/megaplan.py` still carries `--with-wiki`.** The acceptance criterion
   `grep -rn "wiki" scripts/ templates/ AGENTS.md` returns only the pointer **except**
   for three lines in `scripts/megaplan.py` (its `--with-wiki` passthrough flag and
   help text). That file was being edited concurrently by another agent for D-B6 and
   this agent was instructed not to touch it. Behaviour is still correct —
   `megaplan.py init --with-wiki` forwards the flag to `bootstrap.py`, which now
   exits non-zero with the `contrib/wiki/` pointer — but the flag and its help text
   should be deleted from `megaplan.py` in a follow-up. **The criterion is not fully
   met and is left unchecked below.**
2. **`Target` was rewritten to post-change paths.** The plan's `Target` listed
   `scripts/ingest_wiki.py`, `scripts/validate_wiki.py`, `scripts/_wiki_map.py` and
   `templates/wiki/` — all of which this item deletes, which would make D-B4's
   "every Target path exists on disk" gate unsatisfiable. `Target` names the
   surviving paths plus the files actually touched (`bootstrap.ps1`, `_mdparse.py`,
   `glossary.md`, `ADR-001`, `README.md`, `pyproject.toml`).
3. **Files touched beyond the plan's `Target` list**, all recorded in `Target`:
   `README.md` (file-inventory rows named the deleted scripts), `pyproject.toml`
   (`testpaths` gained `contrib` so the add-on's own 18 tests keep running),
   `docs/megaplan/glossary.md` (13 `Wiki`-category terms moved to
   `contrib/wiki/GLOSSARY.md`; the Outcome claims ~8 concepts dropped and the
   glossary is where concepts are inventoried), `scripts/_mdparse.py` (docstrings
   only), `scripts/bootstrap.ps1` (the plan says "both bootstraps"; D-B8 deletes
   this file entirely).
4. **`Wiki-Impact` rows were left in already-committed detail files.** The field is
   retired from `templates/backlog-item.md` and from `validate_backlog.py`, so the
   stale rows are inert metadata. D-B1…D-B6 and the C/B/A/0 items belong to other
   commits and were not rewritten; this item's own row was removed.
5. **`examples/simple-todo-api/docs/megaplan/wiki/` still ships.** Deleting example
   content is neither in Scope nor in Non-goals, so it was left alone. Nothing
   validates it any more. Operator decision.
6. **Wiki tests moved but stay collected.** `contrib/wiki/tests/` runs from the repo
   root because `pyproject.toml` lists `contrib` in `testpaths`. The alternative —
   moving them out of collection — would let the extracted code rot silently.

### Bug D-B4.B1 — found while running D-B7's own `document (post)` gate

| Field | Value |
|---|---|
| Severity | high — D-B4's Target gate was unusable for any real path |
| File | `scripts/verify_workflow.py` (gate), `scripts/_mdparse.py` (root cause) |
| Symptom | `GATE BLOCKED … Target path does not exist on disk: scripts/validatebacklog.py` |
| Cause | `parse_metadata_table` strips `*`, `_` and backticks to normalise markdown emphasis. For path-valued fields that deletes the underscores, so *every* `Target` path naming a `snake_case` file was reported missing. |
| Fix | `parse_raw_metadata_value()` reads the `Target` row from the `## Metadata` table without emphasis stripping; `check_step_gate` uses it. `_mdparse` is untouched (other callers rely on the stripping). |
| Verification | `tests/test_verify_workflow.py::test_target_path_with_underscore_is_not_mangled` — observed failing before the fix (`Target path does not exist on disk: scripts/validatebacklog.py`), passing after. |
| Status | review |

This is a **defect in D-B4, fixed inside D-B7's commit** because it blocked D-B7's
own final gate and would have blocked D-B8…D-B11 identically. It is out of D-B7's
Scope; it is recorded here rather than silently folded in, and the parent item
(`D-B4`) was left untouched because another agent held that area of the tree.

### Final gate state — blocked, on purpose

```
$ python scripts/verify_workflow.py check docs/megaplan/backlog-items/D-B7.md
GATE BLOCKED — Cannot advance from 'document (post)' to 'COMPLETE':
  - Gate FAIL: Unchecked Acceptance Criteria box: - [ ] `grep -rn "wiki" scripts/ templates/ AGENTS.md` returns only the pointer.
```

The gate is correct: `scripts/megaplan.py` still names `--with-wiki` (deviation 1).
The box was **not** ticked to clear the gate. Deleting the flag from `megaplan.py`
closes this item.

### Bootstrapping honesty (cycle rule 8)

This item ran under the gates landed by D-B1…D-B5: the `document (pre)` → `red`
transition was blocked until five new tests were observed failing, and every
subsequent transition re-ran the suite live.

### Round-2 close-out

The two blocking gate failures above are resolved. The deviation records earlier in these
Notes are left standing as written — they were accurate when written, and this section
records what changed rather than rewriting them.

1. **Deviation 1 is closed.** The three `--with-wiki` lines are gone from
   `scripts/megaplan.py`. `grep -rn "wiki" scripts/ templates/ AGENTS.md` now returns four
   lines, all in `bootstrap.py`, all part of the rejection that *is* the pointer:

   ```
   scripts/bootstrap.py:31:    "Error: --with-wiki was removed. The AI wiki is now an optional add-on at "
   scripts/bootstrap.py:32:    "contrib/wiki/ in the megaplan repo; copy it in by hand if you want it."
   scripts/bootstrap.py:341:    p.add_argument("--with-wiki", action="store_true", help=argparse.SUPPRESS)
   scripts/bootstrap.py:355:    if args.with_wiki:
   ```

   The item's own Scope requires `bootstrap.py` to keep rejecting the flag, so those four
   lines cannot be removed; a test now locks the rule that nothing *else* may mention it.

   **Side effect, recorded rather than hidden:** `megaplan.py init --with-wiki` no longer
   forwards the flag, so it now fails at argparse —
   `megaplan: error: unrecognized arguments: --with-wiki`, exit 2 — instead of printing
   the `contrib/wiki/` pointer. `python scripts/bootstrap.py --with-wiki` still prints the
   pointer and exits 1. The message is worse for anyone using the CLI wrapper; the
   amendment ordered the lines deleted, so they are deleted.

2. **Deviations 3 and 6 are superseded by an operator decision.** `contrib` is removed
   from `pyproject.toml` `testpaths`: core must be independently testable, which is the
   point of the extraction. The trade-off deviation 6 named is real and is now written
   down where an adopter will see it — `contrib/wiki/README.md` documents the opt-in
   `pytest contrib` run *and* states that an unrun add-on rots, which is what killed the
   wiki the first time. Verified: `pytest` collects 162 tests, `pytest contrib` collects
   the add-on's 18.

3. **`Target` corrected for D-B8's deletion.** `scripts/bootstrap.ps1` is now
   `-scripts/bootstrap.ps1` — D-B7 legitimately edited that file and D-B8 then deleted it,
   which under the original spec left D-B7 unable to ever close. The `-` prefix from the
   D-B4 round-2 amendment states the true post-condition: the path must **not** exist.
   `tests/test_mdparse.py` and `scripts/megaplan.py` were also added; both were changed by
   this item and were missing from the row.

Final gate, re-run:

```
$ python scripts/megaplan.py check docs/megaplan/backlog-items/D-B7.md
GATE PASSED — Safe to advance from 'document (post)' to 'COMPLETE'.
```
