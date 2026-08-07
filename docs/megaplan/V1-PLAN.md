# Megaplan V1 — plan and progress

Approved 2026-08-07. Resume from **Phase 1, G1**.

## Why

The enforcement is largely unwired. Verified:

| Claimed gate | Reality |
|---|---|
| red→green checks the recorded failing tests | **No.** Existence check + rerun + exit 0. `entry["failing"]` is read only by `review_packet.py:152`, to print it. (`verify_workflow.py:585-612`) |
| Workflow steps are a sequence | **No sequence gate.** All state entries are `"step":"red"`; `get_next_step` is called once, for a display string. |
| `Validated-by` is operator-authored | Any non-empty string passes. (`validate_backlog.py:544-551`) |
| `document-post` proves the work | Reads checkboxes the agent wrote. |
| `Target` proves the deliverable | World-adjudicated but nullable — blank ⇒ no check. |
| pre-commit enforces gates | Record checks only. |

**Consequence: green cannot tell "I fixed the test" from "I deleted the test."**

V1 = wire the engine (~90 lines), then cut the scaffolding (~4,000). Not a subtraction cycle.

## Decisions

- Wire + prune in place (~2,000 src). Not a minimal rewrite.
- Gate-wiring before deletions.
- `blue` and `review_packet.py` deferred past V1 — neither has run under a working gate, so there is no honest evidence to cut on.
- Friction log: close first-hour items only.

## Progress

### Phase 0 — safe ground ✅ DONE

- `v1.0.0-rc1` + `pre-cycle-f` tagged **locally, unpushed**. (`v1.0.0-rc` fails `_TAG_RE` — prerelease needs a digit.)
- **`01b8a4b` E-B8** → `review`. Read-only validation (120.1s → 0.057s), timeout ≠ failure, configurable timeout.
- **`385c3d5` E-B14** → `review`. `MEGAPLAN_SKIP=1` bypass, logged; both hatches documented.
- E-B8 rescoped; hook half parked as **E-B15** (blocked by E-B14).

### Phase 1 — wire the engine ⬅ NEXT

| Item | Change | LOC |
|---|---|---|
| **G1** | green verifies the recorded reds: every node ID in `state[id]["failing"]` absent from the new failure set, `recorded_at_commit` an ancestor of HEAD. Reuse `parse_failing_node_ids` (:369), `get_head_sha` (:342). Edit `verify_workflow.py:585-612`. | ~12 |
| **G2** | step-sequence gate: `save_workflow_state` records every gate pass keyed by step + SHA (today only `document-pre`, at :556/:583); refuse a step whose predecessor has no record. | ~40 |
| **G3** | E-B9 — `Validated-by` operator-authored; add `superseded` to the operator-only set (today it needs no `Validated-by`, so Phase 2 would retire items by fiat). | ~25 |
| **G4** | `Target` hardening: reject blank/`—`; `Target: none` needs justification. | ~10 |

**G1 acceptance:** record a red, delete the failing test, run `check` — must block. Today it passes.

### Phase 2 — close Cycle E

Cycle gating (`validate_backlog.py:659-674`) blocks any `F-*` item while an `E-*` item is outside `review`/`done`/`superseded`.

- E-B10 → keep only "a ruled failure is representable" (without it an honestly-failed criterion is unclosable).
- E-B11 → absorbed by F-B8. Fixes a live bug: shipped `_template.md` still tells users to write `done`.
- E-B12, E-B15 → `superseded`, one commit each, Notes naming the ruling. **Do not delete the files.**

### Phase 3 — Cycle F (order is load-bearing)

1. **F-B1** amnesty + example pin (cycles 0–E are historical record, not re-checked).
2. **F-B2** delete SPEC.md / Layer 1 — **`rm SPEC.md` first** (mtime gate fires on every in-progress commit). Must not touch `check_agents_freshness`. Needs an ADR superseding ADR-004.
3. **F-B3** delete network fetch only (`resolve_default_ref`, `clone_framework`). **Keep `--from-local`, the manifest, the import check.** No pip.
4. **F-B4** kill the prose linter: `test_install_docs.py` 588 → ~80. **Must precede F-B5..F-B8.**
5. **F-B5** remove `contrib/wiki` (also kills `parse_front_matter`); archive cycle docs.
6. **F-B6** methodology cut; regenerate AGENTS.md same commit.
7. **F-B7** rename Layer 1/2/3 → `check_tests`/`check_lint`/`check_docs`; **promote world-gate/declaration-gate into an `<!-- agent -->` block** (today they reach the agent not at all).
8. **F-B8** trim template. **Keep `Target` and `Verification`.**
9. **F-B9** dead code: `_row_statuses` (zero callers), `cmd_status`, collapse `_mdparse`'s 5 parsers to one rule — never strip `_`.
10. **F-B10** re-land E-B15 + rewrite the smoke test as V1 acceptance.

## Open

- **E-B8.B1 (open)** — `check_layer2_verifier:297,314` still reports a timeout as "Tests failed". Same class. Seam: `describe_command_failure`.
- **AGENTS.md is at 199/200.** The next agent-facing methodology addition fails the build. F-B6 is the fix.
- **10 items at `review`** awaiting the operator. The binding constraint; no cut fixes it.
- Tags unpushed by choice — push once Phase 1's gates land.

## Deferred past V1

Packaging/pip; cutting `blue`; cutting `review_packet.py`; cutting cycle/dependency gating.

## Verification

Per item: `pytest`, `ruff check .`, `compile_agents.py --check`, `validate_backlog.py . --all` (both trees).

Rollback: `git reset --hard pre-cycle-f`; regenerate `SPEC.md` and `.git/hooks/` (`setup_hooks.py --yes`). If the hook bricks — only `validate_backlog.py` / `_mdparse.py` can do that, since it runs the working tree — use `git commit --no-verify`, repair, reinstall.
