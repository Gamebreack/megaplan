"""Unit tests for `scripts/validate_wiki.py`."""

import os
import sys

sys.path.append(
    os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "scripts"))
)
import validate_wiki


def test_validate_wiki_empty_dir(tmp_path):
    # If docs/megaplan/wiki does not exist, returns empty errors and warnings
    errors, warnings = validate_wiki.validate_wiki(str(tmp_path))
    assert errors == []
    assert warnings == []


def test_validate_wiki_with_pages(tmp_path):
    wiki_dir = tmp_path / "docs" / "megaplan" / "wiki"
    wiki_dir.mkdir(parents=True)
    index_file = wiki_dir / "INDEX.md"
    index_file.write_text("# Wiki Index\n\n- [architecture](architecture.md)\n")

    arch_file = wiki_dir / "architecture.md"
    arch_file.write_text("---\nmodule: core\n---\n# Architecture\nDetails\n")

    errors, warnings = validate_wiki.validate_wiki(str(tmp_path))
    assert errors == []
