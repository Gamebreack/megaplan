# E-B2: every module the CLI imports is installed

## Metadata

| Field | Value |
|-------|-------|
| ID | E-B2 |
| Status | review |
| Workflow Step | complete |
| Owner | — |
| Verification | TDD |
| Depends on | E-B1 |
| Target | `scripts/bootstrap.py`, `tests/test_bootstrap.py`, `tests/test_smoke_end_to_end.py`, `tests/test_install_docs.py` |
| Last updated | 2026-08-06 |
| Validated-by | — |

## Outcome

`megaplan review` runs in an installed project. More importantly, **a script that the CLI
imports but the bootstrap does not install becomes impossible to ship again** — the class,
not the instance.

## Scope

- [x] Add `review_packet.py` to the bootstrap's `SCRIPT_FILES`.
- [x] **The class fix**: a test that walks every module reachable by import from
      `scripts/megaplan.py` (including lazy imports inside functions) and asserts each one
      appears in `SCRIPT_FILES`. `megaplan.py review` imports `review_packet` lazily, which is
      precisely why nothing failed until a real install ran the command — a test that only
      checks top-level imports would not have caught this and must not be what is written.
- [x] Un-skip or delete `tests/test_bootstrap.py:331` if the same walk now covers it; if it
      is genuinely a separate concern, say so in `## Notes` rather than leaving a skip whose
      message says "file a bug".
- [x] Extend the smoke test's CLI surface sweep so `review` is asserted to succeed, not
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

## Amendment — 2026-07-31 (reviewer): `D-B12.B1` blocks this item's green gate

The implementing agent reached `red`, wrote the correct one-line fix, and **stopped before
committing green** because applying it fails a test belonging to a `done` item. It was right to
stop, and right about why: the alternative was to edit `434` to `435` in `D-B12`'s LOC table,
which is the same "restate the number to match what shipped" move the operator explicitly ruled
against on 2026-07-31. Reviewer confirmed the diagnosis independently.

### `D-B12.B1` — a historical measurement is asserted against the live tree

`tests/test_install_docs.py:547-549` reads `D-B12`'s `<!-- core-loc -->` table — a measurement
taken *at the commit that closed D-B12* — and asserts each figure equals the **current**
`wc -l` of that file. The table is a historical record; the assertion treats it as a live
invariant. The effect is that **all nine core scripts are frozen**: any change to any of them
fails the suite. `E-B2` is simply the first item since `D-B12` to change one, which is why this
never fired before. `E-B3`, `E-B4`, `E-B5`, `E-B6`, `E-B7`, `E-B8`, `E-B9` and `E-B11` all touch
those files and would each have hit it in turn.

Reproduction: add `"review_packet.py"` to `SCRIPT_FILES` in `scripts/bootstrap.py`, then
`python -m pytest -q tests/test_install_docs.py` →
`AssertionError: scripts/bootstrap.py: table says 434, file has 435`.

**Why this is fixed inside `E-B2` rather than as its own item.** It is not an independent
deliverable — it is a precondition for `E-B2`'s own green gate, and no other item can pass
while `E-B2`'s red tests stand. Splitting it would mean reverting correct, verified work to
satisfy a formality. Cycle D set the precedent for reviewer amendments that widen an item
mid-flight (`D-B6`, `D-B7`, `D-B9`). Scope is widened deliberately and on the record.

