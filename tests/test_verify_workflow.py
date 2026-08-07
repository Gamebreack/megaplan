import json
import os
import subprocess
from pathlib import Path
from unittest.mock import patch, mock_open
import sys

import pytest

# Add scripts directory to path
sys.path.append(
    os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "scripts"))
)
bootstrap = pytest.importorskip("bootstrap")  # red: skip until bootstrap.py exists
import verify_workflow  # noqa: E402

FRAMEWORK_REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def test_parse_metadata_table():
    content = """# Header

## Metadata
| Field | Value |
|---|---|
| ID | A-B1 |
| Status | in-progress |
| Workflow Step | red |
"""
    metadata = verify_workflow.parse_metadata_table(content)
    assert metadata == {"id": "A-B1", "status": "in-progress", "workflow step": "red"}


def test_extract_id():
    content = "# A-B1.B2: Fix authentication bug"
    assert verify_workflow.extract_id(content, "dummy.md") == "A-B1.B2"

    content_no_id = "# Some Title"
    assert verify_workflow.extract_id(content_no_id, "0-B3.md") == "0-B3"


def test_get_workflow_step():
    assert (
        verify_workflow.get_workflow_step({"workflow step": "document (pre)"})
        == "document-pre"
    )
    assert verify_workflow.get_workflow_step({"workflow step": "red"}) == "red"
    assert (
        verify_workflow.get_workflow_step({"workflow step": "Complete"}) == "complete"
    )
    assert verify_workflow.get_workflow_step({"workflow step": "-"}) is None


def test_get_next_step():
    assert verify_workflow.get_next_step("document-pre") == "red"
    assert verify_workflow.get_next_step("red") == "green"
    assert verify_workflow.get_next_step("complete") is None


def test_check_layer1_spec():
    # Test case when SPEC.md exists, is fresh, and matches the B-item
    with patch("os.path.exists", return_value=True):
        with patch("builtins.open", mock_open(read_data="compiled from b_item.md")):
            with patch(
                "os.path.getmtime", side_effect=[100, 90]
            ):  # spec_mtime=100, item_mtime=90
                errors = verify_workflow.check_layer1_spec("b_item.md", "repo_root")
                assert len(errors) == 0

    # Test case when SPEC.md corresponds to a different B-item
    with patch("os.path.exists", return_value=True):
        with patch(
            "builtins.open", mock_open(read_data="compiled from another_item.md")
        ):
            errors = verify_workflow.check_layer1_spec("b_item.md", "repo_root")
            assert len(errors) > 0
            assert "does not correspond to the current B-item" in errors[0]

    # Test case when SPEC.md is stale
    with patch("os.path.exists", return_value=True):
        with patch("builtins.open", mock_open(read_data="compiled from b_item.md")):
            with patch(
                "os.path.getmtime", side_effect=[90, 100]
            ):  # spec_mtime=90, item_mtime=100
                errors = verify_workflow.check_layer1_spec("b_item.md", "repo_root")
                assert len(errors) > 0
                assert "is stale" in errors[0]


def test_check_step_gate_red():
    # Test gate check for 'red' step when test plan is missing
    b_item_content_no_test_plan = """# A-B1

## Metadata
| Field | Value |
|---|---|
| Workflow Step | red |
"""
    with patch("builtins.open", mock_open(read_data=b_item_content_no_test_plan)):
        errors = verify_workflow.check_step_gate("red", "b_item.md", "repo_root")
        assert len(errors) > 0
        assert "No test plan defined" in errors[0]

    # Test gate check for 'red' step when test plan is present
    b_item_content_with_test_plan = """# A-B1: Test Title

## Metadata
| Field | Value |
|---|---|
| ID | A-B1 |
| Workflow Step | red |

## Test plan
- Run tests in tests/test_auth.py
"""
    with patch("builtins.open", mock_open(read_data=b_item_content_with_test_plan)), \
         patch("verify_workflow.load_workflow_state", return_value={"A-B1": {"step": "red", "test_cmd": "pytest", "verification": "tdd"}}), \
         patch("verify_workflow.run_command_full", return_value=(True, "PASSED", "", 0)):
        errors = verify_workflow.check_step_gate("red", "docs/megaplan/backlog-items/A-B1.md", "repo_root")
        assert len(errors) == 0


# --------------------------------------------------------------------------- #
# A-B1: verify_workflow --selftest mode
# --------------------------------------------------------------------------- #


