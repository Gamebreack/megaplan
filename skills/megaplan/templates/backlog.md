# Backlog — <project>

<!-- Roles: the operator confirms scope and writes done.md; the agent maintains this file and item files. -->
<!-- IDs: b01, b02 — one past highest in backlog.md or done.md, never reused. -->

## Statuses

| Status | Meaning |
|---|---|
| `pending` | Scoped, not started |
| `in-progress` | Actively being worked |
| `blocked` | Waiting on an external dependency or decision |
| `review` | Implementation and checks done, waiting on operator |
| `superseded` | Replaced by another item, not delivered |

<!-- Finish rule: once the operator writes the done.md line, update megaplan.md if present, remove the row here, and either delete the item file (if git-tracked) or move it to docs/megaplan/archive/ (if git-excluded). -->

## Index

| ID | Title | Status | Item file |
|---|---|---|---|
<!-- example row, delete on adoption -->
| `<id>` | <title, or full outcome when fileless> | pending | <path to item file, or —> |
