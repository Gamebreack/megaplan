# Backlog — <project>

The **operator** is the human who owns this project: they answer the interview, confirm scope, and
write `done.md`. The agent does everything else, including maintaining this file.

## Statuses

| Status | Meaning |
|---|---|
| `pending` | Defined, not started |
| `in-progress` | Being worked now |
| `review` | Believed complete, waiting on the operator |
| `superseded` | Replaced; keeps its row and its file while something still points at it |

An item is finished when the operator writes its line in `done.md`. The agent then edits
`megaplan.md` under "what already exists" if the item changed what exists, and deletes the row from
here. This file is live work only.

## Index

<!-- example row — delete on adoption -->
| ID | Title | Status | Item file |
|---|---|---|---|
| b01 | <title, or the whole outcome when there is no item file> | pending | [b01](backlog-items/b01.md) or — |
