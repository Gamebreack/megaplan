"""Tests for review_packet.py — D-B6."""
import os
import subprocess
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))

import review_packet
import verify_workflow

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def test_clean_item_produces_empty_gaps(tmp_path):
    """Clean item produces empty Gaps and exit 0."""
    item = tmp_path / "0-B1.md"
    item.write_text(
        "# 0-B1: Test\n\n## Metadata\n| Field | Value |\n|---|---|\n"
        "| ID | 0-B1 |\n| Status | review |\n| Workflow Step | complete |\n"
        "| Target | existing.py |\n\n"
        "## Outcome\nSomething useful.\n\n"
        "## Scope\n- [x] Do the thing\n\n"
        "## Test plan\n| Level | File | Intent |\n|---|---|---|\n"
        "| Unit | test.py | Cover the thing |\n\n"
        "## Verification & Acceptance Criteria\n- [x] Tests pass\n"
    )
    (tmp_path / "existing.py").write_text("# exists\n")
    verify_workflow.save_workflow_state(str(tmp_path), {
        "0-B1": {"step": "green", "test_cmd": "pytest", "verification": "tdd", "failing": ["test.py::test_x"]}
    })

    packet, gaps = review_packet.build_review_packet(str(item), str(tmp_path))
    assert gaps == []
    assert "None — item is clean" in packet


def test_missing_target_appears_in_gaps(tmp_path):
    """Missing Target path appears in Gaps."""
    item = tmp_path / "0-B1.md"
    item.write_text(
        "# 0-B1: Test\n\n## Metadata\n| Field | Value |\n|---|---|\n"
        "| ID | 0-B1 |\n| Status | review |\n| Workflow Step | complete |\n"
        "| Target | missing.py |\n\n"
        "## Outcome\nSomething.\n\n"
        "## Scope\n- [x] Do it\n\n"
        "## Test plan\n- test\n\n"
        "## Verification & Acceptance Criteria\n- [x] Done\n"
    )
    verify_workflow.save_workflow_state(str(tmp_path), {
        "0-B1": {"step": "green", "test_cmd": "pytest", "verification": "tdd"}
    })

    packet, gaps = review_packet.build_review_packet(str(item), str(tmp_path))
    assert any("Target path missing: missing.py" in g for g in gaps)


def test_unchecked_scope_in_gaps(tmp_path):
    """Scope bullet with unchecked box appears in Gaps."""
    item = tmp_path / "0-B1.md"
    item.write_text(
        "# 0-B1: Test\n\n## Metadata\n| Field | Value |\n|---|---|\n"
        "| ID | 0-B1 |\n| Status | review |\n| Workflow Step | complete |\n\n"
        "## Outcome\nSomething.\n\n"
        "## Scope\n- [ ] Not done yet\n- [x] Done\n\n"
        "## Test plan\n- test\n\n"
        "## Verification & Acceptance Criteria\n- [x] Done\n"
    )
    verify_workflow.save_workflow_state(str(tmp_path), {
        "0-B1": {"step": "green", "test_cmd": "pytest", "verification": "tdd"}
    })

    packet, gaps = review_packet.build_review_packet(str(item), str(tmp_path))
    assert any("Unchecked Scope" in g for g in gaps)


def test_absent_workflow_state_reported(tmp_path):
    """Absent .workflow-state.json entry is reported cleanly."""
    item = tmp_path / "0-B1.md"
    item.write_text(
        "# 0-B1: Test\n\n## Metadata\n| Field | Value |\n|---|---|\n"
        "| ID | 0-B1 |\n| Status | review |\n| Workflow Step | complete |\n\n"
        "## Outcome\nSomething.\n\n"
        "## Scope\n- [x] Done\n\n"
        "## Test plan\n- test\n\n"
        "## Verification & Acceptance Criteria\n- [x] Done\n"
    )

    packet, gaps = review_packet.build_review_packet(str(item), str(tmp_path))
    assert any("workflow-state" in g.lower() for g in gaps)


def test_format_md_adds_header(tmp_path):
    """--format md adds a top-level header."""
    item = tmp_path / "0-B1.md"
    item.write_text(
        "# 0-B1: Test\n\n## Metadata\n| Field | Value |\n|---|---|\n"
        "| ID | 0-B1 |\n| Status | review |\n| Workflow Step | complete |\n\n"
        "## Outcome\nSomething.\n\n"
        "## Scope\n- [x] Done\n\n"
        "## Test plan\n- test\n\n"
        "## Verification & Acceptance Criteria\n- [x] Done\n"
    )
    verify_workflow.save_workflow_state(str(tmp_path), {
        "0-B1": {"step": "green", "test_cmd": "pytest", "verification": "tdd"}
    })

    packet, _ = review_packet.build_review_packet(str(item), str(tmp_path), format_md=True)
    assert packet.startswith("# Review Packet: 0-B1")


