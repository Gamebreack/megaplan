# Simple Todo API — Megaplan example

A worked example of Megaplan applied to a zero-dependency Python Todo API:

- **Cycle 0**: Core TodoApp store & unit tests (`0-B1`)

## Layout

```
examples/simple-todo-api/
├── src/
│   └── app.py              # TodoApp implementation
├── tests/
│   └── test_app.py         # Unit tests (pytest)
├── pyproject.toml
└── docs/megaplan/
    ├── megaplan.md         # cycle overview
    ├── backlog.md          # status index across all items
    ├── glossary.md         # canonical domain glossary
    ├── backlog-items/      # one file per backlog item (0-B1.md)
    └── wiki/               # opt-in AI Wiki context
```

## Running the example

```bash
cd examples/simple-todo-api
pytest
```
