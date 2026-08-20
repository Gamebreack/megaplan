# Megaplan

## What this is

A plan-tracking methodology for driving AI coding agents across sessions. You ask for a feature,
the agent interviews you until the scope is actually agreed, and the agreement is written down as a
backlog the next session can pick up. It is documents and a naming convention. Nothing in it runs.

The methodology itself lives in `skills/megaplan/SKILL.md`. That file is the product.

## What already exists

- `skills/megaplan/SKILL.md` — the methodology: the interview, the item-file shape, the finish rule,
  the two attack modes.
- `skills/megaplan/templates/` — five templates copied into a project on adoption: `backlog.md`,
  `backlog-item.md`, `megaplan.md`, `done.md`, `glossary.md`.
- `README.md` — the front page: what this is and how to adopt it.
- This repo uses itself. `docs/megaplan/` is megaplan's own backlog.

There is no installer and nothing to run.

Nothing here is pushed. The public URL still serves the version before this work — 110 files with a
bootstrap script and a test suite. An earlier and much larger version is in git history at tag
`pre-v2`, local-only until pushed.

When an item changes what exists, edit the line it affects rather than appending a new one.
