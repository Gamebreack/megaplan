import os
import subprocess
import sys
from unittest.mock import mock_open, patch

import pytest

# Add scripts directory to path to import validate_backlog
sys.path.append(
    os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "scripts"))
)
import validate_backlog


def test_parse_id_parts():
    assert validate_backlog.parse_id_parts("0-B1") == ("0", 1)
    assert validate_backlog.parse_id_parts("A-B12") == ("A", 12)
    assert validate_backlog.parse_id_parts("Cycle1-B3") == ("Cycle1", 3)
    assert validate_backlog.parse_id_parts("A-B1.B2") == ("A", 1)
    assert validate_backlog.parse_id_parts("invalid") == (None, None)


def test_cycle_key():
    assert validate_backlog.cycle_key("0") == ("", 0, "")
    assert validate_backlog.cycle_key("A") == ("A",)
    assert validate_backlog.cycle_key("Cycle1") == ("CYCLE", 1, "")
    assert validate_backlog.cycle_key("Cycle10") == ("CYCLE", 10, "")
    assert validate_backlog.cycle_key("Cycle2") == ("CYCLE", 2, "")
    # Check that sorting cycle names works correctly with cycle_key
    cycles = ["Cycle10", "Cycle2", "0", "A", "Cycle1"]
    sorted_cycles = sorted(cycles, key=validate_backlog.cycle_key)
    assert sorted_cycles == ["0", "A", "Cycle1", "Cycle2", "Cycle10"]


def test_parse_markdown_section():
    content = """# Header

## Metadata
| Field | Value |
|---|---|
| Status | in-progress |

## Scope
- Task 1
- Task 2
"""
    metadata = validate_backlog.parse_markdown_section(content, "Metadata")
    assert "Status | in-progress" in metadata

    scope = validate_backlog.parse_markdown_section(content, "Scope")
    assert "- Task 1" in scope
    assert "- Task 2" in scope

    nonexistent = validate_backlog.parse_markdown_section(content, "Nonexistent")
    assert nonexistent == ""


def test_parse_detail_metadata():
    content = """# B-item

## Metadata
| Field | Value |
|---|---|
| Status | done |
| Workflow Step | Complete |
"""
    with patch("builtins.open", mock_open(read_data=content)):
        with patch("os.path.exists", return_value=True):
            metadata = validate_backlog.parse_detail_metadata("dummy_path")
            assert metadata == {"status": "done", "workflow step": "complete"}


def test_parse_backlog_index():
    backlog_content = """# Backlog

## Index
| ID | Title | Status | Owner | Depends on | Detail |
|----|-------|--------|-------|------------|--------|
| 0-B1 | Scaffold | done | team | — | [0-B1](0-B1.md) |
| A-B1 | Feature | pending | team | 0-B1 | [A-B1](A-B1.md) |
"""
    with patch("builtins.open", mock_open(read_data=backlog_content)):
        with patch("os.path.exists", return_value=True):
            items = validate_backlog.parse_backlog_index("dummy_path")
            assert len(items) == 2
            assert items[0]["id"] == "0-B1"
            assert items[0]["status"] == "done"
            assert items[1]["id"] == "A-B1"
            assert items[1]["status"] == "pending"
            assert items[1]["depends on"] == "0-B1"


def test_validate_glossary_single_success():
    glossary_content = """# Glossary

## Terms
| Term | Definition | Canonical example | Common confusions |
|------|------------|-------------------|-------------------|
| Client | A user program | `client.connect()` | Synonyms: consumer |
"""

    def mock_exists(path):
        if path.endswith("glossary-map.md"):
            return False
        if path.endswith("glossary.md"):
            return True
        return False

    with patch("builtins.open", mock_open(read_data=glossary_content)):
        with patch("os.path.exists", mock_exists):
            errors = validate_backlog.validate_glossary("dummy_root")
            assert len(errors) == 0


def test_validate_glossary_single_failure_no_terms():
    glossary_content = """# Glossary

## Terms
| Term | Definition | Canonical example | Common confusions |
|------|------------|-------------------|-------------------|
| | | | |
"""

    def mock_exists(path):
        if path.endswith("glossary-map.md"):
            return False
        if path.endswith("glossary.md"):
            return True
        return False

    with patch("builtins.open", mock_open(read_data=glossary_content)):
        with patch("os.path.exists", mock_exists):
            errors = validate_backlog.validate_glossary("dummy_root")
            assert len(errors) > 0
            assert any("contains no terms" in err for err in errors)


