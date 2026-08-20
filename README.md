# Megaplan

A plan-tracking methodology for working with AI coding agents across sessions.

An agent starts every session with no memory of the last one. Megaplan's answer is to agree the
scope of a piece of work out loud, write the agreement down, and keep it somewhere small enough that
the next session actually reads it.

There is no installer and nothing to run. It is a skill and five markdown templates.

## How it works

You ask for a feature. The agent interviews you — what outcome, what already exists that this
touches, what's out, and what it cut from what you asked for. It restates the scope as the things it
will *not* touch. You confirm. Then it writes the backlog.

From there the backlog is the guidance: one index of live work, and one file per item holding the
agreed scope, what it touches, and a dated log of what actually happened. You can ask for an
adversarial review of an item before any code is written, or of the implementation afterwards.

## The five files

| File | Holds |
|---|---|
| `docs/megaplan/backlog.md` | Index of live work, one row per item |
| `docs/megaplan/backlog-items/<id>.md` | One file per item, for items that need one |
| `docs/megaplan/megaplan.md` | What the project is, and what already exists in it |
| `docs/megaplan/done.md` | What you have confirmed finished |
| `docs/megaplan/glossary.md` | The project's domain terms |

Finished items leave the index. You write one line in `done.md` confirming what you verified; the
agent then updates `megaplan.md` if the item changed what exists, and deletes both the row and the
item file — so the index stays a picture of live work rather than a growing archive.

## Adopting it

Give your agent this repo's URL and tell it to install the megaplan skill:

```
https://github.com/Gamebreack/megaplan
```

It reads the repo, works out where your harness keeps skills, and puts it there. The repo is public,
so nothing needs authenticating.

Then, in the repo you want to use it in, tell the agent to use the megaplan skill. It runs the
interview and writes the documents into `docs/megaplan/`.

This works the same whether the repo is empty or already has months of work in it. In a repo with
existing work the backlog still starts empty — what is already built gets described in
`megaplan.md`, and only work you intend to do next becomes an item.

## Where the details are

`skills/megaplan/SKILL.md` is the methodology, and it is the product. Read it for the exact rules the
agent follows. Everything else here is either a template or megaplan's own backlog, kept because it
uses itself.
