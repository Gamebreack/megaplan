"""Tests for `scripts/setup_hooks.py` (the installed git hooks)."""

import os
import sys

sys.path.append(
    os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "scripts"))
)
import setup_hooks


def test_pre_commit_hook_validates_every_tree():
    """The pre-commit hook passes --all so nested trees are validated too."""
    assert "--all" in setup_hooks.HOOK_SCRIPT, (
        "the pre-commit hook must invoke validate_backlog.py with --all"
    )
