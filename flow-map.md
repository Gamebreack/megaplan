# Flow map — from agent scoping to finished work

The path through the `megaplan` skill, from A (agent starting a task) to B (operator reviewing completion). Source: `skills/megaplan/SKILL.md`.

> **Status:** verified against skill behavior. Releases: see [CHANGELOG.md](CHANGELOG.md).

## 1. Scoping and entry paths

> Shows how an item enters the backlog via conversational interview or an existing spec, and when boundaries graduate to ADRs.

```mermaid
%%{init: {"theme":"base","themeVariables":{"fontFamily":"system-ui, -apple-system, Segoe UI, sans-serif","fontSize":"15px","primaryTextColor":"#1b221e","lineColor":"#8a968f","clusterBkg":"transparent","clusterBorder":"#b7c0ba","titleColor":"#5d6962","edgeLabelBackground":"#ffffff"},"flowchart":{"curve":"basis","nodeSpacing":22,"rankSpacing":30,"padding":14,"htmlLabels":true}}}%%
flowchart TD
    S["<b>New work request</b>"]
    P1["<b>Path 1: Conversational</b><br/>4 questions, restate non-touching"]
    P2["<b>Path 2: Existing spec</b><br/>link spec, verify acceptance"]
    R["<b>Backlog row</b><br/>docs/megaplan/backlog.md"]
    F["<b>Item file</b><br/>docs/megaplan/backlog-items/"]
    ADR["<b>ADR graduation</b><br/>docs/adr/"]

    S --> P1
    S --> P2
    P1 --> R
    P2 --> R
    R -.->|"when needed (optional)"| F
    F -->|"boundary needed"| ADR

    classDef p1 fill:#dbe8f6,stroke:#4a7fb5,color:#1b221e
    classDef p2 fill:#fbefd2,stroke:#c3962c,color:#1b221e
    classDef p3 fill:#d8eee2,stroke:#3f8f68,color:#1b221e
    class S p1
    class P1,P2,R,F p2
    class ADR p3
```

| Phase | In one line |
|---|---|
| Entry | Choose conversational interview or spec-first path based on whether a formal proposal exists. |
| Item setup | Add a backlog row (small work stays fileless with `—`), or also create an item file when needed for outcome, scope, constraints, and acceptance criteria. |
| ADRs | Graduate architectural boundaries and invariants into version-controlled ADR files. |

## 2. Execution and pickup

> Shows how an active item is loaded from the backlog and how progress is tracked via resumable logs.

```mermaid
%%{init: {"theme":"base","themeVariables":{"fontFamily":"system-ui, -apple-system, Segoe UI, sans-serif","fontSize":"15px","primaryTextColor":"#1b221e","lineColor":"#8a968f","clusterBkg":"transparent","clusterBorder":"#b7c0ba","titleColor":"#5d6962","edgeLabelBackground":"#ffffff"},"flowchart":{"curve":"basis","nodeSpacing":22,"rankSpacing":30,"padding":14,"htmlLabels":true}}}%%
flowchart TD
    B["<b>Backlog index</b><br/>docs/megaplan/backlog.md"]
    IT["<b>Active item file</b><br/>load single item"]
    LG["<b>Log appends</b><br/>dated events, commit SHAs"]
    SC["<b>Scope updates</b><br/>rewrite scope if shift occurs"]

    B -->|"status: in-progress"| IT
    IT -->|"work and errors"| LG
    IT -->|"scope changes"| SC
    LG -->|"outranks scope"| IT

    classDef p1 fill:#dbe8f6,stroke:#4a7fb5,color:#1b221e
    classDef p2 fill:#fbefd2,stroke:#c3962c,color:#1b221e
    class B p1
    class IT,LG,SC p2
```

| Phase | In one line |
|---|---|
| Pickup | Read `backlog.md` and load only the active item file; never load all item files. |
| Logs | Append dated entries to `## Log` for every event, error, and commit SHA; log outranks checkboxes. |

## 3. Finish and visibility split

> Shows how items transition to review, receive operator sign-off in `done.md`, and get cleaned up based on visibility.

```mermaid
%%{init: {"theme":"base","themeVariables":{"fontFamily":"system-ui, -apple-system, Segoe UI, sans-serif","fontSize":"15px","primaryTextColor":"#1b221e","lineColor":"#8a968f","clusterBkg":"transparent","clusterBorder":"#b7c0ba","titleColor":"#5d6962","edgeLabelBackground":"#ffffff"},"flowchart":{"curve":"basis","nodeSpacing":22,"rankSpacing":30,"padding":14,"htmlLabels":true}}}%%
flowchart TD
    W["<b>Implementation complete</b>"]
    REV["<b>Status: review</b>"]
    DON["<b>Operator done.md line</b><br/>written by operator"]
    DEL["<b>Delete file</b><br/>if git-tracked"]
    ARC["<b>Archive file</b><br/>if git-excluded"]

    W --> REV
    REV --> DON
    DON --> DEL
    DON --> ARC

    classDef p1 fill:#dbe8f6,stroke:#4a7fb5,color:#1b221e
    classDef p2 fill:#fbefd2,stroke:#c3962c,color:#1b221e
    classDef p3 fill:#d8eee2,stroke:#3f8f68,color:#1b221e
    class W p1
    class REV,DON p2
    class DEL,ARC p3
```

| Phase | In one line |
|---|---|
| Sign-off | Set backlog row to `review` and prompt operator for a one-line entry in `done.md`. |
| Cleanup | Remove backlog row; delete item file if git-tracked or move to archive if git-excluded. |

## Where it lives

| Phase | Path |
|---|---|
| Methodology & Rules | `skills/megaplan/SKILL.md` |
| Templates | `skills/megaplan/templates/` |
| Checks & Tests | `scripts/validate.py`, `tests/` |

Updated 2026-11-29 · See [CHANGELOG.md](CHANGELOG.md) for releases
