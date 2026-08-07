"""Tests for `scripts/setup_hooks.py` and the commit-msg gate it installs."""

import os
import subprocess
import sys

import pytest

sys.path.append(
    os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "scripts"))
)
import setup_hooks
import validate_backlog

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))

_BACKLOG_HEAD = (
    "# Backlog\n\n## Index\n| ID | Title | Status | Owner | Depends on | Detail |\n"
    "|----|-------|--------|-------|------------|--------|\n"
)


def _git(cwd, *args):
    return subprocess.run(
        ["git", *args], cwd=str(cwd), capture_output=True, text=True, check=True
    )


def _item(item_id, status):
    return (
        f"# {item_id}\n\n## Metadata\n| Field | Value |\n|---|---|\n"
        f"| ID | {item_id} |\n| Status | {status} |\n| Workflow Step | complete |\n"
    )


def _row(item_id, status):
    return f"| {item_id} | t | {status} | — | — | [{item_id}](backlog-items/{item_id}.md) |\n"


@pytest.fixture
def repo(tmp_path):
    """A git repo with a two-item backlog, both `pending`, committed."""
    mp = tmp_path / "docs" / "megaplan"
    items = mp / "backlog-items"
    items.mkdir(parents=True)
    (mp / "backlog.md").write_text(
        _BACKLOG_HEAD + _row("D-B1", "pending") + _row("D-B2", "pending")
    )
    (items / "D-B1.md").write_text(_item("D-B1", "pending"))
    (items / "D-B2.md").write_text(_item("D-B2", "pending"))
    (mp / "glossary.md").write_text(
        "# Glossary\n\n## Terms\n\n| Term | Definition |\n|---|---|\n| X | Y |\n"
    )
    (tmp_path / "README.md").write_text("# project\n")
    _git(tmp_path, "init", "-b", "main")
    _git(tmp_path, "config", "user.email", "t@t.local")
    _git(tmp_path, "config", "user.name", "T")
    _git(tmp_path, "config", "commit.gpgsign", "false")
    _git(tmp_path, "add", "-A")
    _git(tmp_path, "commit", "-m", "chore: init")
    return tmp_path


def _set_status(repo_path, item_id, status):
    mp = repo_path / "docs" / "megaplan"
    backlog = mp / "backlog.md"
    backlog.write_text(
        backlog.read_text().replace(_row(item_id, "pending"), _row(item_id, status))
    )
    detail = mp / "backlog-items" / f"{item_id}.md"
    detail.write_text(detail.read_text().replace("| Status | pending |", f"| Status | {status} |"))
    _git(repo_path, "add", "docs/megaplan/backlog.md", f"docs/megaplan/backlog-items/{item_id}.md")


def _check(repo_path, message, capsys):
    msg_file = repo_path / ".git" / "COMMIT_EDITMSG_TEST"
    msg_file.write_text(message)
    rc = validate_backlog.check_commit_msg(str(msg_file), str(repo_path))
    captured = capsys.readouterr()
    return rc, captured.out + captured.err


def test_status_change_with_a_bare_message_is_rejected(repo, capsys):
    _set_status(repo, "D-B1", "review")
    rc, output = _check(repo, "updated some stuff\n", capsys)
    assert rc != 0, output
    assert "<type>(<ID>)" in output, output


def test_status_change_with_a_conventional_message_is_accepted(repo, capsys):
    _set_status(repo, "D-B1", "review")
    rc, output = _check(repo, "feat(D-B1): finish the first item\n", capsys)
    assert rc == 0, output


def test_two_status_changes_in_one_commit_are_rejected(repo, capsys):
    _set_status(repo, "D-B1", "review")
    _set_status(repo, "D-B2", "review")
    rc, output = _check(repo, "feat(D-B1): finish two items at once\n", capsys)
    assert rc != 0, output
    assert "D-B1" in output and "D-B2" in output, output


def test_message_naming_a_different_item_is_rejected(repo, capsys):
    _set_status(repo, "D-B1", "review")
    rc, output = _check(repo, "feat(D-B2): wrong id\n", capsys)
    assert rc != 0, output
    assert "D-B1" in output, output


def test_megaplan_skip_allows_the_commit_and_warns(repo, capsys):
    _set_status(repo, "D-B1", "review")
    _set_status(repo, "D-B2", "review")
    rc, output = _check(repo, "wip: two items [megaplan skip]\n", capsys)
    assert rc == 0, output
    assert "megaplan skip" in output.lower()
    assert "warning" in output.lower()
    log = repo / "docs" / "megaplan" / ".hook-bypass.log"
    assert log.exists(), "the bypass must be recorded, not just printed"
    assert "megaplan skip" in log.read_text().lower()


def test_commit_touching_no_backlog_files_is_unaffected(repo, capsys):
    (repo / "README.md").write_text("# project\n\nmore prose\n")
    _git(repo, "add", "README.md")
    rc, output = _check(repo, "whatever i feel like writing\n", capsys)
    assert rc == 0, output