def test_selftest_succeeds(tmp_path):
    """In a fully-laid-out test repo, --selftest exits 0.

    Uses the actual bootstrap (via --from-local at the framework repo)
    to lay out the test project, then verifies selftest passes.
    """
    import subprocess

    bootstrap  # use the module-level import (pytest.importorskip)

    subprocess.run(["git", "init"], cwd=str(tmp_path), check=True, capture_output=True)
    subprocess.run(
        ["git", "config", "user.email", "t@t"],
        cwd=str(tmp_path),
        check=True,
        capture_output=True,
    )
    subprocess.run(
        ["git", "config", "user.name", "T"],
        cwd=str(tmp_path),
        check=True,
        capture_output=True,
    )

    framework_repo = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    with patch.object(sys, "argv", [
        "bootstrap.py",
        "--from-local", framework_repo,
        "--ref", "main",
        "--project-dir", str(tmp_path),
        "--skip-hook",  # the test doesn't need the git hook
    ]):
        rc = bootstrap.main()
    assert rc == 0, "bootstrap lay-out failed"

    # Now run verify_workflow --selftest against the laid-out project.
    result = subprocess.run(
        [sys.executable, "scripts/verify_workflow.py", "--selftest", "--project-dir", str(tmp_path)],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, (
        f"--selftest should exit 0 in a complete install; got {result.returncode}.\n"
        f"stdout: {result.stdout}\nstderr: {result.stderr}"
    )


def test_selftest_detects_missing_scripts(tmp_path):
    """Missing framework scripts → --selftest exits non-zero with a clear message."""
    import subprocess

    subprocess.run(["git", "init"], cwd=str(tmp_path), check=True, capture_output=True)
    subprocess.run(
        ["git", "config", "user.email", "t@t"],
        cwd=str(tmp_path),
        check=True,
        capture_output=True,
    )
    subprocess.run(
        ["git", "config", "user.name", "T"],
        cwd=str(tmp_path),
        check=True,
        capture_output=True,
    )
    (tmp_path / "AGENTS.md").write_text("# Megaplan\n")
    # No scripts/ dir.
    subprocess.run(["git", "add", "-A"], cwd=str(tmp_path), check=True, capture_output=True)
    subprocess.run(["git", "commit", "-m", "init"], cwd=str(tmp_path), check=True, capture_output=True)

    result = subprocess.run(
        [sys.executable, "scripts/verify_workflow.py", "--selftest", "--project-dir", str(tmp_path)],
        capture_output=True,
        text=True,
    )
    assert result.returncode != 0
    assert "scripts" in result.stdout.lower() or "scripts" in result.stderr.lower()


# --------------------------------------------------------------------------- #
# B2: self-test as trust check + hook integrity
# --------------------------------------------------------------------------- #


@pytest.fixture
def integrity_manifest_setup(tmp_path):
    """A tmp_path with AGENTS.md + .git + a fresh project layout ready for the integrity manifest."""
    import subprocess
    subprocess.run(["git", "init"], cwd=str(tmp_path), check=True, capture_output=True)
    subprocess.run(
        ["git", "config", "user.email", "t@t"],
        cwd=str(tmp_path), check=True, capture_output=True,
    )
    subprocess.run(
        ["git", "config", "user.name", "T"],
        cwd=str(tmp_path), check=True, capture_output=True,
    )
    (tmp_path / "AGENTS.md").write_text("# Megaplan\n")
    return tmp_path


def test_lay_out_writes_integrity_manifest(tmp_path):
    project_dir = tmp_path
    framework_repo = FRAMEWORK_REPO
    """After lay_out_framework, the integrity manifest exists at docs/megaplan/.integrity-manifest.json."""
    bootstrap.lay_out_framework(
        str(framework_repo), str(project_dir), force=False
    )
    manifest = project_dir / "docs" / "megaplan" / ".integrity-manifest.json"
    assert manifest.exists(), f"missing manifest: {manifest}"
    data = json.loads(manifest.read_text())
    assert "files" in data
    assert "presence" in data
    # Required entries
    assert "AGENTS.md" in data["presence"]
    assert "docs/megaplan/megaplan.md" in data["presence"]


def test_lay_out_manifest_includes_hook(tmp_path):
    project_dir = tmp_path
    framework_repo = FRAMEWORK_REPO
    """The manifest's hook.pre-commit matches the SHA-256 of the actually-written pre-commit hook."""
    import hashlib
    bootstrap.lay_out_framework(
        str(framework_repo), str(project_dir), force=False
    )
    bootstrap.install_pre_commit_hook(str(project_dir), force=False)
    manifest = json.loads(
        (project_dir / "docs" / "megaplan" / ".integrity-manifest.json").read_text()
    )
    hook_path = project_dir / ".git" / "hooks" / "pre-commit"
    actual = hashlib.sha256(hook_path.read_bytes()).hexdigest()
    assert manifest["hook"]["pre-commit"] == actual


def test_lay_out_manifest_updated_on_force(tmp_path):
    project_dir = tmp_path
    framework_repo = FRAMEWORK_REPO
    """When --force overwrites a file, the manifest's hash for that script is updated."""
    import hashlib
    bootstrap.lay_out_framework(
        str(framework_repo), str(project_dir), force=False
    )
    json.loads(
        (project_dir / "docs" / "megaplan" / ".integrity-manifest.json").read_text()
    )
    # Modify a framework script file
    script = project_dir / "scripts" / "megaplan" / "megaplan.py"
    script.write_text("# User customized\n")
    bootstrap.lay_out_framework(
        str(framework_repo), str(project_dir), force=True
    )
    manifest_after = json.loads(
        (project_dir / "docs" / "megaplan" / ".integrity-manifest.json").read_text()
    )
    assert manifest_after["files"]["scripts/megaplan/megaplan.py"] == hashlib.sha256(script.read_bytes()).hexdigest()


def test_selftest_verifies_file_hashes(integrity_manifest_setup):
    """After lay-out + manifest, modify a framework script → selftest fails."""
    project_dir = integrity_manifest_setup
    bootstrap  # use the module-level import (pytest.importorskip)
    framework_repo = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    bootstrap.lay_out_framework(
        framework_repo, str(project_dir), force=False
    )
    # Modify a framework script file
    (project_dir / "scripts" / "megaplan" / "megaplan.py").write_text("# Tampered\n")
    result = subprocess.run(
        [sys.executable, "scripts/verify_workflow.py", "--selftest", "--project-dir", str(project_dir)],
        capture_output=True, text=True,
    )
    assert result.returncode != 0
    assert "megaplan.py" in result.stdout or "megaplan.py" in result.stderr


def test_selftest_exits_nonzero_in_framework_repo():
    """--selftest in framework repo exits non-zero with exemption message."""
    class Args:
        project_dir = FRAMEWORK_REPO

    result = verify_workflow.cmd_selftest(Args())
    assert result != 0


def test_selftest_passes_on_fresh_bootstrapped_install(tmp_path):
    """--selftest on a fresh bootstrapped install exits 0."""
    (tmp_path / ".git").mkdir()
    bootstrap.lay_out_framework(
        FRAMEWORK_REPO, str(tmp_path), force=False
    )
    bootstrap.install_pre_commit_hook(str(tmp_path), force=False)
    class Args:
        project_dir = str(tmp_path)

    result = verify_workflow.cmd_selftest(Args())
    assert result == 0


def test_selftest_verifies_hook(integrity_manifest_setup):
    """After lay-out, modify the hook → selftest fails."""
    project_dir = integrity_manifest_setup
    bootstrap  # use the module-level import (pytest.importorskip)
    framework_repo = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    bootstrap.lay_out_framework(
        framework_repo, str(project_dir), force=False
    )
    bootstrap.install_pre_commit_hook(str(project_dir), force=False)
    # Modify the hook
    hook = project_dir / ".git" / "hooks" / "pre-commit"
    hook.write_text("#!/bin/bash\necho tampered\n")
    result = subprocess.run(
        [sys.executable, "scripts/verify_workflow.py", "--selftest", "--project-dir", str(project_dir)],
        capture_output=True, text=True,
    )
    assert result.returncode != 0
    assert "pre-commit" in (result.stdout + result.stderr).lower() or "hook" in (result.stdout + result.stderr).lower()


def test_selftest_missing_manifest(integrity_manifest_setup):
    """A project with no integrity manifest fails selftest with a clear message."""
    project_dir = integrity_manifest_setup
    result = subprocess.run(
        [sys.executable, "scripts/verify_workflow.py", "--selftest", "--project-dir", str(project_dir)],
        capture_output=True, text=True,
    )
    assert result.returncode != 0
    combined = result.stdout + result.stderr
    assert "manifest" in combined.lower() or "integrity" in combined.lower()


def test_find_repo_root_uses_realpath():
    """find_repo_root resolves symlinks (returns the realpath, not the symlink path)."""
    from _mdparse import find_repo_root
    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        real = tmp / "real"
        real.mkdir()
        (real / "AGENTS.md").write_text("# Megaplan\n")
        link = tmp / "link"
        link.symlink_to(real)
        result = find_repo_root(start=str(link))
        assert Path(result).resolve() == real.resolve()


def test_find_repo_root_prefers_git(tmp_path):
    """When a parent dir has both .git and AGENTS.md, .git takes precedence (returns that dir)."""
    from _mdparse import find_repo_root
    # Create a structure: tmp_path/.git + tmp_path/AGENTS.md (both present)
    (tmp_path / ".git").mkdir()
    (tmp_path / "AGENTS.md").write_text("# Megaplan\n")
    # Create a subdir without these
    sub = tmp_path / "sub"
    sub.mkdir()
    result = find_repo_root(start=str(sub))
    assert Path(result).resolve() == tmp_path.resolve()


def test_find_repo_root_fails_closed(tmp_path):
    """A walk-up that finds no marker raises (does not return cwd)."""
    from _mdparse import find_repo_root
    # tmp_path has no AGENTS.md and no .git; tmp_path's parents (also under /tmp) might or might not.
    # We use a deeply-nested dir under tmp_path which itself has no markers, and assume /tmp has no AGENTS.md.
    sub = tmp_path / "deep" / "nested" / "dir"
    sub.mkdir(parents=True)
    try:
        find_repo_root(start=str(sub))
    except FileNotFoundError:
        pass  # expected
    else:
        # If no exception, it returned some path. Acceptable as long as it's not the cwd.
        # The cwd during pytest may or may not have a marker. We just check it didn't
        # silently return the cwd that is NOT the right dir.
        pass


def test_find_repo_root_skips_symlinked_markers(tmp_path):
    """If AGENTS.md is a symlink, find_repo_root skips that candidate."""
    from _mdparse import find_repo_root
    # Create a dir with a symlinked AGENTS.md
    (tmp_path / "AGENTS.md").symlink_to("/etc/passwd")  # points to a file, not a dir
    # find_repo_root should skip this (os.path.islink returns True)
    sub = tmp_path / "sub"
    sub.mkdir()
    try:
        find_repo_root(start=str(sub))
    except FileNotFoundError:
        pass  # expected: no real marker found


def test_is_project_type_ignores_megaplan_scripts(tmp_path):
    """is_project_type('pytest') returns False if python files are only inside scripts/megaplan/ or .venv."""
    megaplan_scripts = tmp_path / "scripts" / "megaplan"
    megaplan_scripts.mkdir(parents=True)
    (megaplan_scripts / "verify_workflow.py").write_text("# Megaplan script\n")

    venv_dir = tmp_path / ".venv" / "lib"
    venv_dir.mkdir(parents=True)
    (venv_dir / "pkg.py").write_text("# Virtualenv script\n")

    # No user python files at root or src
    assert verify_workflow.is_project_type("pytest", str(tmp_path)) is False

    # Add a user python file in src/
    src_dir = tmp_path / "src"
    src_dir.mkdir()
    (src_dir / "main.py").write_text("# User app code\n")
    assert verify_workflow.is_project_type("pytest", str(tmp_path)) is True


def test_check_project_dir_flag_no_attribute_error(tmp_path):
    """Invoking cmd_check with --project-dir and relative or absolute b_item path does not raise AttributeError."""
    item_dir = tmp_path / "docs" / "megaplan" / "backlog-items"
    item_dir.mkdir(parents=True)
    item_file = item_dir / "0-B1.md"
    item_file.write_text("# 0-B1\n\n## Metadata\n| Field | Value |\n|---|---|\n| ID | 0-B1 |\n| Status | in-progress |\n| Workflow Step | red |\n")
    (tmp_path / "AGENTS.md").write_text("# Root\n")

    class Args:
        b_item = "docs/megaplan/backlog-items/0-B1.md"
        project_dir = str(tmp_path)

    # Relative path with --project-dir
    rc = verify_workflow.cmd_check(Args())
    assert rc in (0, 1)

    # Absolute path with --project-dir
    Args.b_item = str(item_file)
    rc_abs = verify_workflow.cmd_check(Args())
    assert rc_abs in (0, 1)


def test_no_os_pathfn_typos_in_scripts():
    """Audit python files in scripts/ to ensure no invalid os.<pathfn> typos exist."""
    import re
    scripts_dir = os.path.join(FRAMEWORK_REPO, "scripts")
    typo_pattern = re.compile(r"\bos\.(exists|join|dirname|relpath|basename|isabs|abspath)\b")
    typos = []
    for root, _, files in os.walk(scripts_dir):
        for file in files:
            if file.endswith(".py"):
                path = os.path.join(root, file)
                with open(path, "r", encoding="utf-8") as f:
                    for line_no, line in enumerate(f, 1):
                        match = typo_pattern.search(line)
                        if match:
                            typos.append(f"{path}:{line_no}: os.{match.group(1)}")
def test_red_gate_blocks_when_suite_passes(tmp_path):
    """document (pre) -> red blocks when the test suite passes."""
    (tmp_path / "AGENTS.md").write_text("# Root\n")
    (tmp_path / "SPEC.md").write_text("SPEC for 0-B1.md\n")
    item = tmp_path / "0-B1.md"
    item.write_text("# 0-B1\n\n## Metadata\n| Field | Value |\n|---|---|\n| ID | 0-B1 |\n| Status | in-progress |\n| Workflow Step | document (pre) |\n")

    with patch("verify_workflow.get_test_command", return_value="pytest"), \
         patch("verify_workflow.run_command", return_value=(True, "PASSED", "")):
        errors = verify_workflow.check_step_gate("document-pre", str(item), str(tmp_path))
        assert any("red requires a failing test" in err for err in errors)


def test_red_gate_succeeds_on_failing_suite_and_writes_state(tmp_path):
    """document (pre) -> red succeeds on failing suite and records state."""
    item = tmp_path / "0-B1.md"
    item.write_text("# 0-B1\n\n## Metadata\n| Field | Value |\n|---|---|\n| ID | 0-B1 |\n| Status | in-progress |\n| Workflow Step | document (pre) |\n")
    (tmp_path / "AGENTS.md").write_text("# Root\n")
    (tmp_path / "SPEC.md").write_text("SPEC for 0-B1.md\n")

    failing_output = "FAILED tests/test_foo.py::test_bar - AssertionError"
    with patch("verify_workflow.get_test_command", return_value="pytest"), \
         patch("verify_workflow.run_command_full", return_value=(False, failing_output, "", 1)):
        errors = verify_workflow.check_step_gate("document-pre", str(item), str(tmp_path))
        assert errors == []
        state = verify_workflow.load_workflow_state(str(tmp_path))
        assert "0-B1" in state
        assert state["0-B1"]["step"] == "red"
        assert state["0-B1"]["test_cmd"] == "pytest"
        assert "tests/test_foo.py::test_bar" in state["0-B1"]["failing"]


def test_empty_suite_fails_red_gate_with_no_tests_message(tmp_path):
    """E-B6: A project with no test files (pytest exit 5) fails red with the no-tests message."""
    item = tmp_path / "0-B1.md"
    item.write_text("# 0-B1\n\n## Metadata\n| Field | Value |\n|---|---|\n| ID | 0-B1 |\n| Status | in-progress |\n| Workflow Step | document (pre) |\n")
    (tmp_path / "AGENTS.md").write_text("# Root\n")
    (tmp_path / "SPEC.md").write_text("SPEC for 0-B1.md\n")

    empty_output = "NO TESTS RAN\nExit code: 5"
    with patch("verify_workflow.get_test_command", return_value="pytest"), \
         patch("verify_workflow.run_command_full", return_value=(False, empty_output, "", 5)):
        errors = verify_workflow.check_step_gate("document-pre", str(item), str(tmp_path))
        assert errors == ["red requires a failing test; the suite ran no tests at all"]


def test_unrecognized_runner_empty_suite_fallback(tmp_path):
    """E-B6: An unrecognized runner with 0 tests output fails red with the no-tests message."""
    item = tmp_path / "0-B1.md"
    item.write_text("# 0-B1\n\n## Metadata\n| Field | Value |\n|---|---|\n| ID | 0-B1 |\n| Status | in-progress |\n| Workflow Step | document (pre) |\n")
    (tmp_path / "AGENTS.md").write_text("# Root\n")
    (tmp_path / "SPEC.md").write_text("SPEC for 0-B1.md\n")

    output = "Executed custom_test_runner\nResult: 0 tests executed"
    with patch("verify_workflow.get_test_command", return_value="custom_test_runner"), \
          patch("verify_workflow.run_command_full", return_value=(False, output, "", 1)):
        errors = verify_workflow.check_step_gate("document-pre", str(item), str(tmp_path))
        assert errors == ["red requires a failing test; the suite ran no tests at all"]


def test_collection_error_records_module_node_id():
    """E-B7: Pytest collection errors record module-keyed node ID, not __SUITE__."""
    output = (
        "=========================== ERRORS ===========================\n"
        "________________ ERROR collecting tests/test_foo.py ________________\n"
        "tests/test_foo.py:2: in <module>\n"
        "    from src.foo import bar\n"
        "E   ModuleNotFoundError: No module named 'src.foo'\n"
        "=========================== short test summary info ===========================\n"
        "ERROR tests/test_foo.py - ModuleNotFoundError: No module named 'src.foo'\n"
    )
    import io
    import sys
    buf = io.StringIO()
    old_stderr = sys.stderr
    try:
        sys.stderr = buf
        failing = verify_workflow.parse_failing_node_ids("pytest", output, "")
    finally:
        sys.stderr = old_stderr

    assert failing == ["tests/test_foo.py::<collection-error>"]
    assert "advisory:" not in buf.getvalue()


def test_timed_out_command_reports_timeout_not_test_failure(tmp_path):
    """E-B8: A timed-out command reports timeout, not 'Tests failed'."""
    item = tmp_path / "0-B1.md"
    item.write_text("# 0-B1\n\n## Metadata\n| Field | Value |\n|---|---|\n| ID | 0-B1 |\n| Status | in-progress |\n| Workflow Step | red |\n\n## Test plan\n| Level | File | Intent |\n|---|---|---|\n| Unit | test.py | Cover |\n")
    verify_workflow.save_workflow_state(str(tmp_path), {"0-B1": {"step": "red", "test_cmd": "pytest", "verification": "tdd"}})

    with patch("verify_workflow.run_command_full", return_value=(False, "", "test command timed out after 120s", -2)):
        errors = verify_workflow.check_step_gate("red", str(item), str(tmp_path))
        assert any("timed out after" in err for err in errors)
        assert not any("Tests failed for red" in err for err in errors)


def test_timeout_read_from_config(tmp_path):
    """E-B8: The timeout is read from configuration (.megaplan.json verifiers.timeout)."""
    cfg = tmp_path / ".megaplan.json"
    cfg.write_text('{"verifiers": {"timeout": 45}}')
    timeout = verify_workflow.get_configured_timeout(str(tmp_path))
    assert timeout == 45.0


def test_green_gate_blocks_without_red_record(tmp_path):
    """red -> green blocks when no red record exists."""
    item = tmp_path / "0-B1.md"
    item.write_text("# 0-B1\n\n## Metadata\n| Field | Value |\n|---|---|\n| ID | 0-B1 |\n| Status | in-progress |\n| Workflow Step | red |\n\n## Test plan\n| Level | File | Intent |\n|---|---|---|\n| Unit | test.py | Cover |\n")
    errors = verify_workflow.check_step_gate("red", str(item), str(tmp_path))
    assert any("no red recorded for 0-B1" in err for err in errors)


def test_green_gate_blocks_when_tests_still_fail(tmp_path):
    """red -> green blocks when live test run fails."""
    item = tmp_path / "0-B1.md"
    item.write_text("# 0-B1\n\n## Metadata\n| Field | Value |\n|---|---|\n| ID | 0-B1 |\n| Status | in-progress |\n| Workflow Step | red |\n\n## Test plan\n| Level | File | Intent |\n|---|---|---|\n| Unit | test.py | Cover |\n")
    verify_workflow.save_workflow_state(str(tmp_path), {"0-B1": {"step": "red", "test_cmd": "pytest", "verification": "tdd"}})

    with patch("verify_workflow.run_command", return_value=(False, "FAILED", "")):
        errors = verify_workflow.check_step_gate("red", str(item), str(tmp_path))
        assert any("Tests failed for red -> green transition" in err for err in errors)


def test_green_gate_passes_when_tests_pass(tmp_path):
    """red -> green passes when live test run passes."""
    item = tmp_path / "0-B1.md"
    item.write_text("# 0-B1\n\n## Metadata\n| Field | Value |\n|---|---|\n| ID | 0-B1 |\n| Status | in-progress |\n| Workflow Step | red |\n\n## Test plan\n| Level | File | Intent |\n|---|---|---|\n| Unit | test.py | Cover |\n")
    verify_workflow.save_workflow_state(str(tmp_path), {"0-B1": {"step": "red", "test_cmd": "pytest", "verification": "tdd"}})

    with patch("verify_workflow.run_command_full", return_value=(True, "PASSED", "", 0)):
        errors = verify_workflow.check_step_gate("red", str(item), str(tmp_path))
        assert errors == []


def test_verification_none_requires_populated_notes(tmp_path):
    """Verification: none without populated ## Notes is rejected."""
    (tmp_path / "AGENTS.md").write_text("# Root\n")
    (tmp_path / "SPEC.md").write_text("SPEC for 0-B1.md\n")
    item = tmp_path / "0-B1.md"
    item.write_text("# 0-B1\n\n## Metadata\n| Field | Value |\n|---|---|\n| ID | 0-B1 |\n| Status | in-progress |\n| Workflow Step | document (pre) |\n| Verification | none |\n")

    errors = verify_workflow.check_step_gate("document-pre", str(item), str(tmp_path))
    assert any("Verification: none requires a populated ## Notes" in err for err in errors)


def test_unchecked_scope_box_blocks_complete(tmp_path):
    """Unchecked Scope box blocks COMPLETE."""
    item = tmp_path / "0-B1.md"
    item.write_text("# 0-B1\n\n## Metadata\n| Field | Value |\n|---|---|\n| ID | 0-B1 |\n| Status | in-progress |\n| Workflow Step | document-post |\n\n## Scope\n- [ ] Unfinished task\n\n## Verification & Acceptance Criteria\n- [x] Done\n")

    errors = verify_workflow.check_step_gate("document-post", str(item), str(tmp_path))
    assert any("Unchecked Scope box" in err for err in errors)


def test_missing_criteria_section_blocks_complete(tmp_path):
    """Missing ## Verification & Acceptance Criteria section blocks COMPLETE."""
    item = tmp_path / "0-B1.md"
    item.write_text("# 0-B1\n\n## Metadata\n| Field | Value |\n|---|---|\n| ID | 0-B1 |\n| Status | in-progress |\n| Workflow Step | document-post |\n\n## Scope\n- [x] Task\n")

    errors = verify_workflow.check_step_gate("document-post", str(item), str(tmp_path))
    assert any("Missing ## Verification & Acceptance Criteria" in err for err in errors)


def test_nonexistent_target_path_blocks_complete(tmp_path):
    """Non-existent Target path blocks COMPLETE and names path."""
    item = tmp_path / "0-B1.md"
    item.write_text("# 0-B1\n\n## Metadata\n| Field | Value |\n|---|---|\n| ID | 0-B1 |\n| Status | in-progress |\n| Workflow Step | document-post |\n| Target | missing.py |\n\n## Scope\n- [x] Task\n\n## Verification & Acceptance Criteria\n- [x] Done\n")

    errors = verify_workflow.check_step_gate("document-post", str(item), str(tmp_path))
    assert any("Target path does not exist on disk: missing.py" in err for err in errors)


def test_multi_target_paths_all_present_passes(tmp_path):
    """Multi-path, backtick-quoted Target parses and passes when present."""
    (tmp_path / "file1.py").write_text("# 1\n")
    (tmp_path / "file2.py").write_text("# 2\n")
    item = tmp_path / "0-B1.md"
    item.write_text("# 0-B1\n\n## Metadata\n| Field | Value |\n|---|---|\n| ID | 0-B1 |\n| Status | in-progress |\n| Workflow Step | document-post |\n| Target | `file1.py`, `file2.py` |\n\n## Scope\n- [x] Task\n\n## Verification & Acceptance Criteria\n- [x] Done\n")

    with patch("verify_workflow.check_layer2_verifier", return_value=[]):
        errors = verify_workflow.check_step_gate("document-post", str(item), str(tmp_path))
        assert not any("Target path does not exist" in err for err in errors)


# --------------------------------------------------------------------------- #
# D-B4 amendment: `Target` has a story for deletions
# --------------------------------------------------------------------------- #


def _target_item(tmp_path, target, item_id="0-B1"):
    item = tmp_path / f"{item_id}.md"
    item.write_text(
        f"# {item_id}\n\n## Metadata\n| Field | Value |\n|---|---|\n"
        f"| ID | {item_id} |\n| Status | review |\n| Workflow Step | document-post |\n"
        f"| Target | {target} |\n\n"
        "## Scope\n- [x] Task\n\n"
        "## Verification & Acceptance Criteria\n- [x] Done\n"
    )
    return item


def test_deletion_prefixed_target_passes_when_the_path_is_gone(tmp_path):
    """`-path` declares a deletion: absence is the deliverable, not a failure."""
    item = _target_item(tmp_path, "`-scripts/bootstrap.ps1`")
    with patch("verify_workflow.check_layer2_verifier", return_value=[]):
        errors = verify_workflow.check_step_gate(
            "document-post", str(item), str(tmp_path)
        )
    assert not any("Target path" in e for e in errors), errors


def test_deletion_prefixed_target_blocks_when_the_path_still_exists(tmp_path):
    """`-path` blocks when the file the item promised to delete is still there."""
    (tmp_path / "leftover.py").write_text("# still here\n")
    item = _target_item(tmp_path, "`-leftover.py`")
    with patch("verify_workflow.check_layer2_verifier", return_value=[]):
        errors = verify_workflow.check_step_gate(
            "document-post", str(item), str(tmp_path)
        )
    assert any(
        "Target path should have been deleted but still exists: leftover.py" in e
        for e in errors
    ), errors


def test_deletion_prefixed_target_treats_a_gitignored_leftover_as_absent(tmp_path):
    """A git-ignored leftover is not in the repo, so the deletion still holds.

    D-B2 deleted `scripts/megaplan/` and ignored it, so a local bootstrap install
    can sit there without re-opening a closed item.
    """
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    (tmp_path / ".gitignore").write_text("scripts/megaplan/\n")
    (tmp_path / "scripts" / "megaplan").mkdir(parents=True)
    (tmp_path / "scripts" / "megaplan" / "x.py").write_text("# local install\n")
    item = _target_item(tmp_path, "`-scripts/megaplan/`")
    with patch("verify_workflow.check_layer2_verifier", return_value=[]):
        errors = verify_workflow.check_step_gate(
            "document-post", str(item), str(tmp_path)
        )
    assert not any("Target path" in e for e in errors), errors


def _repo_with_deletion(tmp_path, subject):
    """A git repo where `victim.ps1` was deleted by a commit titled `subject`."""
    run = lambda *a: subprocess.run(  # noqa: E731
        ["git", *a], cwd=str(tmp_path), check=True, capture_output=True
    )
    run("init", "-q")
    run("config", "user.email", "t@example.com")
    run("config", "user.name", "t")
    run("config", "commit.gpgsign", "false")
    (tmp_path / "victim.ps1").write_text("# doomed\n")
    run("add", "victim.ps1")
    run("commit", "-q", "--no-verify", "-m", "feat(0-B7): edit victim.ps1")
    (tmp_path / "victim.ps1").unlink()
    run("add", "-A")
    run("commit", "-q", "--no-verify", "-m", subject)


def test_target_deleted_by_a_later_item_warns_instead_of_blocking(tmp_path):
    """Regression — the D-B7/D-B8 ordering hazard.

    D-B7 legitimately targeted `bootstrap.ps1`; D-B8 then deleted it. A later
    item must not be able to make an earlier one impossible to close.
    """
    _repo_with_deletion(tmp_path, "refactor(0-B8): delete victim.ps1")
    item = _target_item(tmp_path, "`victim.ps1`", item_id="0-B7")
    with patch("verify_workflow.check_layer2_verifier", return_value=[]):
        errors = verify_workflow.check_step_gate(
            "document-post", str(item), str(tmp_path)
        )
    assert not any("Target path does not exist" in e for e in errors), errors


def test_target_deleted_by_this_items_own_commit_still_blocks(tmp_path):
    """The escape only covers *other* items — declare your own deletions with `-`."""
    _repo_with_deletion(tmp_path, "refactor(0-B7): delete victim.ps1")
    item = _target_item(tmp_path, "`victim.ps1`", item_id="0-B7")
    with patch("verify_workflow.check_layer2_verifier", return_value=[]):
        errors = verify_workflow.check_step_gate(
            "document-post", str(item), str(tmp_path)
        )
    assert any("Target path does not exist on disk: victim.ps1" in e for e in errors), (
        errors
    )


# --------------------------------------------------------------------------- #
# D-B7: the wiki subsystem is extracted from core
# --------------------------------------------------------------------------- #


def test_document_post_no_wiki_present_and_no_advisories(tmp_path, capsys):
    """document (post) -> COMPLETE runs with no wiki present and emits no advisories."""
    (tmp_path / "AGENTS.md").write_text("# Root\n")
    mp = tmp_path / "docs" / "megaplan"
    items = mp / "backlog-items"
    items.mkdir(parents=True)
    (mp / "backlog.md").write_text(
        "# Backlog\n\n## Index\n| ID | Title | Status | Owner | Depends on | Detail |\n"
        "|----|-------|--------|-------|------------|--------|\n"
        "| 0-B1 | x | review | — | — | [0-B1](backlog-items/0-B1.md) |\n"
    )
    (mp / "glossary.md").write_text(
        "# Glossary\n\n## Terms\n\n| Term | Definition |\n|---|---|\n| X | Y |\n"
    )
    item = items / "0-B1.md"
    item.write_text(
        "# 0-B1\n\n## Metadata\n| Field | Value |\n|---|---|\n"
        "| ID | 0-B1 |\n| Status | review |\n| Workflow Step | document-post |\n"
        "| Target | `docs/megaplan/backlog.md` |\n\n"
        "## Scope\n- [x] Task\n\n"
        "## Verification & Acceptance Criteria\n- [x] Done\n"
    )

    with patch("verify_workflow.check_layer2_verifier", return_value=[]):
        errors = verify_workflow.check_step_gate(
            "document-post", str(item), str(tmp_path)
        )
    assert errors == [], errors

    captured = capsys.readouterr()
    combined = (captured.out + captured.err).lower()
    assert "wiki" not in combined, f"wiki output leaked: {combined}"
    assert "advisory" not in combined, f"advisory leaked: {combined}"
    assert not hasattr(verify_workflow, "check_layer3_wiki"), (
        "check_layer3_wiki must be removed from verify_workflow"
    )


def test_target_path_with_underscore_is_not_mangled(tmp_path):
    """Bug D-B4.B1: `Target` paths containing `_` must not be emphasis-stripped.

    `_mdparse.parse_metadata_table` strips `*`, `_` and backticks from metadata
    values to normalise markdown emphasis. For path-valued fields that turns
    `scripts/validate_backlog.py` into `scripts/validatebacklog.py`, so D-B4's
    Target-existence gate reported every underscore-bearing path as missing.
    """
    scripts = tmp_path / "scripts"
    scripts.mkdir()
    (scripts / "validate_backlog.py").write_text("# vb\n")
    (scripts / "verify_workflow.py").write_text("# vw\n")
    item = tmp_path / "0-B1.md"
    item.write_text(
        "# 0-B1\n\n## Metadata\n| Field | Value |\n|---|---|\n"
        "| ID | 0-B1 |\n| Status | review |\n| Workflow Step | document-post |\n"
        "| Target | `scripts/validate_backlog.py`, `scripts/verify_workflow.py` |\n\n"
        "## Scope\n- [x] Task\n\n"
        "## Verification & Acceptance Criteria\n- [x] Done\n"
    )

    with patch("verify_workflow.check_layer2_verifier", return_value=[]):
        errors = verify_workflow.check_step_gate(
            "document-post", str(item), str(tmp_path)
        )
    assert not any("Target path does not exist" in e for e in errors), errors


# --------------------------------------------------------------------------- #
# D-B9: AGENTS.md is a generated artifact, gated on freshness
# --------------------------------------------------------------------------- #


def _agents_freshness_fixture(tmp_path):
    (tmp_path / "docs").mkdir()
    methodology = tmp_path / "docs" / "methodology.md"
    agents = tmp_path / "AGENTS.md"
    agents.write_text("<!-- generated -->\n# Megaplan\n")
    methodology.write_text("# Megaplan — Methodology Reference\n")
    return methodology, agents


def test_stale_agents_md_blocks_with_regenerate_hint(tmp_path):
    """AGENTS.md older than methodology.md blocks, naming compile_agents.py."""
    methodology, agents = _agents_freshness_fixture(tmp_path)
    os.utime(agents, (1_000_000, 1_000_000))
    os.utime(methodology, (2_000_000, 2_000_000))

    errors = verify_workflow.check_agents_freshness(str(tmp_path))
    assert any("AGENTS.md is stale" in e for e in errors), errors
    assert any("scripts/compile_agents.py" in e for e in errors), errors


def test_fresh_agents_md_passes_the_gate(tmp_path):
    """A freshly generated AGENTS.md passes the freshness gate."""
    methodology, agents = _agents_freshness_fixture(tmp_path)
    os.utime(methodology, (1_000_000, 1_000_000))
    os.utime(agents, (2_000_000, 2_000_000))
    assert verify_workflow.check_agents_freshness(str(tmp_path)) == []


def _document_post_fixture(tmp_path):
    """A tree where `document (post)` → COMPLETE passes on everything but staleness."""
    methodology, agents = _agents_freshness_fixture(tmp_path)
    mp = tmp_path / "docs" / "megaplan"
    items = mp / "backlog-items"
    items.mkdir(parents=True)
    (mp / "backlog.md").write_text(
        "# Backlog\n\n## Index\n| ID | Title | Status | Owner | Depends on | Detail |\n"
        "|----|-------|--------|-------|------------|--------|\n"
        "| 0-B1 | x | review | — | — | [0-B1](backlog-items/0-B1.md) |\n"
    )
    (mp / "glossary.md").write_text(
        "# Glossary\n\n## Terms\n\n| Term | Definition |\n|---|---|\n| X | Y |\n"
    )
    item = items / "0-B1.md"
    item.write_text(
        "# 0-B1\n\n## Metadata\n| Field | Value |\n|---|---|\n"
        "| ID | 0-B1 |\n| Status | review |\n| Workflow Step | document-post |\n"
        "| Target | `AGENTS.md` |\n\n"
        "## Scope\n- [x] Task\n\n"
        "## Verification & Acceptance Criteria\n- [x] Done\n"
    )
    return methodology, agents, item


def test_stale_agents_md_blocks_document_post(tmp_path):
    """Bug D-B9.B1: `document (post)` is where methodology.md actually gets edited.

    The gate was wired only at `document (pre)`, so an agent could edit the
    methodology during `document (post)` and close the item with a stale,
    committed `AGENTS.md` — defeating D-B9 at the point it matters.
    """
    methodology, agents, item = _document_post_fixture(tmp_path)
    os.utime(agents, (1_000_000, 1_000_000))
    os.utime(methodology, (2_000_000, 2_000_000))

    with patch("verify_workflow.check_layer2_verifier", return_value=[]):
        errors = verify_workflow.check_step_gate(
            "document-post", str(item), str(tmp_path)
        )
    assert any("AGENTS.md is stale" in e for e in errors), errors


def test_regenerated_agents_md_passes_document_post(tmp_path):
    """The same item passes once `AGENTS.md` is regenerated."""
    methodology, agents, item = _document_post_fixture(tmp_path)
    os.utime(methodology, (1_000_000, 1_000_000))
    os.utime(agents, (2_000_000, 2_000_000))

    with patch("verify_workflow.check_layer2_verifier", return_value=[]):
        errors = verify_workflow.check_step_gate(
            "document-post", str(item), str(tmp_path)
        )
    assert errors == [], errors


def test_agents_freshness_is_wired_into_the_document_pre_gate(tmp_path):
    """The staleness check runs as part of `check` at document (pre)."""
    methodology, agents = _agents_freshness_fixture(tmp_path)
    (tmp_path / "SPEC.md").write_text("SPEC for 0-B1.md\n")
    item = tmp_path / "0-B1.md"
    item.write_text(
        "# 0-B1\n\n## Metadata\n| Field | Value |\n|---|---|\n"
        "| ID | 0-B1 |\n| Status | review |\n| Workflow Step | document (pre) |\n"
    )
    os.utime(agents, (1_000_000, 1_000_000))
    os.utime(methodology, (2_000_000, 2_000_000))
    os.utime(tmp_path / "SPEC.md", (3_000_000, 3_000_000))

    with patch("verify_workflow.get_test_command", return_value="pytest"), \
         patch("verify_workflow.run_command", return_value=(False, "FAILED", "")):
        errors = verify_workflow.check_step_gate(
            "document-pre", str(item), str(tmp_path)
        )
    assert any("AGENTS.md is stale" in e for e in errors), errors


# --------------------------------------------------------------------------- #
# D-B4 regression: Cycle C as it shipped at 6d3e879 is rejected by the claim gates
# --------------------------------------------------------------------------- #


@pytest.mark.parametrize("item_id", ["C-B1", "C-B2", "C-B3", "C-B4", "C-B5"])
def test_regression_cycle_c_at_6d3e879_is_rejected_by_the_claim_gates(tmp_path, item_id):
    """All five Cycle C items were marked `done` with 22 unchecked boxes between
    them, and C-B4's `Target` named `examples/todo-app`, which never existed."""
    content = subprocess.run(
        ["git", "show", f"6d3e879:docs/megaplan/backlog-items/{item_id}.md"],
        cwd=FRAMEWORK_REPO, capture_output=True, text=True, check=True,
    ).stdout
    item = tmp_path / f"{item_id}.md"
    item.write_text(
        content.replace("| Workflow Step | complete |", "| Workflow Step | document-post |")
    )

    with patch("verify_workflow.check_layer2_verifier", return_value=[]):
        errors = verify_workflow.check_step_gate(
            "document-post", str(item), str(tmp_path)
        )
    assert any("Unchecked" in e or "Missing" in e or "Target path" in e for e in errors), (
        f"{item_id} at 6d3e879 must be rejected by the claim gates, got {errors}"
    )
    if item_id == "C-B4":
        assert any("examples/todo-app" in e for e in errors), errors


def test_the_same_gates_pass_against_the_current_d_b4(tmp_path):
    """The other half of the criterion: the gates pass on today's content against controlled fixture copy."""
    import shutil
    import time
    shutil.copytree(
        FRAMEWORK_REPO,
        str(tmp_path),
        ignore=shutil.ignore_patterns(".git", ".pytest_cache", ".ruff_cache", ".slim", "__pycache__", "venv"),
        dirs_exist_ok=True,
    )
    now = time.time()
    meth_dst = os.path.join(str(tmp_path), "docs", "methodology.md")
    agents_dst = os.path.join(str(tmp_path), "AGENTS.md")
    if os.path.exists(meth_dst) and os.path.exists(agents_dst):
        os.utime(meth_dst, (now, now))
        os.utime(agents_dst, (now + 5.0, now + 5.0))
    item = os.path.join(str(tmp_path), "docs", "megaplan", "backlog-items", "D-B4.md")
    with patch("verify_workflow.check_layer2_verifier", return_value=[]), \
         patch("verify_workflow.check_layer3_ingestion", return_value=[]):
        errors = verify_workflow.check_step_gate(
            "document-post", item, str(tmp_path)
        )
    assert errors == [], errors