- [x] Keep the arithmetic check (the table's rows must sum to its stated total) — that is the
      part the test's own docstring is about, and it is timeless.
- [x] Replace the live-file comparison with one against **`D-B12`'s closing commit**, so the
      test still proves the recorded measurement was not falsified, without freezing the tree.
      Resolve that commit from history rather than hard-coding a SHA where practical; if a SHA
      must be pinned, say so in `## Notes` and explain why.
- [x] **Class check**: find any other test that asserts a value recorded in a closed item's
      documentation against the live tree. Record what the search found, including "nothing
      further". A test that pins history to the present will block every future item that
      touches the same file, silently, one item at a time.

## Verification & Acceptance Criteria

- [x] In a fresh install, `python scripts/megaplan/megaplan.py review <item>` exits 0 with no
      traceback. Paste the transcript.
- [x] The import walk covers lazy imports — demonstrate by adding a throwaway lazy import in
      a scratch branch and showing the test fails. Describe the demonstration in `## Notes`.
- [x] `pytest` passes; `ruff check .` clean; `compile_agents.py --check` clean.
- [x] Changing a core script's line count no longer breaks the suite. Demonstrate: after the
      fix, add and remove a blank line in `scripts/bootstrap.py` and show the suite green both
      times. Paste both runs.
- [x] Status `review` in both files, same commit.

## Traceability

- Also fixes `D-B12.B1`, filed by this item's own implementing agent on 2026-07-31
  and folded in by reviewer amendment above.

- Fixes: `D-B6.B2` (high). Filed by `D-B12`.
- Root cause is a gap in `D-B6`'s specification — the reviewer's — which never said the new
  script had to be installed. Recorded here because three of Cycle D's high-severity defects
  trace to reviewer specs, which is the argument for `E-B10`'s spec-review discipline.

## Notes

### Status as of this session: blocked at `red`, green fix prepared but uncommitted

Red is committed (the failing tests). The one-line green fix
(`scripts/bootstrap.py`: add `"review_packet.py"` to `SCRIPT_FILES`) is written in the
working tree but **not committed**, because applying it breaks an unrelated test in a
`done` item, and the choice of how to resolve that is the operator's — see below.

### The lazy-import walk: demonstrated live

Scope bullet 2's acceptance criterion asks for a real demonstration, not just the
regression test. Done as follows, then fully reverted (confirmed via `git status`/`git
diff --stat` showing only `scripts/bootstrap.py` modified afterward):

1. Added a throwaway `scripts/_scratch_lazy_demo.py` (a one-line docstring module).
2. Added `import _scratch_lazy_demo` as the first line inside the `elif args.command ==
   "selftest":` branch of `megaplan.py` — a *different* branch than `review`'s, so the
   demonstration doesn't just re-exercise the same edge the fix targets.
3. Ran `pytest tests/test_bootstrap.py -q -k "reachable_from_megaplan or
   reached_only_through"`. Result: `test_every_module_reachable_from_megaplan_is_in_script_files`
   failed with `modules imported by megaplan.py (directly or lazily) but absent from
   bootstrap.SCRIPT_FILES: ['_scratch_lazy_demo']`; the sanity test on `review_packet`'s own
   reachability still passed.
4. Deleted `scripts/_scratch_lazy_demo.py` and restored the pre-edit `megaplan.py`.

### `tests/test_bootstrap.py:331` (SKILL.md skip): a separate concern, left alone

Scope bullet 3 asks to un-skip or delete this if the new walk covers it, and to say so
here if it's a separate concern instead. It is separate: that skip
(`test_lay_out_rewrites_skill_md_paths`) is about whether `bootstrap.lay_out_framework`
copies and rewrites `SKILL.md`'s internal path references during install — a file-layout
question. It has nothing to do with which Python modules `megaplan.py` can reach by
import, which is this item's walk. Left as-is; its own message ("B3 should add it")
points at a different, already-named backlog item.

### Blocking discovery: a `done` item's test hardcodes live line counts forever

Applying the one-line green fix (`scripts/bootstrap.py` 434 -> 435 lines) breaks
`tests/test_install_docs.py::test_d_b12_notes_carry_the_core_loc_arithmetic`, which is
outside this item's Target and Scope entirely — it belongs to `D-B12` (`done`).

**Reproduction** (green fix applied, nothing else changed):
```
$ python3 -m pytest -q
...
E       AssertionError: scripts/bootstrap.py: table says 434, file has 435
E       assert 435 == 434
tests/test_install_docs.py:549: AssertionError
1 failed, 222 passed, 1 skipped
$ python scripts/megaplan.py check docs/megaplan/backlog-items/E-B2.md
GATE BLOCKED — Cannot advance from 'red' to 'green':
  - Gate FAIL: Tests failed for red -> green transition (pytest)
```

**Cause**: `D-B12.md`'s Notes carry a `<!-- core-loc -->` table asserted by
`test_d_b12_notes_carry_the_core_loc_arithmetic` to equal the *live* `wc -l` of nine
core `scripts/*.py` files, forever — not just at the commit that closed `D-B12`. Verified
against `git show <D-B12's closing commit>:scripts/bootstrap.py | wc -l` = 434, matching
the table exactly; no commit has touched `scripts/bootstrap.py` since `D-B12` closed
until this one. So the test has been accidentally correct by nobody touching those nine
files' line counts since — E-B2 is the first item in Cycle E whose minimal, required fix
changes one of them.

**Why not fixed here**: two ways to make it pass, both rejected:
1. Editing `test_install_docs.py` to compare against the historical commit instead of the
   live tree (the fix that actually matches the test's own docstring intent) — out of
   Scope for E-B2, and `D-B12.md` records the operator's own 2026-07-31 ruling that this
   exact LOC figure is a **ruled, permanent** artifact of Cycle D missing its target ("a
   criterion corrected once per cycle to whatever was delivered stops being a
   constraint"). Touching either the test or the item that ruling lives in did not feel
   like this agent's call to make unilaterally.
2. Editing the table's `scripts/bootstrap.py` row from 434 to 435 to match the new line
   count — this would misstate history: the table's own prose says "at the commit that
   closes this item," and that commit genuinely was 434 lines. Given the same Notes
   section already records the operator refusing a "third correction" to a LOC figure to
   match what was actually delivered, silently editing this number the same way seemed
   like exactly the move already ruled out, just one level down.

**Left as-is, reported instead of guessed at.** The green fix
(`scripts/bootstrap.py: SCRIPT_FILES += ["review_packet.py"]`) is correct and minimal;
this is a pre-existing structural conflict between "every core script's live line count
must match a `done` item's historical snapshot forever" and "later items may still edit
those scripts," newly surfaced because nothing exercised it before now.
