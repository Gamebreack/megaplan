# Megaplan

A plan-tracking methodology for working with AI coding agents across sessions.

An agent starts every session with no memory of the last one. Megaplan's answer is to agree the
scope of a piece of work out loud, write the agreement down, and keep it somewhere small enough that
the next session actually reads it.

There is nothing to install and nothing to run. It is a skill and five markdown files.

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
| `docs/megaplan/backlog-items/b01.md` | One file per item, for items that need one |
| `docs/megaplan/megaplan.md` | What the project is, and what already exists in it |
| `docs/megaplan/done.md` | What you have confirmed finished |
| `docs/megaplan/glossary.md` | The project's domain terms |

Finished items leave the index. They become a line in `done.md` and, when they changed what exists,
a line in `megaplan.md` — so the index stays a picture of live work rather than a growing archive.

## Adopting it

Put the skill where your agent will find it:

```bash
git clone https://github.com/Gamebreack/megaplan.git
ln -s "$PWD/megaplan/skills/megaplan" ~/.claude/skills/megaplan
```

Then, in whatever repo you want to use it in, invoke the `megaplan` skill. It runs the interview and
writes the five files from `skills/megaplan/templates/`.

This works the same whether the repo is empty or already has months of work in it. In a repo with
existing work the backlog still starts empty — what is already built gets described in
`megaplan.md`, and only work you intend to do next becomes an item.

## The authority

`skills/megaplan/SKILL.md` is the methodology. It is the product, and it is the file to read if you
want to know how any of this is meant to go. Everything else in this repo is either a template or
megaplan's own backlog, kept here because it uses itself.
