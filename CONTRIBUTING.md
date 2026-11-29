# Contributing

Thanks for helping. This guide takes you from a clone to a pull request. The [rules in AGENTS.md](AGENTS.md) apply to every change and are not repeated here.

## Where to go

| You want to… | Go to |
|---|---|
| Report a bug | [Bug issue](https://github.com/Gamebreack/megaplan/issues/new?template=bug.md) |
| Suggest an improvement | [Idea issue](https://github.com/Gamebreack/megaplan/issues/new?template=idea.md) |
| Report a security problem | [SECURITY.md](SECURITY.md), privately, never as a public issue |
| See what changed | [CHANGELOG.md](CHANGELOG.md) |

## Quick start

| Step | Command or action |
|---|---|
| 1. Get the code | Maintainers: `git clone https://github.com/Gamebreack/megaplan.git`. Outside contributors: fork first, then `git clone https://github.com/<your-account>/megaplan.git` |
| 2. Install the hooks (once per clone) | `cd megaplan`, then `pre-commit install` (needs [pre-commit](https://pre-commit.com)) |
| 3. Make the change | on a feature branch |
| 4. Run the checks | the [required checks](#required-checks) |
| 5. Propose it | open a pull request against `main` (maintainers from `dev`, contributors from their fork) |

## Required checks

CI runs these commands. They must pass before merge and before release. Python 3.9 or later.

```bash
pre-commit run gitleaks --all-files
MEGAPLAN_PRE_PUSH_GUARDS_ONLY=1 scripts/hooks/pre_push.sh
scripts/check-doc-length.sh
python3 scripts/validate.py
python3 -m unittest discover -s tests
```

## How a change flows

The diagram shows the maintainer path. Solid lines are every change; the dashed box is a release.

```mermaid
%%{init: {"theme":"base","themeVariables":{"fontFamily":"system-ui, -apple-system, Segoe UI, sans-serif","fontSize":"15px","primaryTextColor":"#1b221e","lineColor":"#8a968f","clusterBkg":"transparent","clusterBorder":"#b7c0ba","titleColor":"#5d6962","edgeLabelBackground":"#ffffff"},"flowchart":{"curve":"basis","nodeSpacing":22,"rankSpacing":30,"padding":14,"htmlLabels":true}}}%%
flowchart LR
    F["<b>Feature branch</b><br/>local only"]
    H["<b>Commit hooks</b><br/>secrets, limits, validator"]
    D["<b>dev</b><br/>the one pushed branch"]
    P["<b>Pull request</b><br/>CI + review"]
    M["<b>main</b>"]
    R["<b>Release</b><br/>tag + GitHub release"]

    F --> H
    H -->|"merge"| D
    D -->|"push hook, PR"| P
    P -->|"merge"| M
    M -.->|"when releasing"| R

    classDef p1 fill:#dbe8f6,stroke:#4a7fb5,color:#1b221e
    classDef p2 fill:#fbefd2,stroke:#c3962c,color:#1b221e
    classDef p3 fill:#d8eee2,stroke:#3f8f68,color:#1b221e
    classDef side fill:#f5f6f5,stroke:#a9b4ad,color:#5d6962,stroke-dasharray:4 3
    class F,H p1
    class D,P p2
    class M p3
    class R side
    linkStyle 4 stroke:#8a968f,stroke-width:1.5px,stroke-dasharray:2 3
```

**Branches:** the branch rule is in [AGENTS.md](AGENTS.md#hard-rules).

## Before you open a pull request

- [ ] All [required checks](#required-checks) pass
- [ ] `pre-commit run --all-files` passes, without bypassing hooks ([hard rules](AGENTS.md#hard-rules))
- [ ] `CHANGELOG.md` has an entry under `[Unreleased]`, or the change is not user-facing
- [ ] The [hard rules in AGENTS.md](AGENTS.md#hard-rules) hold (including the flow-map rule)

## What the hooks check

Hooks run on commit and on push. Fix what they report.

| Hook | When | What it does |
|---|---|---|
| Secret scan (gitleaks) | commit | blocks credentials and tokens |
| `.env`, `CONTEXT.md`, and `docs/megaplan/` guards | commit | keeps environment files and local planning out of git |
| Hygiene | commit | trailing whitespace, end of file, YAML, merge markers, large files |
| Line limits | commit | doc line limits (see AGENTS.md) |
| Portability guard | commit | no absolute home paths |
| Validator | commit | frontmatter, links and the skill's content check |
| `scripts/hooks/pre_push.sh` | push | checks the checkout and pushed files for forbidden paths, then runs checks and tests |

## Versioning

Versions are SemVer tags only (for example `v2.0.0`), applied to the skill's behavior:

| Bump | When |
|---|---|
| Patch | wording and template fixes that do not change what the skill asks of an agent |
| Minor | new or changed workflow or structure rules |
| Major | a breaking change to how Megaplan tracks plans or items |

## Releasing

For maintainers. Work through the steps in order; each one gates the next.

1. In a pull request, move the `[Unreleased]` entries in `CHANGELOG.md` under `## [X.Y.Z] - YYYY-MM-DD` and update the compare links.
2. Run pre-release verification on that pull request while it is up to date with `main`: a fresh verifier run plus an independent review panel. Merge only with no open blocker findings.
3. Only with operator approval: after the pull request merges, create the annotated tag `vX.Y.Z` on the merge commit and push it.
4. Create the GitHub release with that version's changelog section as its notes: `gh release create vX.Y.Z --verify-tag --title "vX.Y.Z — <summary>" --notes-file <section>`.
