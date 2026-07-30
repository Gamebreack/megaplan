# ADR-004: Agent-facing docs are generated, never authored

## Status

Accepted — 2026-07-30 (D-B9)

## Context

Megaplan made three attempts at agent-facing documentation. Two failed and one
worked, and the dividing line was not *who reads it* — it was *whether a human
writes it twice*.

| Artifact | Authored or derived | Result |
|---|---|---|
| `SPEC.md` — per-item agent context | **Derived** by script, regenerated per task, freshness-gated | Worked. Has never drifted. |
| AI wiki | **Authored** — `pages[]` was documented as "the agent's authored decision" | 100% waived across five cycles, zero adopters. Extracted in D-B7. |
| `AGENTS.md` / `SKILL.md` / `methodology.md` | **Hand-maintained in parallel** | Three defects in Cycle C alone |

The parallel-authorship failure was concrete. C-B2 claimed to move the
K.I.S.S./anti-bloat section into `AGENTS.md` and did not, so content that only
existed in `SKILL.md` — the one file the bootstrap never installs — reached
nobody. D-B3 and D-B5 each listed `docs/methodology.md` in their scope and
updated only `AGENTS.md`, leaving the reference doc describing a
`--run-verifier` flag that is no longer a gate switch, a `Verification: manual`
bypass that no longer exists, and a status vocabulary without `review`.

## Decision

`docs/methodology.md` is the **single authored source**. `AGENTS.md` is a build
artifact emitted by `scripts/compile_agents.py` and gated on freshness by
`verify_workflow.py`, exactly as `SPEC.md` is.

Every heading-delimited section in `docs/methodology.md` declares its audience
with exactly one marker: `<!-- agent -->` content reaches `AGENTS.md`;
`<!-- human -->` content does not. Unmarked prose is a compile error, so new
content cannot silently miss the agent.

**Rationale is withheld from the agent copy on purpose.** A rule's justification
is a ready-made argument for its own exception: `Wiki-Impact: none` shipped with
its rationale attached and was waived every single time it applied. Humans need
rationale to judge when a rule may be broken; the agent copy carries imperatives
and commands only. Token budget reinforces the same split — `methodology.md` is
consulted, `AGENTS.md` is loaded every session.

**No drift test.** A generator makes drift unrepresentable. A test that detects
drift is the strictly weaker tool, and D-B9 deletes rather than adds one.

## Consequences

- Hard to reverse: reintroducing a hand-authored `AGENTS.md` reintroduces the
  failure mode, and the freshness gate would have to be removed to allow it.
- Editing `AGENTS.md` directly is now an anti-pattern; the change is silently
  lost on the next compile, and the gate blocks until it is regenerated.
- The trade-off: one extra build step (`python scripts/compile_agents.py`) and a
  markup discipline in `docs/methodology.md`, bought against three classes of
  drift defect. Marking is enforced, so the discipline cannot lapse quietly.
- `SKILL.md` is reduced to frontmatter plus pointers, so no rule has two homes.

## Related

- `ADR-001` (superseded) and `contrib/wiki/README.md` — the wiki post-mortem that
  established the authored-versus-derived rule.
- Pedigree: C-B2, D-B3, D-B5.