def test_validate_glossary_multi_domain_success():
    map_content = """# Glossary Map
| Domain | Path |
|---|---|
| Domain A | [glossary-a.md](docs/megaplan/glossary-a.md) |
| Domain B | [glossary-b.md](docs/megaplan/glossary-b.md) |
"""
    glossary_a_content = """# Glossary A
## Terms
| Term | Definition | Canonical example | Common confusions |
|---|---|---|---|
| Account | User login | `Account()` | — |
"""
    glossary_b_content = """# Glossary B
## Terms
| Term | Definition | Canonical example | Common confusions |
|---|---|---|---|
| Billing | Billing state | `Billing()` | — |
"""

    def mock_exists(path):
        return True

    class MockOpen:
        def __init__(self, path, *args, **kwargs):
            self.path = path

        def __enter__(self):
            if "glossary-map.md" in self.path:
                return mock_open(read_data=map_content).return_value
            elif "glossary-a.md" in self.path:
                return mock_open(read_data=glossary_a_content).return_value
            elif "glossary-b.md" in self.path:
                return mock_open(read_data=glossary_b_content).return_value
            return mock_open(read_data="").return_value

        def __exit__(self, *args):
            pass

    with patch("builtins.open", MockOpen):
        with patch("os.path.exists", mock_exists):
            errors = validate_backlog.validate_glossary("dummy_root")
            assert len(errors) == 0


def test_main_duplicate_id_detection():
    mock_items = [
        {"id": "0-B1", "status": "done"},
        {"id": "0-B1", "status": "done"},
    ]
    with patch("sys.argv", ["validate_backlog.py", "dummy_root"]):
        with patch("validate_backlog.parse_backlog_index", return_value=mock_items):
            with patch("validate_backlog.validate_glossary", return_value=[]):
                with patch("os.path.exists", return_value=True):
                    with patch("os.listdir", return_value=[]):
                        with pytest.raises(SystemExit) as excinfo:
                            with patch(
                                "validate_backlog.parse_detail_status",
                                return_value="done",
                            ):
                                with patch(
                                    "validate_backlog.parse_detail_metadata",
                                    return_value={"validated-by": "test 2026-07-30"},
                                ):
                                    validate_backlog.main()
                        assert excinfo.value.code == 1


def test_main_workflow_step_mismatch():
    import builtins

    mock_items = [
        {"id": "0-B1", "status": "in-progress", "workflow step": "red"},
    ]
    mock_metadata = {"status": "in-progress", "workflow step": "green"}

    original_open = builtins.open

    def custom_open(file, mode="r", *args, **kwargs):
        if "SPEC.md" in str(file):
            return mock_open(read_data="compiled from 0-B1.md").return_value
        if "0-B1.md" in str(file):
            return mock_open(read_data="# 0-B1\n\n## Metadata\n| Field | Value |\n|---|---|\n| ID | 0-B1 |\n| Status | in-progress |\n| Workflow Step | document (pre) |\n").return_value
        return original_open(file, mode, *args, **kwargs)

    with patch("sys.argv", ["validate_backlog.py", "dummy_root"]):
        with patch("validate_backlog.parse_backlog_index", return_value=mock_items):
            with patch("validate_backlog.validate_glossary", return_value=[]):
                with patch("os.path.exists", return_value=True):
                    with patch("os.listdir", return_value=[]):
                        with patch("os.path.getmtime", return_value=100):
                            with patch("builtins.open", custom_open):
                                with patch(
                                    "validate_backlog.parse_detail_metadata",
                                    return_value=mock_metadata,
                                ):
                                    with patch(
                                        "validate_backlog.parse_detail_status",
                                        return_value="in-progress",
                                    ):
                                        with pytest.raises(SystemExit) as excinfo:
                                            validate_backlog.main()
                                        assert excinfo.value.code == 1


# --------------------------------------------------------------------------- #
# Shared git-repo helpers
# --------------------------------------------------------------------------- #


def _git(cwd, *args, check=True):
    return subprocess.run(
        ["git", *args],
        cwd=str(cwd),
        capture_output=True,
        text=True,
        check=check,
    )


def _b_item_md(item_id, status="done", validated_by="test 2026-07-30"):
    """Render a minimal valid B-item detail file body."""
    return (
        f"# {item_id}: Test item\n"
        "\n"
        "## Metadata\n"
        "\n"
        "| Field | Value |\n"
        "|-------|-------|\n"
        f"| ID | {item_id} |\n"
        f"| Status | {status} |\n"
        f"| Validated-by | {validated_by} |\n"
    )


def _init_repo_with_b_items(tmp_path, item_ids):
    """Create a git repo containing a detail file for each id in `item_ids`."""
    _git(tmp_path, "init")
    _git(tmp_path, "config", "user.email", "test@test.local")
    _git(tmp_path, "config", "user.name", "Test")
    _git(tmp_path, "config", "commit.gpgsign", "false")

    items_dir = tmp_path / "docs" / "megaplan" / "backlog-items"
    items_dir.mkdir(parents=True)
    for item_id in item_ids:
        (items_dir / f"{item_id}.md").write_text(_b_item_md(item_id))

    _git(tmp_path, "add", "-A")
    _git(tmp_path, "commit", "-m", "init")
    return tmp_path


