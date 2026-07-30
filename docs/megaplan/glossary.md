# Glossary

Canonical domain terms for the megaplan framework. Every agent session uses these
words — no synonyms, no improvisation.

## Terms

| Term | Definition | Canonical example | Common confusions | Category |
|------|------------|-------------------|-------------------|----------|
| Megaplan | The plan-tracking framework shipped by this repo. | "Megaplan v2.0.0" | Not "the project a user is building" — the framework is the tool. | Framework |
| Cycle | A major delivery milestone. Cycle 0 scaffolds; Cycle A delivers the first domain. | "Cycle 0 — Scaffold" | Not the same as a "sprint" or "iteration" — cycles gate each other. | Framework |
| B-item | A single, atomic deliverable with its own file. | `0-B1: suggest_pages helper` | Not a "task" or "ticket" — B-items carry their own scope, test plan, and acceptance criteria. | Framework |
| Workflow step | One of `document-pre`, `red`, `green`, `blue`, `document-post`, `complete`. | `Workflow Step: red` | The "step" is the *current position* in the mandatory sequence, not a status. | Framework |
| Layer 1 | Karpathy's spec-compilation gate: B-item compiled to `SPEC.md` before `red`. | `check_layer1_spec` | "Compile the spec" — Layer 1 is about context control. | Framework |
| Layer 2 | Karpathy's multi-stage verifier: tests → lint/types → docs. | `check_layer2_verifier` | The *executable* check, run inside the sandbox. | Framework |
| Layer 3 | Karpathy's documentation check: backlog/detail dual-update plus glossary. | `check_layer3_ingestion` | The *documentation-system* check at `document (post) → COMPLETE`. | Framework |
| Gate | A specific check inside `verify_workflow.py` that must pass before advancing. | "GATE PASSED — Safe to advance from `red` to `green`." | Gates can be blocking or advisory; the distinction matters. | Framework |
| Dual-update | The rule that every status change updates both `backlog.md` and the detail file in the same commit. | `Status: done` in both files | Not a suggestion — index/detail drift is a documentation bug. | Framework |
| Sandbox | The isolated execution environment required for all verification commands. | "Run pytest inside the sandbox" | Not the same as the host shell — the methodology forbids host execution of verification commands. | Framework |
| Red | The workflow step requiring an observed failing test in the live test suite. | `Workflow Step: red` | Not a prose paragraph — red is proven by live test execution. | Framework |
| Green | The workflow step requiring live verification that the observed failing test now passes. | `Workflow Step: green` | Not a declaration — green is proven by live test execution. | Framework |
| World-gate | A gate that measures something real in the physical world or execution environment. | "Live test suite execution" | Unlike declaration-gates, world-gates cannot be satisfied by typing prose. | Framework |
| Declaration-gate | A gate that reads a field the agent wrote about itself. | "Checking non-empty paragraph" | Weak gate — vulnerable to agent self-authorization without doing work. | Framework |
| Smoke test | An end-to-end exercise of the *installed* product in a throwaway project: bootstrap, then drive one B-item through the whole lifecycle. | `tests/test_smoke_end_to_end.py` | Not a unit test of a gate function — a smoke test only ever calls the documented CLI, never imports the framework. | Framework |
| Friction log | The record of every place the repo's own documentation was ambiguous, missing, or had to be replaced by reading source. | "Friction log" in `D-B12.md`'s Notes | Not a bug list — friction is about the docs, a bug item is about behaviour. | Framework |
| Legacy validation | `Validated-by: pre-D-B5 legacy` — an operator ratification, recorded once, of items that were already `done` before the `Validated-by` gate existed. | `C-B1` … `C-B5` | Not a human name and not a licence to write new `Validated-by` values: it is retroactive, granted by the operator, and closed. | Framework |
