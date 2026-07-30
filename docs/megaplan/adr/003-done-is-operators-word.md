# ADR-003: done is the operator's word

## Status

Accepted — 2026-07-30

## Context

Cycle C items were marked `done` by the agent without human review. The agent checked its own boxes, updated its own status, and committed. There was no external confirmation that the work was actually complete.

This is a declaration-gate problem: the agent reads a field it wrote about itself. The field always says what the agent wants it to say.

## Decision

1. Introduce `review` as a status between `in-progress` and `done`.
2. An agent sets `Status: review` when it believes work is complete.
3. `Status: done` requires a human-authored `Validated-by` line in the B-item's Metadata table.
4. `validate_backlog.py` enforces: `done` + empty `Validated-by` = error.
5. Agents must never write `done` or `Validated-by`.

## Consequences

- Agents can no longer unilaterally close items.
- Human operators have explicit sign-off over completion.
- The `review` → `done` transition is a world-gate (human action required), not a declaration-gate.
