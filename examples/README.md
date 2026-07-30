# Megaplan Examples

This directory contains a complete, working example of a Megaplan-enabled project.

## What this is

A simple Python Todo API project demonstrating:
- Cycle 0 (Core Logic & Tests): In-memory TodoApp store, unit tests, and AI Wiki context.

The example shows how Megaplan looks in practice: real source code, tests (`pytest`), backlog items, and status values.

## How to read it

Start with `docs/megaplan/megaplan.md` to see the overall roadmap, then:
1. `docs/megaplan/backlog.md` — Global index with all items
2. `docs/megaplan/backlog-items/` — Individual item details
3. `src/app.py` & `tests/test_app.py` — Source code and unit test implementation

## Running tests

```bash
cd examples/simple-todo-api
pytest
```
