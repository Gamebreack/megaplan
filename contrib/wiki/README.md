# contrib/wiki — the AI wiki (extracted add-on, not core)

The AI wiki is an **optional add-on**. It is not installed by the bootstrap, not
imported by any core script, and no gate depends on it. To use it, copy
`ingest_wiki.py`, `validate_wiki.py`, `_wiki_map.py` and `templates/` into your
project and wire them in yourself.

## Why it was extracted

The wiki was the most explicit instance of a good instinct: *documentation
intentionally written for agents, distinct from documentation written for humans.*
The instinct is sound. The implementation chose the wrong axis.

Compare the three attempts in the megaplan repo:

| Artifact | Authored or derived | Result |
|---|---|---|
| `SPEC.md` — per-item agent context | **Derived** by script, regenerated per task, freshness-gated | Worked. Has never drifted. |
| AI wiki | **Authored** — `pages[]` was documented as "the agent's authored decision" | 100% waived across five cycles, zero real adopters |
| `AGENTS.md` / `SKILL.md` / `methodology.md` | **Hand-maintained in parallel** | Three defects in Cycle C alone |

The dividing line is not *who reads it* — it is *whether a human writes it twice*.
An agent-facing artifact that is **derived** costs nothing and cannot drift. One
that is **authored** rots faster than human docs, because it has no human reader
to notice.

Two aggravating factors specific to the wiki:

- **Rationale in agent context argues for its own escape hatch.** The waiver's
  justification ("the wiki is derived/disposable; forcing every item to populate
  it would invert the source-wins relationship") is a ready-made argument for
  waiving it. It was waived every single time.
- **`suggested_pages` vs `pages[]`** deliberately separated the deterministic half
  from the authored half — and then made the authored half the one that mattered.

## If you revive this

**Generate wiki pages from code, ADRs and the backlog, with a staleness gate.**
Use the `SPEC.md` pattern, not the prose pattern. An authored agent-facing
artifact is the failure mode; a derived one is the thing that worked.

## What is here

| Path | Was |
|---|---|
| `ingest_wiki.py` | `scripts/ingest_wiki.py` |
| `validate_wiki.py` | `scripts/validate_wiki.py` |
| `_wiki_map.py` | `scripts/_wiki_map.py` |
| `templates/` | `templates/wiki/` |
| `tests/` | `tests/test_ingest_wiki.py`, `tests/test_validate_wiki.py` |

## Running the add-on's tests

The add-on is **opt-in**: a bare `pytest` at the repo root collects `tests/` only, so
core megaplan is independently testable — that is the point of the extraction. To run
this add-on's own tests, ask for it:

```
pytest contrib
```

**An unrun add-on rots.** That is exactly what killed the wiki the first time: it was
waived in every cycle, so nothing ever exercised it and nobody noticed. If you adopt this
code, put `pytest contrib` in your own CI, or accept that it will be stale by the time
you need it.

Superseded: `docs/megaplan/adr/ADR-001-wiki-advisories-are-non-blocking.md`.
