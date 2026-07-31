# E-B9: `Validated-by` must be operator-authored

## Metadata

| Field | Value |
|-------|-------|
| ID | E-B9 |
| Status | pending |
| Workflow Step | document (pre) |
| Owner | — |
| Verification | TDD |
| Depends on | E-B1, E-B5 |
| Target | `scripts/validate_backlog.py`, `tests/test_validate_backlog.py`, `docs/methodology.md`, `docs/megaplan/adr/003-done-is-operators-word.md` |
| Last updated | 2026-07-31 |
| Validated-by | — |

## Outcome

`done` requires a `Validated-by` that a human actually wrote. Today any string satisfies the
gate, so the single rule the whole two-stage `done` design rests on is enforced by nothing but
good manners.

## Scope

- [ ] A `Validated-by` value is accepted only if the commit that introduced it has a git
      author matching a configured operator identity. Configuration lives with the project —
      a `megaplan.operators` git-config key, or a committed `docs/megaplan/operators.md`
      whose format is documented. Pick one and say why in `## Notes`.
- [ ] The commit that writes `Validated-by` must change **no source files** — validation is
      an act, not a side effect of shipping code.
- [ ] Both checks are computable from the repository with `git log`/`git show`. **No
      cryptography, and no claim of tamper-proofing.**
- [ ] **State the limit plainly** in the ADR and in `docs/methodology.md`: an agent with
      shell access can set `user.email` and forge the author. This raises the cost of a false
      validation from *typing a string* to *deliberately impersonating the operator*, and it
      makes the forgery visible in `git log` afterwards. That is the honest claim; do not
      write a stronger one.
- [ ] Legacy values (`pre-D-B5 legacy`, `example …`) are grandfathered by an explicit,
      documented exemption list — not by a date cutoff, which would silently widen.

## Non-goals

- Signed commits, GPG, or any external identity provider.
- Re-validating any legacy item.

## Test plan

| Level | File | Intent |
|-------|------|--------|
| Unit | `tests/test_validate_backlog.py` | `Validated-by` written by a non-operator author is rejected, naming the commit. |
| Unit | `tests/test_validate_backlog.py` | `Validated-by` written by a configured operator is accepted. |
| Unit | `tests/test_validate_backlog.py` | A `Validated-by` change in the same commit as a source change is rejected. |
| Unit | `tests/test_validate_backlog.py` | Every grandfathered legacy value still validates. |
| Unit | `tests/test_install_docs.py` | The ADR states the forgery limit explicitly. |

## Verification & Acceptance Criteria

- [ ] An agent-authored `Validated-by` is rejected in a scratch repo. Paste the transcript.
- [ ] All 17 grandfathered items still validate. Paste `validate_backlog.py --all`.
- [ ] `pytest` passes; `ruff check .` clean; `compile_agents.py --check` clean.
- [ ] Status `review` in both files, same commit.

## Traceability

- Fixes: `D-B5.B2` (high). **Deferred from `D-B12`'s Traceability, not among the ten filed
  bug items** — the reviewer is adding it here because it is the mechanism half of the same
  problem. If the operator wants Cycle E held to exactly the ten, this is the item to cut.
- Root cause is a defect in `D-B5`'s original specification — the reviewer's.

## Notes

[Free-form context, hardening concerns, migration notes, known drift]