def test_setup_hooks_installs_both_hooks_and_preserves_existing(tmp_path):
    """Both hooks are installed; an existing hook survives without --force."""
    assert "--all" in setup_hooks.HOOK_SCRIPT, (
        "the pre-commit hook must invoke validate_backlog.py with --all"
    )
    assert "commit-msg" in setup_hooks.COMMIT_MSG_HOOK_SCRIPT

    hooks = tmp_path / ".git" / "hooks"
    hooks.mkdir(parents=True)
    (tmp_path / "AGENTS.md").write_text("# root\n")
    (hooks / "pre-commit").write_text("#!/bin/sh\n# user's own\n")

    installed = setup_hooks.install_hooks(str(tmp_path), force=False)
    assert "# user's own" in (hooks / "pre-commit").read_text(), (
        "an existing hook must be preserved without --force"
    )
    assert (hooks / "commit-msg").exists()
    assert os.access(hooks / "commit-msg", os.X_OK)
    assert installed["pre-commit"] == "preserved"
    assert installed["commit-msg"] == "installed"

    forced = setup_hooks.install_hooks(str(tmp_path), force=True)
    assert "# user's own" not in (hooks / "pre-commit").read_text()
    assert forced["pre-commit"] == "installed"


def test_regression_replaying_6d3e879_is_rejected(repo, capsys):
    """Cycle C's blob commit (5 items, 34 files) is rejected by the hook."""
    mp = repo / "docs" / "megaplan"
    items = mp / "backlog-items"
    rows = "".join(_row(f"C-B{n}", "done") for n in range(1, 6))
    (mp / "backlog.md").write_text(
        _BACKLOG_HEAD + _row("D-B1", "pending") + _row("D-B2", "pending") + rows
    )
    for n in range(1, 6):
        (items / f"C-B{n}.md").write_text(_item(f"C-B{n}", "done"))
    _git(repo, "add", "-A")

    rc, output = _check(
        repo, "Refactor and enhance the Simple Todo API project\n", capsys
    )
    assert rc != 0, output
    assert "<type>(<ID>)" in output, output

    # Even with a conventional message it is still rejected: five items change.
    rc, output = _check(repo, "feat(C-B1): cycle C\n", capsys)
    assert rc != 0, output
    for n in range(1, 6):
        assert f"C-B{n}" in output, output


def test_installed_commit_msg_hook_blocks_a_real_commit(repo):
    """End-to-end: the installed hook actually blocks `git commit`."""
    scripts = repo / "scripts" / "megaplan"
    scripts.mkdir(parents=True)
    for name in ("validate_backlog.py", "_mdparse.py", "verify_workflow.py"):
        (scripts / name).write_bytes(
            open(os.path.join(REPO_ROOT, "scripts", name), "rb").read()
        )
    setup_hooks.install_hooks(str(repo), force=True)

    _set_status(repo, "D-B1", "review")
    _set_status(repo, "D-B2", "review")
    bad = subprocess.run(
        ["git", "commit", "-m", "feat(D-B1): two items at once"],
        cwd=str(repo), capture_output=True, text=True,
    )
    assert bad.returncode != 0, bad.stdout + bad.stderr
    assert "D-B2" in bad.stdout + bad.stderr


def test_body_merely_mentioning_the_token_does_not_bypass(repo, capsys):
    """Bug D-B10.B1: prose about `[megaplan skip]` must not trigger the bypass.

    The token is a directive, not a substring. It counts in the title or alone on
    its own line — never mid-sentence in a body that documents the feature.
    """
    _set_status(repo, "D-B1", "review")
    _set_status(repo, "D-B2", "review")
    message = (
        "feat(D-B1): describe the escape hatch\n"
        "\n"
        "The `[megaplan skip]` token bypasses the gate with a loud warning.\n"
    )
    rc, output = _check(repo, message, capsys)
    assert rc != 0, output
    assert "D-B2" in output, output
    assert not (repo / "docs" / "megaplan" / ".hook-bypass.log").exists()


def test_token_on_its_own_line_in_the_body_still_bypasses(repo, capsys):
    """A deliberate trailer line is still honoured."""
    _set_status(repo, "D-B1", "review")
    _set_status(repo, "D-B2", "review")
    rc, output = _check(
        repo, "feat(D-B1): two items\n\n[megaplan skip]\n", capsys
    )
    assert rc == 0, output
    assert "warning" in output.lower()


def test_commit_touching_backlog_with_no_status_change_is_accepted_with_bare_message(repo, capsys):
    """E-B4: A commit touching docs/megaplan/ with no status change needs no <type>(<ID>): subject."""
    mp = repo / "docs" / "megaplan"
    (mp / "backlog.md").write_text((mp / "backlog.md").read_text() + "\n<!-- comment -->\n")
    _git(repo, "add", "docs/megaplan/backlog.md")
    rc, output = _check(repo, "chore: install megaplan\n", capsys)
    assert rc == 0, output


