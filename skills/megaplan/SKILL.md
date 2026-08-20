---
name: megaplan
description: Plan-tracking methodology for software projects. Use when starting work in a repo, scoping a feature, or picking up a project after time away — interviews the operator to agree scope, then writes a backlog of atomic items with one detail file each.
---

# Megaplan

Documents, not machinery. Nothing here runs. The value is an agreed scope written down where the
next session can find it.

Two roles. The **operator** is the human who owns the project: they answer the interview, confirm
scope, and decide when something is finished. Everything else is the agent's. Below, "you" is the
agent unless it is inside a question the agent asks.

## Files

```
docs/megaplan/backlog.md           index — live work only, one row per item
docs/megaplan/backlog-items/b01.md one file per item, when the item needs one
docs/megaplan/megaplan.md          what this project is, and what already exists
docs/megaplan/done.md              ledger — what got finished, append-only
docs/megaplan/glossary.md          domain terms — the naming authority
```

Templates for all five are in `templates/`. Copy, don't reason over them.

The index orients. One item file is what you work from — never load the whole backlog to do one
item.

IDs are a `b` and a zero-padded number: `b01`, `b02`.

## Setting up a repo

Same in an empty repo and one with work already in it: run the interview, then write the files.

In a repo that already has work, `megaplan.md` gets a `## What already exists` section — as-built,
naming real artifacts and the negatives. Describe what the code does now, not what it was once meant
to do.

**Existing work gets no backlog rows.** Work the operator intends to do becomes an item. Everything
else is a line under "what already exists", or nothing.

## The interview

Run this before writing any artifact and before any code. Ask, and keep asking until the answers
are real rather than plausible.

1. **What outcome, and how will you know it happened?**
2. **What already exists that this touches?** Answer with `file:line`, and include the negatives —
   "no new tables", "not touching the migration path".
3. **What's out?**
4. **What did you cut from what I asked for, and what do I lose?** You answer this one, about your
   own proposal. Not a rejected alternative — a subtraction from what was actually asked for, with
   the cost named.

Then restate the scope as **what you will not touch** — the paths, the systems, the behaviours that
stay as they are. Not a prose summary: a wrong clause in prose reads fine, a wrong entry in "not
touching `migrations/`" is obviously wrong at a glance. Get confirmation, then write.

If two restatements fail to land, the feature isn't ready to be an item. Say so.

**The item file is optional.** Small work gets an index row and a one-line outcome. The interview is
for work whose scope is not yet clear. Don't run it on a typo.

## The item file

```
# b01: title
## Outcome         what, and how you'll know
## Scope           checkbox list — always rewritten to current truth
## Touches         question 2's answer, with file:line
## Not touching    question 2's negatives, plus question 3, plus the restatement
## Cut             question 4's answer, in your voice
## Log             dated appends: what happened, what broke, commit SHAs
## Attack          review findings, when the operator asks for one
```

**`## Scope` is never appended to.** Rewrite it to say what is true now. Every change goes in the
`## Log` as one dated line. Two sites for the same fact is how a file ends up claiming done and
not-done at once.

**`## Log` is what makes an item resumable.** A checkbox says someone typed an `x`; it cannot
distinguish "not started" from "finished and never ticked". Record what happened, not what was
intended.

An attack finding that needs its own work becomes a new item, not an amendment to this one.

## When an item finishes

The operator writes one line in `done.md` — ID, date, one sentence on what they verified. That line
is what makes an item finished; it is the record of what got done, and the cheapest answer to "is
this already done" without reading every item file.

Once it is there, you do the rest in one commit: add a line to `megaplan.md` under "what already
exists" if the item changed what exists, delete the row from `backlog.md`, and delete the item file.
Git keeps it.

## The glossary

Domain terms only — the vocabulary of the problem, not of this methodology. Term, one-line meaning,
where it lives in the code. It falls out of question 2; it is not a separate question.

Two rules keep it honest:

- **A rename edits the existing row.** Never add a second row for the same concept.
- **If a term's code pointer no longer resolves, delete the row.** A stale glossary is worse than a
  small one — it is the naming authority, so a dead row drags the code toward a dead name.

## Adversarial review

Two modes. The operator asks for one by name; neither runs on its own.

**Attack the item** — before code. Is the scope right, is the premise wrong, what is missing, what
will this collide with.

**Attack the implementation** — after code. Does it do what the item said, what did it do that the
item never mentioned, and does the code use the glossary's terms or invent its own.

Spawn subagents with the item file as their brief. Findings go under `## Attack`.

## Statuses

Defined once, in the `backlog.md` template, because that is the file they appear in. Don't restate
them anywhere else.

`superseded` is the one that needs saying here: a superseded item keeps its row and its file, because
something still points at it. Finished items are the ones that leave.