def test_empty_backlog_allows_commit(tmp_path, capsys):
    """An empty backlog index table emits a notice but does not fail validate_backlog."""
    repo = tmp_path / "repo"
    repo.mkdir()
    megaplan_dir = repo / "docs" / "megaplan"
    megaplan_dir.mkdir(parents=True)
    backlog = megaplan_dir / "backlog.md"
    backlog.write_text(
        "# Backlog\n\n## Index\n\n"
        "| ID | Title | Status | Owner | Depends on | Detail |\n"
        "|----|-------|--------|-------|------------|--------|\n"
    )
    glossary = megaplan_dir / "glossary.md"
    glossary.write_text(
        "# Glossary\n\n## Terms\n\n| Term | Definition | Canonical example | Common confusions |\n"
        "|------|------------|-------------------|-------------------|\n"
        "| TermA | DefA | — | — |\n"
    )

    with patch("sys.argv", ["validate_backlog.py", str(repo)]):
        try:
            validate_backlog.main()
        except SystemExit as e:
            assert e.code == 0, f"Expected 0 exit code, got {e.code}"


def test_example_project_backlog_valid():
    """Ensure examples/simple-todo-api passes backlog validation cleanly."""
    repo_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    example_dir = os.path.join(repo_root, "examples", "simple-todo-api")
    with patch("sys.argv", ["validate_backlog.py", example_dir]):
        try:
            validate_backlog.main()
        except SystemExit as e:
            assert e.code == 0, f"Expected exit code 0, got {e.code}"


def test_d_b5_declares_a_validated_by_consistent_with_its_status(tmp_path):
    """`D-B5.md` declares the field it introduced, consistently with its status.

    `D-B5.md` originally carried no `Validated-by` row at all, so the field the
    item itself introduced was absent from the item that introduced it. `D-B12`
    declared it. The invariant is that the row exists and agrees with the
    status — empty at `review`, populated at `done` — and that the real file
    validates.

    Renamed and de-pinned on 2026-07-31. The previous version asserted the live
    status was `review`, which broke the moment the operator validated Cycle D.
    A test that pins a status pins a moment; the invariant is the agreement
    between the two fields, and that is what is asserted now.

    The real `D-B5.md` is copied into a throwaway tree rather than validated in
    place: `validate_tree` runs the project's test suite for any `in-progress`
    item, so validating megaplan's own tree from inside megaplan's own suite
    re-enters the suite (see bug `D-B3.B4` in `D-B12`'s Notes).
    """
    import shutil

    sys.path.append(
        os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "scripts"))
    )
    from _mdparse import parse_detail_metadata

    repo_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    real = os.path.join(repo_root, "docs", "megaplan", "backlog-items", "D-B5.md")
    meta = parse_detail_metadata(real)
    status = meta.get("status")
    assert "validated-by" in meta, "D-B5.md declares no Validated-by row"
    validated_by = meta["validated-by"]
    if status == "done":
        assert validated_by not in ("—", "-", ""), (
            "D-B5 is done, so Validated-by must carry the operator's value"
        )
    else:
        assert validated_by in ("—", "-"), (
            f"D-B5 is not done, so Validated-by must be empty: {validated_by!r}"
        )

    megaplan_dir = tmp_path / "docs" / "megaplan"
    (megaplan_dir / "backlog-items").mkdir(parents=True)
    shutil.copy(real, megaplan_dir / "backlog-items" / "D-B5.md")
    (megaplan_dir / "backlog.md").write_text(
        "# Backlog\n\n## Index\n\n"
        "| ID | Title | Status | Owner | Depends on | Detail |\n"
        "|----|-------|--------|-------|------------|--------|\n"
        f"| D-B5 | review status and the Validated-by gate | {status} | — | — | "
        "[D-B5](backlog-items/D-B5.md) |\n"
    )
    (megaplan_dir / "glossary.md").write_text(
        "# Glossary\n\n## Terms\n\n| Term | Definition |\n|---|---|\n"
        "| Validated-by | The operator's signature on a `done` item. |\n"
    )
    assert validate_backlog.validate_tree(str(tmp_path)) == []


# --------------------------------------------------------------------------- #
# D-B5: review status and Validated-by gate
# --------------------------------------------------------------------------- #


def test_done_without_validated_by_is_error(tmp_path):
    """done + empty Validated-by is an error."""
    backlog_dir = tmp_path / "docs" / "megaplan"
    backlog_dir.mkdir(parents=True)
    items_dir = backlog_dir / "backlog-items"
    items_dir.mkdir()

    (backlog_dir / "backlog.md").write_text(
        "# Backlog\n\n## Index\n| ID | Title | Status | Owner | Depends on | Detail |\n"
        "|----|-------|--------|-------|------------|--------|\n"
        "| 0-B1 | x | done | — | — | [0-B1](backlog-items/0-B1.md) |\n"
    )
    (items_dir / "0-B1.md").write_text(
        "# 0-B1\n\n## Metadata\n| Field | Value |\n|---|---|\n"
        "| ID | 0-B1 |\n| Status | done |\n| Workflow Step | complete |\n"
        "| Validated-by | — |\n"
    )
    (backlog_dir / "glossary.md").write_text(
        "# Glossary\n\n## Terms\n\n| Term | Definition |\n|---|---|\n| X | Y |\n"
    )

    with patch("sys.argv", ["validate_backlog.py", str(tmp_path)]):
        with pytest.raises(SystemExit) as exc:
            validate_backlog.main()
        assert exc.value.code == 1


