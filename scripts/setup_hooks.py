#!/usr/bin/env python3
import os
import stat
import sys

# Add the scripts/megaplan/ directory (where this file lives) to sys.path
# so we can import the shared markdown parser. Works whether the file is
# at <repo>/scripts/setup_hooks.py or at <repo>/scripts/megaplan/setup_hooks.py.
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from _mdparse import find_repo_root


HOOK_SCRIPT = """#!/bin/bash
# Megaplan pre-commit hook — validates every docs/megaplan/ tree in the repo:
# backlog integrity, glossary, and workflow gates.
set -e

# Walk up from this script's location to find the project root (the dir
# containing AGENTS.md or .git/). Works whether the script is at
# <root>/scripts/setup_hooks.py or <root>/scripts/megaplan/setup_hooks.py.
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
REPO_ROOT=""
DIR="$SCRIPT_DIR"
while [ "$DIR" != "/" ]; do
    if [ -f "$DIR/AGENTS.md" ] || [ -d "$DIR/.git" ]; then
        REPO_ROOT="$DIR"
        break
    fi
    DIR="$(dirname "$DIR")"
done

if [ -z "$REPO_ROOT" ]; then
    echo "Error: Could not find project root (no AGENTS.md or .git/ found in any parent directory)." >&2
    exit 1
fi

EXIT_CODE=0

VALIDATOR="$REPO_ROOT/scripts/megaplan/validate_backlog.py"
if [ ! -f "$VALIDATOR" ]; then
    VALIDATOR="$REPO_ROOT/scripts/validate_backlog.py"
fi

# The escape hatch. Loud and recorded, so a bypass is a visible decision rather
# than a silent one. `--no-verify` would disable every hook including the
# honesty gates; this disables exactly one and leaves a trail.
if [ "$MEGAPLAN_SKIP" = "1" ]; then
    echo "WARNING: MEGAPLAN_SKIP=1 — pre-commit validation was BYPASSED." >&2
    echo "         Recorded in docs/megaplan/.hook-bypass.log" >&2
    python3 "$VALIDATOR" "$REPO_ROOT" --record-bypass pre-commit >/dev/null 2>&1 || true
    exit 0
fi

if [ -f "$REPO_ROOT/docs/megaplan/backlog.md" ]; then
    echo "Megaplan: Validating every docs/megaplan/ tree and active workflow gates..."
    ARGS="--all"
    if [ "$MEGAPLAN_RUN_VERIFIER" = "1" ]; then
        ARGS="$ARGS --run-verifier"
    fi

    if ! python3 "$VALIDATOR" "$REPO_ROOT" $ARGS 2>&1; then
        echo ""
        echo "Megaplan validation FAILED. Commit blocked."
        echo "Fix the errors above and try again."
        EXIT_CODE=1
    fi
fi

exit $EXIT_CODE
"""


COMMIT_MSG_HOOK_SCRIPT = """#!/bin/bash
# Megaplan commit-msg hook — one B-item per commit.
#
# When the staged diff touches docs/megaplan/backlog-items/*.md or a status row
# in backlog.md, the message must be `<type>(<ID>): <summary>` and the commit may
# change at most one B-item's status. Bypass loudly with [megaplan skip].
set -e

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
REPO_ROOT=""
DIR="$SCRIPT_DIR"
while [ "$DIR" != "/" ]; do
    if [ -f "$DIR/AGENTS.md" ] || [ -d "$DIR/.git" ]; then
        REPO_ROOT="$DIR"
        break
    fi
    DIR="$(dirname "$DIR")"
done

if [ -z "$REPO_ROOT" ]; then
    echo "Error: Could not find project root (no AGENTS.md or .git/ found in any parent directory)." >&2
    exit 1
fi

if [ ! -f "$REPO_ROOT/docs/megaplan/backlog.md" ]; then
    exit 0
fi

VALIDATOR="$REPO_ROOT/scripts/megaplan/validate_backlog.py"
if [ ! -f "$VALIDATOR" ]; then
    VALIDATOR="$REPO_ROOT/scripts/validate_backlog.py"
fi

if ! python3 "$VALIDATOR" "$REPO_ROOT" --commit-msg "$1"; then
    echo ""
    echo "Megaplan commit-msg check FAILED. Commit blocked."
    exit 1
fi

exit 0
"""

HOOKS = {"pre-commit": HOOK_SCRIPT, "commit-msg": COMMIT_MSG_HOOK_SCRIPT}


def install_hooks(repo_root, *, force=False):
    """Install every megaplan hook into `repo_root/.git/hooks`.

    Existing hooks are preserved unless `force` — a user may have customised
    them. Returns {hook_name: "installed"|"preserved"}.
    """
    git_hooks_dir = os.path.join(repo_root, ".git", "hooks")
    if not os.path.isdir(git_hooks_dir):
        raise FileNotFoundError(
            f".git/hooks/ not found at {git_hooks_dir}. Are you in a git repository?"
        )

    results = {}
    for name, script in HOOKS.items():
        target = os.path.join(git_hooks_dir, name)
        if os.path.exists(target) and not force:
            results[name] = "preserved"
            continue
        with open(target, "w") as f:
            f.write(script)
        os.chmod(target, os.stat(target).st_mode | stat.S_IEXEC)
        results[name] = "installed"
    return results


def main():
    import argparse

    parser = argparse.ArgumentParser(description="Install the Megaplan git hooks")
    parser.add_argument(
        "-y",
        "--yes",
        "--force",
        action="store_true",
        help="Overwrite existing hooks without prompting",
    )
    args = parser.parse_args()

    # Walk up from the script's location to find the project root. Works
    # whether the script is at <root>/scripts/setup_hooks.py or
    # <root>/scripts/megaplan/setup_hooks.py.
    repo_root = find_repo_root(start=os.path.dirname(os.path.abspath(__file__)))
    git_hooks_dir = os.path.join(repo_root, ".git", "hooks")

    if not os.path.exists(git_hooks_dir):
        print(
            "Error: .git/hooks/ directory not found. Are you in a git repository?",
            file=sys.stderr,
        )
        sys.exit(1)

    existing = [n for n in HOOKS if os.path.exists(os.path.join(git_hooks_dir, n))]
    if existing and not args.yes:
        try:
            overwrite = input(
                f"These hooks already exist: {', '.join(existing)}. Overwrite? [y/N] "
            )
            if overwrite.lower() != "y":
                print("Aborted.")
                sys.exit(0)
        except EOFError:
            print(
                "Non-interactive session detected. Aborting to avoid overwrite. Use --yes or --force to overwrite.",
                file=sys.stderr,
            )
            sys.exit(1)

    results = install_hooks(repo_root, force=True)
    for name, status in results.items():
        print(f"Megaplan {name} hook {status} at {os.path.join(git_hooks_dir, name)}")
    print(
        "pre-commit validates every docs/megaplan/ tree; commit-msg enforces one "
        "B-item per commit."
    )


if __name__ == "__main__":
    main()
