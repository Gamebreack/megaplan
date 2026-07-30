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


def test_parse_metadata_table():
    content = "## Metadata\n| Field | Value |\n|---|---|\n| ID | C-B1 |\n| Status | done |\n"
    meta = _mdparse.parse_metadata_table(content)
    assert meta == {"id": "C-B1", "status": "done"}