def test_done_with_validated_by_passes(tmp_path):
    """done + populated Validated-by passes."""
    backlog_dir = tmp_path / "docs" / "megaplan"
    backlog_dir.mkdir(parents=True)
    items_dir = backlog_dir / "backlog-items"
    items_dir.mkdir()

    (backlog_dir / "backlog.md").write_text(
        "# Backlog\n\n## Index\n| ID | Title | Status | Owner | Depends on | Detail |\n"
        "|----|-------|--------|-------|------------|--------|\n"
        "| 0-B1 | x | done | — | — | [0-B1](backlog-items/0-B1.md) |\n"
    )
    (items_dir / "0-B1.md").write_text(
        "# 0-B1\n\n## Metadata\n| Field | Value |\n|---|---|\n"
        "| ID | 0-B1 |\n| Status | done |\n| Workflow Step | complete |\n"
        "| Validated-by | lesk 2026-07-30 |\n"
    )
    (backlog_dir / "glossary.md").write_text(
        "# Glossary\n\n## Terms\n\n| Term | Definition |\n|---|---|\n| X | Y |\n"
    )

    with patch("sys.argv", ["validate_backlog.py", str(tmp_path)]):
        try:
            validate_backlog.main()
        except SystemExit as e:
            assert e.code == 0, f"Expected exit code 0, got {e.code}"


def test_review_is_accepted(tmp_path):
    """review is accepted everywhere in-progress is."""
    backlog_dir = tmp_path / "docs" / "megaplan"
    backlog_dir.mkdir(parents=True)
    items_dir = backlog_dir / "backlog-items"
    items_dir.mkdir()

    (backlog_dir / "backlog.md").write_text(
        "# Backlog\n\n## Index\n| ID | Title | Status | Owner | Depends on | Detail |\n"
        "|----|-------|--------|-------|------------|--------|\n"
        "| 0-B1 | x | review | — | — | [0-B1](backlog-items/0-B1.md) |\n"
    )
    (items_dir / "0-B1.md").write_text(
        "# 0-B1\n\n## Metadata\n| Field | Value |\n|---|---|\n"
        "| ID | 0-B1 |\n| Status | review |\n| Workflow Step | complete |\n"
    )
    (backlog_dir / "glossary.md").write_text(
        "# Glossary\n\n## Terms\n\n| Term | Definition |\n|---|---|\n| X | Y |\n"
    )

    with patch("sys.argv", ["validate_backlog.py", str(tmp_path)]):
        try:
            validate_backlog.main()
        except SystemExit as e:
            assert e.code == 0, f"Expected exit code 0, got {e.code}"


def test_retired_statuses_rejected(tmp_path):
    """Retired statuses (ready/blocked/external) are rejected."""
    backlog_dir = tmp_path / "docs" / "megaplan"
    backlog_dir.mkdir(parents=True)
    items_dir = backlog_dir / "backlog-items"
    items_dir.mkdir()
    (backlog_dir / "glossary.md").write_text(
        "# Glossary\n\n## Terms\n\n| Term | Definition |\n|---|---|\n| X | Y |\n"
    )

    for status in ("ready", "blocked", "external"):
        (backlog_dir / "backlog.md").write_text(
            "# Backlog\n\n## Index\n| ID | Title | Status | Owner | Depends on | Detail |\n"
            "|----|-------|--------|-------|------------|--------|\n"
            f"| 0-B1 | x | {status} | — | — | [0-B1](backlog-items/0-B1.md) |\n"
        )
        (items_dir / "0-B1.md").write_text(
            "# 0-B1\n\n## Metadata\n| Field | Value |\n|---|---|\n"
            f"| ID | 0-B1 |\n| Status | {status} |\n| Workflow Step | document (pre) |\n"
        )

        with patch("sys.argv", ["validate_backlog.py", str(tmp_path)]):
            with pytest.raises(SystemExit) as exc:
                validate_backlog.main()
            assert exc.value.code == 1, f"'{status}' should be rejected"


# --------------------------------------------------------------------------- #
# E-B1: `review` satisfies a dependency (D-B5.B3)
# --------------------------------------------------------------------------- #


def _write_dependency_pair(
    backlog_dir, items_dir, dep_id, dep_status, dependent_id, dependent_status
):
    """A two-item tree: `dependent_id` (status, depends on `dep_id`) / `dep_id` (status)."""
    (backlog_dir / "backlog.md").write_text(
        "# Backlog\n\n## Index\n| ID | Title | Status | Owner | Depends on | Detail |\n"
        "|----|-------|--------|-------|------------|--------|\n"
        f"| {dep_id} | dependency | {dep_status} | — | — | [{dep_id}](backlog-items/{dep_id}.md) |\n"
        f"| {dependent_id} | dependent | {dependent_status} | — | {dep_id} | "
        f"[{dependent_id}](backlog-items/{dependent_id}.md) |\n"
    )
    (items_dir / f"{dep_id}.md").write_text(
        f"# {dep_id}\n\n## Metadata\n| Field | Value |\n|---|---|\n"
        f"| ID | {dep_id} |\n| Status | {dep_status} |\n| Workflow Step | complete |\n"
    )
    (items_dir / f"{dependent_id}.md").write_text(
        f"# {dependent_id}\n\n## Metadata\n| Field | Value |\n|---|---|\n"
        f"| ID | {dependent_id} |\n| Status | {dependent_status} |\n"
        "| Workflow Step | complete |\n"
        f"| Depends on | {dep_id} |\n"
    )
    (backlog_dir / "glossary.md").write_text(
        "# Glossary\n\n## Terms\n\n| Term | Definition |\n|---|---|\n| X | Y |\n"
    )


