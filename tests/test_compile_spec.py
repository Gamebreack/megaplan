"""Unit tests for `scripts/compile_spec.py`."""

import os
import sys

import pytest

sys.path.append(
    os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "scripts"))
)
import compile_spec


def test_compile_spec_full_file_generation(tmp_path):
    (tmp_path / "AGENTS.md").write_text("# Root\n")
    item_dir = tmp_path / "docs" / "megaplan" / "backlog-items"
    item_dir.mkdir(parents=True)
    item_file = item_dir / "0-B1.md"
    item_content = (
        "# 0-B1: Test Item\n\n"
        "## Metadata\n| Field | Value |\n|---|---|\n| ID | 0-B1 |\n| Status | in-progress |\n\n"
        "## Outcome\nTest outcome description.\n\n"
        "## Scope\n- [ ] Task 1\n\n"
        "## Test plan\n| Level | File | Intent |\n|---|---|---|\n| Unit | test.py | Cover test |\n\n"
        "## Verification & Acceptance Criteria\n- [x] Criteria 1\n"
    )
    item_file.write_text(item_content)
    spec_out = str(tmp_path / "SPEC.md")

    compile_spec.compile_spec(str(item_file), spec_output_path=spec_out)
    assert os.path.exists(spec_out)
    with open(spec_out, "r", encoding="utf-8") as f:
        compiled = f.read()
    assert "SPEC.md" in compiled
    assert "0-B1" in compiled
    assert "Test outcome description" in compiled


def test_compile_spec_path_traversal_validation(tmp_path):
    (tmp_path / "AGENTS.md").write_text("# Root\n")
    outside_spec = "/tmp/outside_spec.md"
    with pytest.raises(ValueError):
        compile_spec.compile_spec(str(tmp_path / "AGENTS.md"), spec_output_path=outside_spec)


def test_compile_spec_missing_acceptance_criteria_raises(tmp_path):
    (tmp_path / "AGENTS.md").write_text("# Root\n")
    item_file = tmp_path / "0-B1.md"
    item_file.write_text("# 0-B1\n\n## Outcome\nOutcome\n\n## Scope\n- [ ] Task\n")
    spec_out = str(tmp_path / "SPEC.md")
    with pytest.raises(ValueError) as exc:
        compile_spec.compile_spec(str(item_file), spec_output_path=spec_out)
    assert "No acceptance criteria" in str(exc.value)


# --------------------------------------------------------------------------- #
# D-B7: the wiki subsystem is extracted from core
# --------------------------------------------------------------------------- #


def test_spec_contains_no_wiki_context_section(tmp_path):
    """`SPEC.md` carries no wiki context, and the builder is gone from core."""
    (tmp_path / "AGENTS.md").write_text("# Root\n")
    wiki_dir = tmp_path / "docs" / "megaplan" / "wiki" / "architecture"
    wiki_dir.mkdir(parents=True)
    (wiki_dir / "arch.md").write_text(
        "---\nmodule: app\n---\n# App Arch\nArchitecture details\n"
    )

    item_dir = tmp_path / "docs" / "megaplan" / "backlog-items"
    item_dir.mkdir(parents=True)
    item_file = item_dir / "0-B1.md"
    item_file.write_text(
        "# 0-B1: app item\n\n"
        "## Metadata\n| Field | Value |\n|---|---|\n| ID | 0-B1 |\n\n"
        "## Outcome\nThe app works.\n\n"
        "## Scope\n- [x] app change\n\n"
        "## Test plan\n| Level | File | Intent |\n|---|---|---|\n| Unit | t.py | c |\n\n"
        "## Verification & Acceptance Criteria\n- [x] Criteria 1\n"
    )
    spec_out = str(tmp_path / "SPEC.md")
    compile_spec.compile_spec(str(item_file), spec_output_path=spec_out)

    with open(spec_out, "r", encoding="utf-8") as f:
        compiled = f.read()
    assert "Prior Context" not in compiled
    assert "wiki" not in compiled.lower(), f"wiki context leaked into SPEC.md:\n{compiled}"
    assert not hasattr(compile_spec, "build_wiki_context"), (
        "build_wiki_context must be removed from compile_spec"
    )