# --------------------------------------------------------------------------- #
# D-B6.B1: `Target` is read raw — the emphasis-stripping parser mangles paths
# --------------------------------------------------------------------------- #


def test_snake_case_target_paths_are_not_reported_missing(tmp_path):
    """Bug D-B6.B1: `scripts/validate_backlog.py` must not become
    `scripts/validatebacklog.py`. Live output on D-B7 named four existing files."""
    scripts = tmp_path / "scripts"
    scripts.mkdir()
    for name in ("validate_backlog.py", "verify_workflow.py", "compile_spec.py"):
        (scripts / name).write_text("# real file\n")
    item = tmp_path / "0-B1.md"
    item.write_text(
        "# 0-B1: Test\n\n## Metadata\n| Field | Value |\n|---|---|\n"
        "| ID | 0-B1 |\n| Status | review |\n| Workflow Step | complete |\n"
        "| Target | `scripts/validate_backlog.py`, `scripts/verify_workflow.py`, "
        "`scripts/compile_spec.py` |\n\n"
        "## Outcome\nSomething.\n\n"
        "## Scope\n- [x] Do it\n\n"
        "## Test plan\n| Level | File | Intent |\n|---|---|---|\n"
        "| Unit | x | Do it |\n\n"
        "## Verification & Acceptance Criteria\n- [x] Done\n"
    )
    verify_workflow.save_workflow_state(str(tmp_path), {
        "0-B1": {"step": "green", "test_cmd": "pytest", "verification": "tdd"}
    })

    _, gaps = review_packet.build_review_packet(str(item), str(tmp_path))
    assert not any("Target path missing" in g for g in gaps), gaps


# --------------------------------------------------------------------------- #
# D-B6 (finish): the Diff section, and Scope bullets with no Test plan row
# --------------------------------------------------------------------------- #


def _git(tmp_path, *args):
    return subprocess.run(
        ["git", *args], cwd=str(tmp_path), check=True, capture_output=True, text=True
    ).stdout


def _item_text(target, scope="- [x] Change the widget", test_plan="| Unit | t | widget |"):
    return (
        "# 0-B1: Test\n\n## Metadata\n| Field | Value |\n|---|---|\n"
        "| ID | 0-B1 |\n| Status | review |\n| Workflow Step | complete |\n"
        f"| Target | {target} |\n\n"
        "## Outcome\nSomething.\n\n"
        f"## Scope\n{scope}\n\n"
        f"## Test plan\n| Level | File | Intent |\n|---|---|---|\n{test_plan}\n\n"
        "## Verification & Acceptance Criteria\n- [x] Done\n"
    )


def _repo_with_item(tmp_path, target, **kw):
    """A git repo whose HEAD commit changed `widget.py` and `stray.py`."""
    _git(tmp_path, "init", "-q")
    _git(tmp_path, "config", "user.email", "t@example.com")
    _git(tmp_path, "config", "user.name", "t")
    (tmp_path / "widget.py").write_text("# v1\n")
    _git(tmp_path, "add", "-A")
    _git(tmp_path, "commit", "-q", "--no-verify", "-m", "chore: base")
    base = _git(tmp_path, "rev-parse", "HEAD").strip()

    item = tmp_path / "0-B1.md"
    item.write_text(_item_text(target, **kw))
    (tmp_path / "widget.py").write_text("# v2\n")
    (tmp_path / "stray.py").write_text("# not declared\n")
    verify_workflow.save_workflow_state(str(tmp_path), {
        "0-B1": {
            "step": "green", "test_cmd": "pytest", "verification": "tdd",
            "failing": ["t::x"], "sha": base, "recorded_at_commit": base,
        }
    })
    _git(tmp_path, "add", "-A")
    _git(tmp_path, "commit", "-q", "--no-verify", "-m", "feat(0-B1): change widget")
    return item