def test_in_progress_item_with_review_dependency_validates(tmp_path):
    """An `in-progress` item whose dependency is `review` validates (D-B5.B3).

    `D-B5` added `review` between `in-progress` and `done` and left the
    satisfied-dependency set as `["done", "superseded"]`, which meant no item
    could be worked on while its dependency awaited operator validation.
    """
    backlog_dir = tmp_path / "docs" / "megaplan"
    backlog_dir.mkdir(parents=True)
    items_dir = backlog_dir / "backlog-items"
    items_dir.mkdir()
    _write_dependency_pair(backlog_dir, items_dir, "0-B1", "review", "0-B2", "in-progress")

    errors = validate_backlog.validate_tree(str(tmp_path))
    assert errors == [], f"expected no errors, got: {errors}"


def test_in_progress_item_with_pending_dependency_still_fails(tmp_path):
    """An `in-progress` item whose dependency is `pending` still fails, naming it.

    The fix widens the satisfied set to `review`/`done`/`superseded`; it must
    not relax the check for a dependency that has not even reached `review`.
    """
    backlog_dir = tmp_path / "docs" / "megaplan"
    backlog_dir.mkdir(parents=True)
    items_dir = backlog_dir / "backlog-items"
    items_dir.mkdir()
    _write_dependency_pair(backlog_dir, items_dir, "0-B1", "pending", "0-B2", "in-progress")

    errors = validate_backlog.validate_tree(str(tmp_path))
    assert any("0-B2" in e and "0-B1" in e for e in errors), (
        f"expected a dependency violation naming 0-B1, got: {errors}"
    )


def test_regression_d_b10_in_progress_with_d_b5_at_review_validates(tmp_path):
    """Regression: the exact `D-B10`/`D-B5` pair from `cycle-e.md`'s "Sequencing"
    reproduction — `D-B10` `in-progress` depending on `D-B5` at `review` — validates.

    Before the fix, `python scripts/validate_backlog.py .` failed on the live
    repo with exactly this pair:

        Dependency violation: Item D-B10 is 'in-progress', but its dependency
        'D-B5' is 'review' (must be 'done' or 'superseded').
    """
    backlog_dir = tmp_path / "docs" / "megaplan"
    backlog_dir.mkdir(parents=True)
    items_dir = backlog_dir / "backlog-items"
    items_dir.mkdir()
    _write_dependency_pair(backlog_dir, items_dir, "D-B5", "review", "D-B10", "in-progress")

    errors = validate_backlog.validate_tree(str(tmp_path))
    assert errors == [], f"expected no errors, got: {errors}"


# --------------------------------------------------------------------------- #
# E-B13: the other two dependency checks
# --------------------------------------------------------------------------- #


def _write_cross_cycle_pair(
    backlog_dir, items_dir, earlier_id, earlier_status, later_id, later_status
):
    """Two items in different cycles with no `Depends on` between them — this
    isolates the cycle-gating check (`validate_tree`'s own bookkeeping of
    cycle -> statuses) from the per-item dependency check `_write_dependency_pair`
    exercises above.
    """
    (backlog_dir / "backlog.md").write_text(
        "# Backlog\n\n## Index\n| ID | Title | Status | Owner | Depends on | Detail |\n"
        "|----|-------|--------|-------|------------|--------|\n"
        f"| {earlier_id} | earlier | {earlier_status} | — | — | "
        f"[{earlier_id}](backlog-items/{earlier_id}.md) |\n"
        f"| {later_id} | later | {later_status} | — | — | "
        f"[{later_id}](backlog-items/{later_id}.md) |\n"
    )
    (items_dir / f"{earlier_id}.md").write_text(
        f"# {earlier_id}\n\n## Metadata\n| Field | Value |\n|---|---|\n"
        f"| ID | {earlier_id} |\n| Status | {earlier_status} |\n| Workflow Step | complete |\n"
    )
    (items_dir / f"{later_id}.md").write_text(
        f"# {later_id}\n\n## Metadata\n| Field | Value |\n|---|---|\n"
        f"| ID | {later_id} |\n| Status | {later_status} |\n| Workflow Step | complete |\n"
    )
    (backlog_dir / "glossary.md").write_text(
        "# Glossary\n\n## Terms\n\n| Term | Definition |\n|---|---|\n| X | Y |\n"
    )


def test_later_cycle_item_may_go_in_progress_while_earlier_cycle_at_review(tmp_path):
    """A later-cycle item may go `in-progress` while an earlier cycle's items
    sit at `review` (`scripts/validate_backlog.py:677`) — the identical
    review-satisfies-a-dependency rule `E-B1` established, one level up.
    """
    backlog_dir = tmp_path / "docs" / "megaplan"
    backlog_dir.mkdir(parents=True)
    items_dir = backlog_dir / "backlog-items"
    items_dir.mkdir()
    _write_cross_cycle_pair(backlog_dir, items_dir, "D-B1", "review", "E-B1", "in-progress")

    errors = validate_backlog.validate_tree(str(tmp_path))
    assert errors == [], f"expected no errors, got: {errors}"


