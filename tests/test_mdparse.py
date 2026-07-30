"""Unit tests for `scripts/_mdparse.py`."""

import os
import sys

sys.path.append(
    os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "scripts"))
)
import _mdparse


def test_parse_markdown_section():
    content = "# Title\n\n## Section A\nLine 1\nLine 2\n\n## Section B\nOther"
    sec_a = _mdparse.parse_markdown_section(content, "Section A")
    assert sec_a == "Line 1\nLine 2"

    sec_b = _mdparse.parse_markdown_section(content, "Section B")
    assert sec_b == "Other"

    sec_c = _mdparse.parse_markdown_section(content, "Nonexistent")
    assert sec_c == ""


def test_parse_markdown_section_ignores_fenced_headers():
    content = (
        "# Title\n\n"
        "## Section A\n"
        "```markdown\n"
        "## Section B\n"
        "Fake section B inside code fence\n"
        "```\n"
        "Real Section A content\n\n"
        "## Section B\n"
        "Real Section B content"
    )
    sec_a = _mdparse.parse_markdown_section(content, "Section A")
    assert "Real Section A content" in sec_a

    sec_b = _mdparse.parse_markdown_section(content, "Section B")
    assert sec_b.strip() == "Real Section B content"


def test_parse_metadata_table():
    content = "## Metadata\n| Field | Value |\n|---|---|\n| ID | C-B1 |\n| Status | done |\n"
    meta = _mdparse.parse_metadata_table(content)
    assert meta == {"id": "C-B1", "status": "done"}


def test_extract_id():
    content = "# 0-B1: Title of Item\n"
    item_id = _mdparse.extract_id(content, "docs/megaplan/backlog-items/0-B1.md")
    assert item_id == "0-B1"


def test_parse_front_matter():
    text = "---\nmodule: auth\n---\n# Title\nBody content"
    meta, body = _mdparse.parse_front_matter(text)
    assert meta == {"module": "auth"}
    assert body.strip() == "# Title\nBody content"


def test_parse_front_matter_no_yaml():
    text = "# Title\nNo yaml frontmatter"
    meta, body = _mdparse.parse_front_matter(text)
    assert meta == {}
    assert body.strip() == text


# --------------------------------------------------------------------------- #
# D-B6.B1: the safe read is the default; the stripping variant is named
# --------------------------------------------------------------------------- #

_PATH_TABLE = (
    "## Metadata\n| Field | Value |\n|---|---|\n"
    "| Target | `scripts/validate_backlog.py` |\n| Status | **review** |\n"
)


def test_parse_metadata_table_keeps_underscores():
    """The default read must not corrupt values where `_` is significant.

    Twice now — D-B4.B1 and D-B6.B1 — a caller reported every snake_case path as
    missing because the shared parser stripped `_` as markdown emphasis.
    """
    meta = _mdparse.parse_metadata_table(_PATH_TABLE)
    assert meta["target"] == "`scripts/validate_backlog.py`"


def test_parse_metadata_table_stripped_is_the_explicitly_named_variant():
    """Emphasis-stripping is still available, but you have to ask for it."""
    meta = _mdparse.parse_metadata_table_stripped(_PATH_TABLE)
    assert meta["status"] == "review"
    assert meta["target"] == "scripts/validatebacklog.py"