def test_file_changed_outside_target_is_a_gap_and_exits_one(tmp_path):
    """A changed file not listed in `Target` is flagged; the CLI exits 1."""
    item = _repo_with_item(tmp_path, "`widget.py`")

    packet, gaps = review_packet.build_review_packet(str(item), str(tmp_path))
    assert any("stray.py" in g and "not listed in Target" in g for g in gaps), gaps
    assert not any("widget.py" in g for g in gaps), gaps
    assert "## Diff" in packet

    result = subprocess.run(
        [sys.executable, os.path.join(REPO_ROOT, "scripts", "review_packet.py"),
         str(item), "--project-dir", str(tmp_path)],
        capture_output=True, text=True,
    )
    assert result.returncode == 1, result.stdout


def test_diff_section_uses_git_diff_stat_over_the_recorded_range(tmp_path):
    """`## Diff` is `git diff --stat <recorded_at_commit>..<tip>`, not a commit log."""
    item = _repo_with_item(tmp_path, "`widget.py`, `stray.py`")

    packet, _ = review_packet.build_review_packet(str(item), str(tmp_path))
    diff = packet.split("## Diff", 1)[1].split("## Checks", 1)[0]
    assert "widget.py" in diff and "stray.py" in diff, diff
    assert "changed" in diff or "insertion" in diff, (
        f"expected git diff --stat output, got: {diff}"
    )


def test_scope_bullet_with_no_test_plan_row_is_a_gap(tmp_path):
    """A Scope bullet no Test plan row covers appears in Gaps (cycle rule 4)."""
    item = _repo_with_item(
        tmp_path,
        "`widget.py`, `stray.py`",
        scope="- [x] Change the widget\n- [x] Also rewire the flux capacitor",
        test_plan="| Unit | t | widget |",
    )

    _, gaps = review_packet.build_review_packet(str(item), str(tmp_path))
    assert any(
        "no Test plan row" in g and "flux capacitor" in g for g in gaps
    ), gaps
    assert not any("no Test plan row" in g and "widget" in g for g in gaps), gaps


def test_regression_c_b4_at_6d3e879_names_the_nonexistent_target(tmp_path):
    """The packet would have caught a real Cycle C defect: `examples/todo-app`
    was named as C-B4's `Target` and never existed."""
    content = subprocess.run(
        ["git", "show", "6d3e879:docs/megaplan/backlog-items/C-B4.md"],
        cwd=REPO_ROOT, capture_output=True, text=True, check=True,
    ).stdout
    item = tmp_path / "C-B4.md"
    item.write_text(content)

    _, gaps = review_packet.build_review_packet(str(item), str(tmp_path))
    assert any("examples/todo-app" in g for g in gaps), gaps


def test_another_items_commit_is_not_attributed_to_this_item(tmp_path):
    """The diff is the union of commits naming *this* item, not `base..HEAD`.

    Found by running the packet over the whole cycle: with a bare `..HEAD` range,
    reviewing D-B4 reported 14 files belonging to D-B2, D-B6, D-B7, D-B8 and D-B9
    because they were committed in between. That is the same class of false gap
    D-B6.B1 was reopened to remove.
    """
    _git(tmp_path, "init", "-q")
    _git(tmp_path, "config", "user.email", "t@example.com")
    _git(tmp_path, "config", "user.name", "t")
    (tmp_path / "widget.py").write_text("# v1\n")
    _git(tmp_path, "add", "-A")
    _git(tmp_path, "commit", "-q", "--no-verify", "-m", "chore: base")
    base = _git(tmp_path, "rev-parse", "HEAD").strip()

    item = tmp_path / "0-B1.md"
    item.write_text(_item_text("`widget.py`"))
    verify_workflow.save_workflow_state(str(tmp_path), {
        "0-B1": {
            "step": "green", "test_cmd": "pytest", "verification": "tdd",
            "failing": ["t::x"], "sha": base, "recorded_at_commit": base,
        }
    })
    (tmp_path / "widget.py").write_text("# v2\n")
    _git(tmp_path, "add", "-A")
    _git(tmp_path, "commit", "-q", "--no-verify", "-m", "feat(0-B1): change widget")

    (tmp_path / "someone_elses.py").write_text("# another item's file\n")
    _git(tmp_path, "add", "-A")
    _git(tmp_path, "commit", "-q", "--no-verify", "-m", "feat(0-B2): unrelated work")

    packet, gaps = review_packet.build_review_packet(str(item), str(tmp_path))
    assert not any("someone_elses.py" in g for g in gaps), gaps
    assert "someone_elses.py" not in packet, packet