def test_later_cycle_item_still_blocked_by_earlier_pending_or_in_progress(tmp_path):
    """A later-cycle item is still blocked while an earlier cycle has
    `pending` or `in-progress` items — the fix must not relax gating for a
    cycle that has not even reached `review`.
    """
    for earlier_status in ("pending", "in-progress"):
        root = tmp_path / f"tree_{earlier_status.replace('-', '_')}"
        backlog_dir = root / "docs" / "megaplan"
        backlog_dir.mkdir(parents=True)
        items_dir = backlog_dir / "backlog-items"
        items_dir.mkdir()
        _write_cross_cycle_pair(
            backlog_dir, items_dir, "D-B1", earlier_status, "E-B1", "in-progress"
        )

        errors = validate_backlog.validate_tree(str(root))
        assert any(
            "Cycle gating" in e and "D-B1" in e and "E-B1" in e for e in errors
        ), (
            f"expected a cycle gating violation naming D-B1 and E-B1 for earlier "
            f"status '{earlier_status}', got: {errors}"
        )


def _write_next_backlog(tmp_path, rows):
    """A bare `backlog.md` index with the given `(id, title, status, depends_on)`
    rows, in table order. `cmd_next` only reads the index, not detail files.
    """
    backlog_dir = tmp_path / "docs" / "megaplan"
    backlog_dir.mkdir(parents=True, exist_ok=True)
    lines = [
        "# Backlog\n\n## Index\n",
        "| ID | Title | Status | Owner | Depends on | Detail |\n",
        "|----|-------|--------|-------|------------|--------|\n",
    ]
    for item_id, title, status, dep in rows:
        lines.append(
            f"| {item_id} | {title} | {status} | — | {dep} | "
            f"[{item_id}](backlog-items/{item_id}.md) |\n"
        )
    (backlog_dir / "backlog.md").write_text("".join(lines))


def test_cmd_next_declines_an_item_with_an_in_progress_dependency(tmp_path, capsys):
    """`cmd_next` reads the `depends on` key (space, matching the parser) —
    an item whose dependency is still `in-progress` is not offered; the
    dependency-free item listed second is offered instead.
    """
    _write_next_backlog(
        tmp_path,
        [
            ("0-B2", "dependent", "pending", "0-B1"),
            ("0-B1", "dependency", "in-progress", "—"),
        ],
    )
    validate_backlog.cmd_next(str(tmp_path))
    out = capsys.readouterr().out
    assert "ID: 0-B1" in out, f"expected 0-B1 offered instead of 0-B2: {out}"
    assert "ID: 0-B2" not in out, f"unmet dependency should not be offered: {out}"


def test_cmd_next_treats_review_dependency_as_met(tmp_path, capsys):
    """A `review` dependency is treated as met, matching `E-B1`'s rule."""
    _write_next_backlog(
        tmp_path,
        [
            ("0-B3", "dependent", "pending", "0-B4"),
            ("0-B4", "dependency", "review", "—"),
        ],
    )
    validate_backlog.cmd_next(str(tmp_path))
    out = capsys.readouterr().out
    assert "ID: 0-B3" in out, f"review dependency should be treated as met: {out}"


def test_regression_cmd_next_pending_dependency_is_not_offered(tmp_path, capsys):
    """Regression: an item whose dependency is `pending` is not offered by
    `cmd_next`.

    This must fail against the current code: `cmd_next`
    (`scripts/validate_backlog.py:796`) reads
    `item.get("depends_on", "")` (underscore), but the parser
    (`parse_backlog_index`, `scripts/validate_backlog.py:63`) emits the key
    `"depends on"` (space, lower-cased table header) — see the same key used
    correctly at `scripts/validate_backlog.py:552`. `deps` is therefore
    always `[]` and `deps_met` always `True`, so `0-B2` is wrongly offered
    first even though its dependency `0-B1` is still `pending`.
    """
    _write_next_backlog(
        tmp_path,
        [
            ("0-B2", "dependent", "pending", "0-B1"),
            ("0-B1", "dependency", "pending", "—"),
        ],
    )
    validate_backlog.cmd_next(str(tmp_path))
    out = capsys.readouterr().out
    assert "ID: 0-B1" in out, f"expected 0-B1 offered instead of 0-B2: {out}"
    assert "ID: 0-B2" not in out, f"pending dependency should not be offered: {out}"


# --------------------------------------------------------------------------- #
# D-B7: the wiki subsystem is extracted from core
# --------------------------------------------------------------------------- #


