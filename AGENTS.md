# Megaplan — repo rules

This repo holds the `megaplan` Agent Skill (plan-tracking methodology for AI coding agents: scoping items, durable ADRs, a live backlog, and resumable logs) and standard-library validation tooling. Releases: see [CHANGELOG.md](CHANGELOG.md).

## Hard rules

- No commits, pushes, tags, releases or remote changes without explicit operator authorization. Workers never commit or push. Before committing, run pre-commit hooks; never use `--no-verify`.
- Maintainers: feature branches merge into a single development branch (`dev`); only `dev` is pushed and PRed to `main`. Outside contributors open the PR from a fork.
- The skill under `skills/megaplan/` stays host-agnostic: no host, harness, agent-type, model or provider names, and no runner or adapter.
- The skill name stays lowercase `megaplan` (Agent Skills naming). The project and repository are called Megaplan.
- One home per fact: link instead of copying.
- Reference docs stay under 200 lines (`scripts/check-doc-length.sh`).
- Secrets, credentials, personal endpoints, personal or employer names and machine-specific paths never enter the repo.
- When the flow of the skill changes, update `flow-map.md` in the same pull request.

## Required checks

The commands are in [CONTRIBUTING.md](CONTRIBUTING.md#required-checks); they must pass before merge and release.

## Planning

If a locally excluded `CONTEXT.md` exists at the root, read it first; local planning files are never committed. Releases: see [CONTRIBUTING.md](CONTRIBUTING.md).