def test_inline_bug_table_in_notes_does_not_count_as_status_change(repo, capsys):
    """E-B5: An inline bug table under ## Notes is not read as a status change."""
    detail = repo / "docs" / "megaplan" / "backlog-items" / "D-B1.md"
    content = detail.read_text() + "\n\n## Notes\n\n| ID | Symptom | Status |\n|---|---|---|\n| D-B1.B1 | Bug | review |\n"
    detail.write_text(content)
    _git(repo, "add", "docs/megaplan/backlog-items/D-B1.md")
    changed = validate_backlog.staged_status_changes(str(repo))
    assert changed == set(), f"expected no status changes, got {changed}"
    rc, output = _check(repo, "docs: add inline bug table\n", capsys)
    assert rc == 0, output


def test_fenced_code_block_quoting_status_does_not_count_as_status_change(repo, capsys):
    """E-B5: Quoting status inside a fenced code block is not read as a status change."""
    detail = repo / "docs" / "megaplan" / "backlog-items" / "D-B1.md"
    content = detail.read_text() + "\n\n## Notes\n\n```\n| Status | review |\n```\n"
    detail.write_text(content)
    _git(repo, "add", "docs/megaplan/backlog-items/D-B1.md")
    changed = validate_backlog.staged_status_changes(str(repo))
    assert changed == set(), f"expected no status changes, got {changed}"
    rc, output = _check(repo, "docs: add code block\n", capsys)
    assert rc == 0, output


# --------------------------------------------------------------------------- #
# E-B14: the pre-commit hook has a documented bypass
# --------------------------------------------------------------------------- #


def _install_framework(repo_path):
    """Lay out the scripts the hook needs, then install the hooks.

    Without the scripts the hook dies with `can't open file` and blocks for the
    wrong reason — which would make every assertion below pass vacuously.
    """
    scripts = repo_path / "scripts" / "megaplan"
    scripts.mkdir(parents=True, exist_ok=True)
    for name in ("validate_backlog.py", "_mdparse.py", "verify_workflow.py"):
        (scripts / name).write_bytes(
            open(os.path.join(REPO_ROOT, "scripts", name), "rb").read()
        )
    setup_hooks.install_hooks(str(repo_path), force=True)


def _commit_all(repo_path, message, env=None):
    """Attempt a real commit through the installed hooks. Returns (rc, output)."""
    full_env = dict(os.environ)
    full_env.pop("MEGAPLAN_SKIP", None)
    if env:
        full_env.update(env)
    subprocess.run(["git", "add", "-A"], cwd=str(repo_path), check=True,
                   capture_output=True, text=True)
    res = subprocess.run(["git", "commit", "-m", message], cwd=str(repo_path),
                         capture_output=True, text=True, env=full_env)
    return res.returncode, res.stdout + res.stderr


def _break_validation(repo_path):
    """Orphan a detail file so `validate_backlog --all` fails."""
    (repo_path / "docs" / "megaplan" / "backlog-items" / "D-B9.md").write_text(
        _item("D-B9", "pending")
    )


def test_pre_commit_blocks_when_validation_fails(repo):
    """Baseline: without a bypass, a broken tree blocks the commit."""
    _install_framework(repo)
    _break_validation(repo)
    rc, output = _commit_all(repo, "chore: try to commit a broken tree")
    assert rc != 0, output


def test_megaplan_skip_allows_the_pre_commit_hook_to_be_bypassed(repo):
    """E-B14: MEGAPLAN_SKIP=1 lets the commit through and says so loudly."""
    _install_framework(repo)
    _break_validation(repo)
    rc, output = _commit_all(repo, "chore: bypass the gate",
                             env={"MEGAPLAN_SKIP": "1"})
    assert rc == 0, output
    assert "MEGAPLAN_SKIP" in output or "bypass" in output.lower(), output


def test_pre_commit_bypass_is_recorded_in_the_log(repo):
    """E-B14: the bypass leaves a record in the same ledger as the commit-msg hatch."""
    _install_framework(repo)
    _break_validation(repo)
    rc, output = _commit_all(repo, "chore: bypass and record",
                             env={"MEGAPLAN_SKIP": "1"})
    assert rc == 0, output
    log = repo / "docs" / "megaplan" / ".hook-bypass.log"
    assert log.exists(), f"no bypass log written. commit output:\n{output}"
    assert "pre-commit" in log.read_text()


@pytest.mark.parametrize("value", ["0", ""])
def test_a_non_one_megaplan_skip_is_not_a_bypass(repo, value):
    """E-B14: only an explicit `1` bypasses. Anything else runs the hook."""
    _install_framework(repo)
    _break_validation(repo)
    rc, output = _commit_all(repo, "chore: not a bypass",
                             env={"MEGAPLAN_SKIP": value})
    assert rc != 0, f"MEGAPLAN_SKIP={value!r} must not bypass. Output:\n{output}"