def test_item_without_wiki_impact_validates(tmp_path, capsys):
    """An item with no `Wiki-Impact` field validates, and no wiki advisory is emitted.

    `Wiki-Impact` is retired: `validate_backlog` neither reads it nor derives
    advisories from it, so the waiver/freshness advisory helpers are gone.
    """
    backlog_dir = tmp_path / "docs" / "megaplan"
    backlog_dir.mkdir(parents=True)
    items_dir = backlog_dir / "backlog-items"
    items_dir.mkdir()

    (backlog_dir / "backlog.md").write_text(
        "# Backlog\n\n## Index\n| ID | Title | Status | Owner | Depends on | Detail |\n"
        "|----|-------|--------|-------|------------|--------|\n"
        "| 0-B1 | x | review | — | — | [0-B1](backlog-items/0-B1.md) |\n"
    )
    (items_dir / "0-B1.md").write_text(
        "# 0-B1\n\n## Metadata\n| Field | Value |\n|---|---|\n"
        "| ID | 0-B1 |\n| Status | review |\n| Workflow Step | complete |\n"
    )
    (backlog_dir / "glossary.md").write_text(
        "# Glossary\n\n## Terms\n\n| Term | Definition |\n|---|---|\n| X | Y |\n"
    )

    with patch("sys.argv", ["validate_backlog.py", str(tmp_path)]):
        try:
            validate_backlog.main()
            rc = 0
        except SystemExit as e:
            rc = e.code
    assert rc == 0, "an item with no Wiki-Impact field must validate"

    captured = capsys.readouterr()
    combined = (captured.out + captured.err).lower()
    assert "wiki" not in combined, f"wiki advisory leaked into output: {combined}"
    assert not hasattr(validate_backlog, "waiver_advisory"), (
        "waiver_advisory() must be removed from validate_backlog"
    )
    assert not hasattr(validate_backlog, "freshness_advisory"), (
        "freshness_advisory() must be removed from validate_backlog"
    )


# --------------------------------------------------------------------------- #
# D-B11: validate every docs/megaplan/ tree in the repo
# --------------------------------------------------------------------------- #


REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))

_VALID_BACKLOG = (
    "# Backlog\n\n## Index\n| ID | Title | Status | Owner | Depends on | Detail |\n"
    "|----|-------|--------|-------|------------|--------|\n"
    "| 0-B1 | x | review | — | — | [0-B1](backlog-items/0-B1.md) |\n"
)
_VALID_ITEM = (
    "# 0-B1\n\n## Metadata\n| Field | Value |\n|---|---|\n"
    "| ID | 0-B1 |\n| Status | review |\n| Workflow Step | complete |\n"
)
_VALID_GLOSSARY = (
    "# Glossary\n\n## Terms\n\n| Term | Definition |\n|---|---|\n| X | Y |\n"
)


def _make_tree(root, *, orphan=False):
    """Write a minimal valid megaplan tree at `root`; add an orphan if asked."""
    mp = root / "docs" / "megaplan"
    items = mp / "backlog-items"
    items.mkdir(parents=True)
    (mp / "backlog.md").write_text(_VALID_BACKLOG)
    (mp / "glossary.md").write_text(_VALID_GLOSSARY)
    (items / "0-B1.md").write_text(_VALID_ITEM)
    if orphan:
        (items / "A-B7.md").write_text(_VALID_ITEM.replace("0-B1", "A-B7"))
    return root


def _run_all(root, capsys):
    with patch("sys.argv", ["validate_backlog.py", "--all", str(root)]):
        try:
            validate_backlog.main()
            rc = 0
        except SystemExit as e:
            rc = e.code
    captured = capsys.readouterr()
    return rc, captured.out + captured.err


def test_all_finds_and_validates_a_nested_tree(tmp_path, capsys):
    """--all discovers a nested tree under examples/ as well as the root tree."""
    _make_tree(tmp_path)
    nested = tmp_path / "examples" / "todo"
    nested.mkdir(parents=True)
    _make_tree(nested)

    trees = validate_backlog.discover_backlog_trees(str(tmp_path))
    assert os.path.realpath(str(tmp_path)) in trees
    assert os.path.realpath(str(nested)) in trees

    rc, output = _run_all(tmp_path, capsys)
    assert rc == 0, output
    assert "2 tree" in output, output


def test_all_reports_nested_failure_with_the_tree_path(tmp_path, capsys):
    """A failure in a nested tree exits non-zero and names the tree path."""
    _make_tree(tmp_path)
    nested = tmp_path / "examples" / "broken"
    nested.mkdir(parents=True)
    _make_tree(nested, orphan=True)

    rc, output = _run_all(tmp_path, capsys)
    assert rc == 1, output
    assert "examples/broken" in output, output
    assert "Orphaned B-item" in output, output


def test_all_skips_git_node_modules_and_venvs(tmp_path):
    """--all does not descend into .git, node_modules or .venv."""
    _make_tree(tmp_path)
    for junk in (".git", "node_modules", ".venv"):
        _make_tree(tmp_path / junk / "vendored")

    trees = validate_backlog.discover_backlog_trees(str(tmp_path))
    assert trees == [os.path.realpath(str(tmp_path))], trees


