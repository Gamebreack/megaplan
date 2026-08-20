---
name: megaplan
description: Plan-tracking methodology for software projects. Use when starting work in a repo, scoping a feature, or picking up a project after time away — interviews the operator to agree scope, then writes a backlog of items, each with its own file where it needs one.
---

# Megaplan

Documents, not machinery. Nothing here runs. The value is an agreed scope written down where the
next session can find it.

Two roles. The **operator** is the human who owns the project: they answer the interview, confirm
scope, and decide when something is finished. The **agent** does everything else — running the
interview, writing and updating every file here, and running attacks when asked.

Below, "you" is the agent. In each numbered interview question, the **bolded** part is what you say
to the operator — inside it "you" is the operator and "I" is you. Everything else, including the
notes under a question, is addressed to you.

## Files

```
docs/megaplan/backlog.md           index — live work only, one row per item
docs/megaplan/backlog-items/<id>.md one file per item, when the item needs one
docs/megaplan/megaplan.md          what this project is, and what already exists
docs/megaplan/done.md              ledger — what got finished, append-only
docs/megaplan/glossary.md          domain terms — the naming authority
```

Templates for all five are in `templates/`. Copy them out, then fill in the angle-bracket
placeholders and delete any row marked as an example. Don't redesign the sections or drop one.

Read `backlog.md` to find the item, then load that item's file and work from it. Never load every
item file to work on one.

A `superseded` item leaves the backlog the same way a finished one does: ask the operator for its
`done.md` line, saying what replaced it, then delete the row and the file.

IDs are a `b` and a zero-padded number: `b01`, `b02`. The next one is one past the highest that
appears in either `backlog.md` or `done.md`. Every item that leaves the backlog leaves its ID in
`done.md`, so an ID is never reused.

Set the row to `in-progress` when you start work on it, `review` when you believe it is complete,
and `superseded` when something replaces it. The operator decides what is finished.

## Setting up a repo

Same in an empty repo and one with work already in it: run the interview, then write the files.

`## What already exists` in `megaplan.md` is as-built prose: real artifacts, and the negatives — the
things deliberately absent, like "no migrations" or "no auth layer". Describe what the code does now,
not what it was once meant to do. When an item changes what exists, edit the line it affects rather
than appending a new one; the section describes the current build, not its history.

**Existing work gets no backlog rows.** Work the operator intends to do becomes an item. Everything
else is a line under "what already exists", or nothing.

## The interview

Run this before writing any of these files and before any code. Skip it only when the scope is
already unambiguous — a typo, or a rename handed to you verbatim.

Keep asking until every answer names something checkable: a file, a path, an observable behaviour.
"It should work better" is not an answer.

1. **What outcome, and how will you know it happened?**
2. **What already exists that this touches?** Take the answer in prose, then go find where it lives
   — `file:line` for code, the section for a document — and read it back to confirm. Include the
   negatives — "no new tables", "not touching the migration path".
3. **What's out?**
4. **What did I cut from what you asked for, and what do you lose?** Ask this of yourself and
   answer it yourself, about your own proposal. Not a rejected alternative — a subtraction from what
   was actually asked for, with the cost named.

Then restate the scope as **what you will not touch** — the paths, the systems, the behaviours that
stay as they are. Not a prose summary: a wrong clause in prose reads fine, a wrong entry in "not
touching `migrations/`" is obviously wrong at a glance. Get confirmation, then write.

If the operator corrects your restatement twice and it is still wrong, the scope is not agreed. Tell
them the feature isn't ready to be an item, write nothing, and stop.

**The item file is optional.** Small work gets a row only: put the outcome in the `Title` cell and
`—` where the link would go. The moment it needs a log, an attack section, or a second sentence,
create the file and move the detail into it.

## The item file

```
# <id>: <title>
## Outcome         what, and how the operator will know
## Scope           checkbox list — always rewritten to current truth
## Touches         question 2's answer — paths, plus file:line where it is code
## Not touching    question 2's negatives, plus question 3, plus the restatement
## Cut             question 4's answer, in your voice
## Log             dated appends: what happened, what broke, the commit SHA where there was one
## Attack          review findings, when the operator asks for one
```

**`## Touches` names paths.** Add a line number only where it points at code and the line is the
point. A pointer into a document goes stale the moment the document is edited, which is usually the
same commit.

**`## Scope` is never appended to.** Rewrite it to say what is true now, and put every change in the
`## Log` as one dated line. Keep each fact in one place: a second copy never gets updated, and that
is how an item ends up claiming finished and unfinished at the same time.

**`## Log` is what makes an item resumable.** A ticked box tells you only that someone typed an `x`.
An unticked one cannot tell you whether the work never started or finished and was never ticked.
Record what happened, not what was intended.

An attack finding against a finished item becomes a new item. A finding against work still in
progress is fixed where it is and recorded in that item's `## Log`.

## When an item finishes

When you believe an item is complete, set its row to `review` and ask the operator for one line in
`done.md` — ID, date, one sentence on what they verified. Never write that line yourself. Until it
exists the item is not finished; it is the record of what got done, and the cheapest answer to "is
this already done" without reading every item file.

Once it is there, do the rest in one commit: edit `megaplan.md` under "what already exists" if the
item changed what exists, delete the row from `backlog.md`, and delete the item file. The deleted
file stays reachable in git history.

The first item in a repo is the exception: it creates these files, so its own output lands in
`megaplan.md` as it is written rather than at finish.

## The glossary

Domain terms only — the vocabulary of the problem, not of the methodology. Term, one-line meaning,
where it lives in the code. Fill it from the answers to question 2; don't add an interview question
for vocabulary.

Two rules keep it honest:

- **A rename edits the existing row.** Never add a second row for the same concept.
- **If a term's code pointer no longer resolves, delete the row.** A stale row is worse than a
  missing one: the glossary is the naming authority, so a dead term keeps pulling new code toward a
  dead name.

## Adversarial review

Two modes. The operator asks for one by name; neither runs on its own.

**Attack the item** — before code. Is the scope right, is the premise wrong, what is missing, what
will this collide with.

**Attack the implementation** — after code. Does it do what the item said, what did it do that the
item never mentioned, and does the code use the glossary's terms or invent its own.

Spawn subagents with the item file as their brief — plus the diff and the glossary for an
implementation attack, since the item file holds no code. Findings go under `## Attack`.

## Picking up where you left off

Read `backlog.md` first and find the row you are resuming. Then open only that item's file.

`## Log` outranks `## Scope`. If the checkboxes say one thing and the log says another, the log is
what happened. If the log's last entry does not match the working tree, say so before writing any
code.
