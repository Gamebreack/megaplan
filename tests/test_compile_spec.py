"""Unit tests for `scripts/compile_spec.py`."""

import os
import sys
import pytest

sys.path.append(
    os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "scripts"))
)
import compile_spec


def test_parse_front_matter():
    text = "---\nmodule: auth\n---\n# Title\nBody content"
    meta, body = compile_spec.parse_front_matter(text)
    assert meta == {"module": "auth"}
    assert body.strip() == "# Title\nBody content"


def test_parse_front_matter_no_yaml():
    text = "# Title\nNo yaml frontmatter"
    meta, body = compile_spec.parse_front_matter(text)
    assert meta == {}
    assert body.strip() == text


def test_build_wiki_context_word_boundary(tmp_path):
    wiki_dir = tmp_path / "docs" / "megaplan" / "wiki" / "architecture"
    wiki_dir.mkdir(parents=True)
    page = wiki_dir / "arch.md"
    page.write_text("---\nmodule: app\n---\n# App Arch\nArchitecture details")

    # Should match 'app' as a standalone word
    ctx = compile_spec.build_wiki_context(str(tmp_path), "This is our app specification")
    assert "App Arch" in ctx

    # Should NOT match 'app' inside 'apple' or 'application'
    ctx_no_match = compile_spec.build_wiki_context(str(tmp_path), "This is an application spec")
    assert ctx_no_match == ""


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
