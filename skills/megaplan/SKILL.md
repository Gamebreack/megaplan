---
name: megaplan
description: "Plan-tracking methodology for software projects: scoping items, durable ADRs, a live backlog, and resumable logs."
---

# Megaplan

Documents, not machinery. Nothing here executes. The value is an agreed scope and decision trail
written down where the next session can find it without re-litigating old choices.

## Files and visibility

Two-tier visibility keeps architectural decisions durable while letting process logs stay clean:

- **Durable boundaries (committed to git):** `docs/adr/<NNNN>-<slug>.md` for architectural
  boundaries, plus an optional shared `docs/glossary.md` for domain vocabulary.
- **Ephemeral work** (committed on solo private repos, or excluded via `.git/info/exclude` on public
  and team repos so remotes stay clean of process logs). When switching an existing repo from
  tracked to local-only `docs/megaplan/`, untrack the existing files from the git index
  (`git rm -r --cached docs/megaplan/`) before relying on `.git/info/exclude`, otherwise git keeps
  committing changes to them:
  - `docs/megaplan/backlog.md` — live work index only, one row per item
  - `docs/megaplan/backlog-items/<id>.md` — one file per item, when the item needs one
  - `docs/megaplan/done.md` — append-only ledger of finished and superseded items
  - `docs/megaplan/megaplan.md` — optional as-built snapshot; skip when `README.md`, `CONTEXT.md`,
    or a flow map already describes what exists
  - `docs/megaplan/glossary.md` — optional local glossary when not shared in the repo

Templates for all files live in `templates/`. Copy them out, fill in angle-bracket placeholders,
and delete example rows. Keep sections intact unless marked optional.

Two roles: the **operator** owns the project, confirms scope, and writes `done.md`; the **agent**
runs scoping, maintains `backlog.md`, item files, and ADRs, and updates `megaplan.md` when used.

IDs are `b` plus a zero-padded number (`b01`, `b02`) — one past the highest ID in `backlog.md` or
`done.md`. Because every exiting item records its ID in `done.md`, IDs are never reused.

Statuses in `backlog.md`: `pending`, `in-progress`, `blocked`, `review`, `superseded`. Set `in-progress`
when work starts, `blocked` when waiting on an external dependency or decision, `review` when ready
for the operator, and `superseded` when another item replaces it.

Setting up an empty or existing repo follows the same rule: existing work gets no backlog rows.
Only work the operator intends to do becomes an item. If you keep a `glossary.md`, limit it to
domain terms (name, one-line meaning, code pointer), edit existing rows on rename, and delete rows
whose code pointer no longer resolves.

## Scoping an item

Run scoping before creating item files or writing code. Skip it only for unambiguous trivial edits
such as a typo or a verbatim rename.

**Path 1 — Conversational interview** (default when starting from an idea). In the numbered
questions below, the **bolded** text is what the agent says to the operator; keep asking until
every answer names something checkable (a path, symbol, or observable behaviour):

1. **What outcome, and how will you know it happened?**
2. **What already exists that this touches?** Verify the named paths in the repo (`file:line` for
   code, section for docs), read them back to confirm, and capture the negatives ("no new tables",
   "no migration changes").
3. **What's out?**
4. **What did I cut from what you asked for, and what do you lose?** The agent answers this about
   its own proposal — an actual subtraction from what was requested, with its cost named.

Then restate the scope as **what you will not touch** — concrete paths, systems, and behaviours
staying untouched. Confirm before writing anything. If the operator corrects the restatement twice
and it is still wrong, stop and write nothing; the feature is not ready to be an item.

**Path 2 — From an existing spec** (when a spec, proposal, OpenSpec change, or ticket already
exists). Link it in `Spec:` at the top of the item file, skip interview questions already answered
by the spec, and confirm only `## Not touching`, checkable `## Acceptance` criteria, and any new
ADRs before writing.

**Fileless rows remain valid for small work:** put the outcome in the `Title` cell and `—` in the
`Item file` cell. Create the item file the moment the item needs a log, an acceptance list, or a
second sentence.

## The item file

```
# <id>: <title>
Spec: <link to spec/proposal/ticket, or omit>
## Outcome         what changes and how the operator will know
## Scope           checkbox list — rewritten to current truth, never appended
## Touches         paths; add :<line> only where it points at code
## Not touching    what stays as it is
## Acceptance      checkable criteria for verification
## Cut             optional — only when something asked for was subtracted, with cost named
## Log             dated appends: what happened, what broke, commit SHA
```

- **`## Scope` is rewritten, never appended.** Replace it to reflect current truth whenever scope
  shifts, and record the change as a dated entry in `## Log`. Never keep two copies of truth.
- **`## Touches` adds `:line` only for code.** Document line numbers go stale on the next edit.
- **`## Acceptance` holds checkable verification criteria**, not vague wishes.
- **`## Cut` is optional.** Include it only when something requested was subtracted, naming the cost.
- **`## Log` is what makes an item resumable.** Record what actually happened, errors hit, and
  commit SHAs — checkboxes alone cannot distinguish unstarted work from unlogged progress.

Do not add an `Attack` section. Independent review and verification belong to dedicated reviewers
or verifiers; record findings against open work in `## Log` and fix them in place. Findings
against finished items become new backlog items.

## ADRs

Durable architectural boundaries live in `docs/adr/<NNNN>-<slug>.md` (created from
`templates/adr.md`) and are committed to git even when `docs/megaplan/` is git-excluded.

**Graduation rule:** whenever scoping or implementation establishes a boundary that future work
must respect — an invariant, interface contract, data boundary, or explicit non-goal, not a
temporary execution detail — write an ADR and link it from the item file.

## When an item finishes

When implementation and checks are complete, set the row in `backlog.md` to `review` and ask the
operator for one line in `done.md` — ID, date, and one sentence on what they verified. Never write
that `done.md` line yourself unless explicitly authorized.

Once the `done.md` line exists:

1. Update `docs/megaplan/megaplan.md` if present and affected by what changed.
2. Remove the item's row from `docs/megaplan/backlog.md`.
3. Handle the item file according to visibility:
   - **If `docs/megaplan/` is git-tracked:** delete the item file (git history preserves it).
   - **If `docs/megaplan/` is git-excluded:** move the item file to `docs/megaplan/archive/` (or an
     external backup) so history is not silently lost.

`superseded` items exit the exact same way: the operator writes the `done.md` line naming what
replaced the item, then the row and item file leave the live backlog.

## Picking up where you left off

Read `docs/megaplan/backlog.md` first and load only the active item file — never load every item
file to work on one.

`## Log` outranks `## Scope`. If the checkboxes and log disagree, trust the log. If the last log
entry does not match the working tree, state the mismatch before writing any code.
