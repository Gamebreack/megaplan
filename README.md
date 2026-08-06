# Megaplan

A plan-tracking skill for AI agent harnesses. Gives agents the roadmap, backlog, and workflow they need to deliver software incrementally — without losing coherence across sessions.

## Why it exists

AI agents start with zero memory each session. Megaplan fixes that by encoding *what was decided*, *why*, and *what still needs to happen* into files the agent reads at the start of every task.

## How it works

**Cycles → B-items.** A Cycle is a major milestone (Cycle 0 scaffolds the project; Cycle A delivers the first domain; and so on). Each cycle contains sequenced B-items — the atomic unit of work.

**The workflow is mandatory.** Every B-item follows: `document (pre) → red → green → blue → document (post) → COMPLETE`. No production code before a failing test. No closing an item without updating docs.

**Dual-update discipline:** Every status change updates both the global `backlog.md` index and the individual B-item detail file in the same commit. Generated `SPEC.md` files are ephemeral workflow artifacts and are listed in `.gitignore` so they are not tracked in git repositories.

See `docs/methodology.md` for the full reference.

## Quick start

Prerequisites: **Python 3.10+** and **git**. Run this in your project directory (any git repo):

```bash
curl -sSL https://raw.githubusercontent.com/Gamebreack/megaplan/main/scripts/bootstrap.py | python3 -
```

That shallow-clones the framework (`git clone --depth 1`), then lays out `AGENTS.md` at the root, `docs/megaplan/` with the four core templates, the framework scripts under `scripts/megaplan/`, and the pre-commit hook. The bootstrap picks the **newest release tag** automatically; pin a specific tag or branch with `--ref v2.0.0`.

Verify the install any time with the unified CLI runner:

```bash
python scripts/megaplan/megaplan.py selftest
# expected: "selftest OK: Megaplan install is internally consistent."
# (verifies framework script SHA-256 integrity and user document file presence)
```

### Windows

There is no PowerShell installer — the Python bootstrap covers Windows, since **Python 3.10+** and **Git for Windows** are prerequisites on every platform. In PowerShell:

```powershell
python -c "import urllib.request,runpy,tempfile,os;u='https://raw.githubusercontent.com/Gamebreack/megaplan/main/scripts/bootstrap.py';d=tempfile.mkdtemp();p=os.path.join(d,'bootstrap.py');open(p,'wb').write(urllib.request.urlopen(u).read());runpy.run_path(p,run_name='__main__')"
```

Or in two steps, which is easier to read and to audit:

```powershell
git clone --depth 1 https://github.com/Gamebreack/megaplan.git $env:TEMP\megaplan
python $env:TEMP\megaplan\scripts\bootstrap.py --from-local $env:TEMP\megaplan
```

> **Limitations:** The pre-commit hook is a bash script and requires Git Bash (installed by default with Git for Windows). PowerShell-native git hooks are not supported.

```bash
python scripts/megaplan/verify_workflow.py --selftest
```

### Flags

| Flag | What it does |
|------|--------------|
| `--force` | Overwrite existing files (default: skip, with a warning) |
| `--ref v2.0.0` | Pin a specific version (tag or branch name) |
| `--project-dir PATH` | Install into a different directory (default: current) |
| `--from-local PATH` | Use a local framework checkout instead of cloning (testing/dev) |
| `--skip-hook` | Skip the pre-commit hook install |
| `--skip-self-test` | Skip the self-test at the end (not recommended) |

Re-running the bootstrap is idempotent: existing files are skipped (with a warning), the existing pre-commit hook is preserved unless `--force` is passed.

### Passing flags

Pass flags through the pipe by using `python3 -`:

```bash
curl -sSL https://raw.githubusercontent.com/Gamebreack/megaplan/main/scripts/bootstrap.py | python3 - --ref v2.0.0
```

### Troubleshooting

- **`Error: <dir> is not a git repository`** — Run `git init` first, or pass `--skip-hook` to install without the hook.
- **`Error: `git` was not found on PATH`** — Install git, or pass `--from-local PATH` if you already have a framework checkout.
- **`warning: could not list remote tags`** — Network blocked; the bootstrap fell back to the repo's default branch (unstable). Pass `--ref v2.0.0` to pin a release.
- **`Self-test: FAILED`** — Run `python scripts/megaplan/verify_workflow.py --selftest` for the specific missing files. The most common cause is a partial lay-out from a previous interrupted run; re-run the bootstrap.
- **Python version** — Megaplan requires Python 3.10+. Check with `python3 --version`.

## Harness compatibility

After the bootstrap, your `AGENTS.md` is at the project root. Different harnesses pick it up differently:

| Harness | How it picks up `AGENTS.md` |
|---------|-----------------------------|
| **OpenCode** | Loaded automatically from the project root |
| **Hermes Agent** | Loaded automatically, or `hermes skills install Gamebreack/megaplan` |
| **Claude Code** | Create `CLAUDE.md` with `@AGENTS.md`, or symlink: `ln -s AGENTS.md CLAUDE.md` |
| **Cursor** | AGENTS.md is auto-loaded; or create `.cursorrules` with `cat AGENTS.md >> .cursorrules` |
| **Aider** | Read AGENTS.md via `--read` flag or `CONVENTIONS.md` symlink |
| **Windsurf** | AGENTS.md is auto-loaded; or rename to `.windsurfrules` |
| **GitHub Copilot** | AGENTS.md is loaded via `.github/copilot-instructions.md` symlink: `ln -s ../../AGENTS.md .github/copilot-instructions.md` |

## Marketplace install

You can also install Megaplan via AI coding tool marketplaces:

| Harness | How to install |
|---------|----------------|
| **Hermes Agent** | `hermes skills install Gamebreack/megaplan` |
| **OpenCode** | Manual install: copy the files to `.opencode/skills/megaplan/` (marketplace integration coming) |

## File inventory

| Path | Purpose |
|------|---------|
| `AGENTS.md` | The agent-facing rules — **generated** from `docs/methodology.md`, copied to your project root by the bootstrap. Never edit by hand. |
| `templates/megaplan.md` | Starter for your project root plan |
| `templates/backlog.md` | Starter for your backlog index |
| `templates/glossary.md` | Starter for your domain glossary |
| `templates/backlog-item.md` | Starter for each B-item detail file |
| `templates/adr.md` | Starter for Architecture Decision Records (ADRs) |
| `scripts/bootstrap.py` | The dumb-install bootstrap (one-line install, all platforms) |
| `scripts/megaplan.py` | Unified CLI runner (`init`, `check`, `status`, `selftest`) |
| `scripts/compile_spec.py` | Compile a B-item into `SPEC.md` |
| `scripts/compile_agents.py` | Compile `docs/methodology.md` into `AGENTS.md` |
| `scripts/validate_backlog.py` | Verify backlog integrity and cycle sync |
| `scripts/verify_workflow.py` | Workflow gate enforcement + `--selftest` |
| `scripts/_mdparse.py` | Shared markdown helpers |
| `scripts/setup_hooks.py` | Pre-commit hook installer |
| `docs/methodology.md` | Full methodology reference — the single authored source for every rule |
| `examples/simple-todo-api/` | Complete runnable example: Python Todo API with a pytest suite |
| `contrib/wiki/` | Optional AI-wiki add-on (extracted from core; not installed) |

---

v2.0.0