def test_single_path_invocation_output_is_unchanged(tmp_path, capsys):
    """Without --all the output is byte-identical to the pre-change behaviour."""
    _make_tree(tmp_path)
    with patch("sys.argv", ["validate_backlog.py", str(tmp_path)]):
        try:
            validate_backlog.main()
            rc = 0
        except SystemExit as e:
            rc = e.code
    captured = capsys.readouterr()
    assert rc == 0
    assert captured.out == "Backlog validation passed successfully.\n"
    assert captured.err == ""


def test_regression_example_project_at_6d3e879_is_rejected_by_all(tmp_path, capsys):
    """The example project as it shipped at 6d3e879 (5 orphans) is rejected.

    Proves the pre-commit hook would have blocked the broken example project.
    """
    _make_tree(tmp_path)
    nested = tmp_path / "examples" / "simple-todo-api"
    listing = subprocess.run(
        ["git", "ls-tree", "-r", "--name-only", "6d3e879",
         "--", "examples/simple-todo-api/docs/megaplan"],
        cwd=REPO_ROOT, capture_output=True, text=True, check=True,
    ).stdout.split()
    assert listing, "could not read the example project at 6d3e879"
    for path in listing:
        rel = path.split("examples/simple-todo-api/", 1)[1]
        dest = nested / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(
            subprocess.run(
                ["git", "show", f"6d3e879:{path}"],
                cwd=REPO_ROOT, capture_output=True, check=True,
            ).stdout
        )

    rc, output = _run_all(tmp_path, capsys)
    assert rc == 1, output
    assert "examples/simple-todo-api" in output, output
    orphans = [
        item for item in ("0-B2", "0-B3", "A-B1", "A-B2", "A-B3")
        if f"'{item}.md'" in output
    ]
    assert len(orphans) == 5, f"expected 5 orphans, saw {orphans}\n{output}"


# --------------------------------------------------------------------------- #
# D-B6.B1: glossary-map paths containing `_` must resolve
# --------------------------------------------------------------------------- #


def test_glossary_map_path_with_underscore_resolves(tmp_path):
    """A `glossary-map.md` row naming `glossary_billing.md` must not be mangled."""
    mp = tmp_path / "docs" / "megaplan"
    mp.mkdir(parents=True)
    (mp / "glossary-map.md").write_text(
        "# Glossary map\n\n| Domain | File |\n|---|---|\n"
        "| Billing | `docs/megaplan/glossary_billing.md` |\n"
    )
    (mp / "glossary_billing.md").write_text(
        "# Glossary\n\n## Terms\n\n| Term | Definition |\n|---|---|\n| Invoice | A bill |\n"
    )

    errors = validate_backlog.validate_glossary(str(tmp_path))
    assert not any("not found" in e for e in errors), errors


def test_validate_tree_on_in_progress_item_runs_no_subprocess(tmp_path):
    """E-B8: validate_tree checks record only; in-progress item runs no subprocess."""
    backlog_dir = tmp_path / "docs" / "megaplan"
    backlog_dir.mkdir(parents=True)
    items_dir = backlog_dir / "backlog-items"
    items_dir.mkdir()

    (backlog_dir / "backlog.md").write_text(
        "# Backlog\n\n## Index\n| ID | Title | Status | Owner | Depends on | Detail |\n"
        "|----|-------|--------|-------|------------|--------|\n"
        "| 0-B1 | x | in-progress | — | — | [0-B1](backlog-items/0-B1.md) |\n"
    )
    (items_dir / "0-B1.md").write_text(
        "# 0-B1\n\n## Metadata\n| Field | Value |\n|---|---|\n"
        "| ID | 0-B1 |\n| Status | in-progress |\n| Workflow Step | red |\n"
    )
    (backlog_dir / "glossary.md").write_text(
        "# Glossary\n\n## Terms\n\n| Term | Definition |\n|---|---|\n| X | Y |\n"
    )

    with patch("subprocess.run") as mock_sub:
        errors = validate_backlog.validate_tree(str(tmp_path))
        assert errors == []
        mock_sub.assert_not_called()


def test_validating_own_repo_does_not_recurse(tmp_path):
    """E-B8: Validating own repo with in-progress item completes pure record check without recursion."""
    backlog_dir = tmp_path / "docs" / "megaplan"
    backlog_dir.mkdir(parents=True)
    items_dir = backlog_dir / "backlog-items"
    items_dir.mkdir()

    (backlog_dir / "backlog.md").write_text(
        "# Backlog\n\n## Index\n| ID | Title | Status | Owner | Depends on | Detail |\n"
        "|----|-------|--------|-------|------------|--------|\n"
        "| 0-B1 | x | in-progress | — | — | [0-B1](backlog-items/0-B1.md) |\n"
    )
    (items_dir / "0-B1.md").write_text(
        "# 0-B1\n\n## Metadata\n| Field | Value |\n|---|---|\n"
        "| ID | 0-B1 |\n| Status | in-progress |\n| Workflow Step | red |\n"
    )
    (backlog_dir / "glossary.md").write_text(
        "# Glossary\n\n## Terms\n\n| Term | Definition |\n|---|---|\n| X | Y |\n"
    )

    with patch("subprocess.run") as mock_sub:
        errors = validate_backlog.validate_tree(str(tmp_path))
        assert errors == []
        mock_sub.assert_not_called()
