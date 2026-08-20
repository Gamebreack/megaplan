# Megaplan

## What this is

A plan-tracking methodology for driving AI coding agents across sessions. You ask for a feature,
the agent interviews you until the scope is actually agreed, and the agreement is written down as a
backlog the next session can pick up. It is documents and a naming convention. Nothing in it runs.

The methodology itself lives in `skills/megaplan/SKILL.md`. That file is the product.

## What already exists

- `skills/megaplan/SKILL.md` — the methodology: the interview, the item-file shape, the finish rule,
  the two attack modes. Loaded as a skill from `~/.claude/skills/megaplan`.
- `skills/megaplan/templates/` — five templates copied into a project on adoption: `backlog.md`,
  `backlog-item.md`, `megaplan.md`, `done.md`, `glossary.md`.
- `README.md` — the front page: what this is and how to adopt it.
- This repo uses itself. `docs/megaplan/` is megaplan's own backlog.

There is nothing to install and nothing to run.

## History

This repo is the second version. The first was a 19,564-line framework of gate scripts, a test
suite, generated docs and git hooks; it is in git history at tag `pre-v2`. Nothing from it is
required to use what is here.
