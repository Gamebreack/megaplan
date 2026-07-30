"""Unit tests for `scripts/compile_spec.py`."""

import os
import sys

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
