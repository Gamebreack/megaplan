# Backlog — <project>

The **operator** is the human who owns this project: they answer the interview, confirm scope, and
write `done.md`. The agent does everything else, including maintaining this file.

## Statuses

| Status | Meaning |
|---|---|
| `pending` | Defined, not started |
| `in-progress` | Being worked now |
| `review` | Believed complete, waiting on the operator |
| `superseded` | Replaced by another item, and not delivered |

An item leaves this file when the operator writes its line in `done.md` — whether it was finished or
superseded. The agent then edits `megaplan.md` under "what already exists" if the item changed what
exists, and deletes both the row here and the item file. This file is live work only.

## Index

| ID | Title | Status | Item file |
|---|---|---|---|
<!-- example row, delete this line on adoption -->
| <id> | <title, or the whole outcome when there is no item file> | pending | <link to the item file, or —> |
