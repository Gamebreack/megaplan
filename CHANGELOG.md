# Changelog

All notable changes to this project are documented here. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project uses [Semantic Versioning](https://semver.org/spec/v2.0.0.html); see [CONTRIBUTING.md](CONTRIBUTING.md) (Releasing).

## [Unreleased]

## [2.0.0] - 2026-11-29

### Changed
- **Breaking:** redesigned Markdown skill and directory structure from v1 machinery to the v2 plan-tracking methodology (`megaplan` skill).
- Two-tier visibility model separating durable ADRs (`docs/adr/`) from ephemeral process logs and backlogs (`docs/megaplan/`).
- Spec-first entry path and structured conversational interview for scoping items.
- Item file schema updated with `## Outcome`, `## Scope`, `## Touches`, `## Not touching`, `## Acceptance`, optional `## Cut`, and dated `## Log` (log outranks scope).
- Added `blocked` status in backlog items, and removed the old `## Attack` section (independent review/verification now handled externally).
- Finish rule updated: operator writes `done.md` line; item file is deleted if git-tracked or archived if git-excluded.
- Repository tooling added: pre-commit and pre-push hooks, standard-library validator (`scripts/validate.py`), tests, CI workflow, and full documentation.

[Unreleased]: https://github.com/Gamebreack/megaplan/compare/v2.0.0...HEAD
[2.0.0]: https://github.com/Gamebreack/megaplan/releases/tag/v2.0.0
