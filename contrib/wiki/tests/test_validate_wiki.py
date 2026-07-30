"""Unit tests for `contrib/wiki/validate_wiki.py`."""

import json
import os
import sys

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
sys.path.append(
    os.path.abspath(
        os.path.join(os.path.dirname(__file__), "..", "..", "..", "scripts")
    )
)
import validate_wiki


def test_validate_wiki_empty_dir(tmp_path):
    # If docs/megaplan/wiki does not exist, returns empty errors and warnings
    errors, warnings = validate_wiki.validate_wiki(str(tmp_path))
    assert errors == []
    assert warnings == []


def test_validate_wiki_with_pages(tmp_path):
    wiki_dir = tmp_path / "docs" / "megaplan" / "wiki"
    arch_dir = wiki_dir / "architecture"
    arch_dir.mkdir(parents=True)

    arch_file = arch_dir / "arch.md"
    arch_file.write_text("---\nmodule: core\n---\n# Architecture\nDetails\n")

    errors, warnings = validate_wiki.validate_wiki(str(tmp_path))
    assert errors == []


def test_validate_wiki_manifest_warnings(tmp_path):
    wiki_dir = tmp_path / "docs" / "megaplan" / "wiki"
    meta_dir = wiki_dir / "_meta"
    arch_dir = wiki_dir / "architecture"
    arch_dir.mkdir(parents=True)
    meta_dir.mkdir(parents=True)

    arch_file = arch_dir / "arch.md"
    arch_file.write_text("---\nmodule: core\n---\n# Architecture\nDetails\n")

    manifest = meta_dir / "manifest.json"
    manifest.write_text(json.dumps({
        "items": {
            "0-B1": {
                "updated_at_commit": "deadbeef12345678",
                "suggested_pages": [["architecture/arch.md", "sha123"]],
                "pages": []
            }
        }
    }))

    errors, warnings = validate_wiki.validate_wiki(str(tmp_path))
    # Suggested pages non-empty while pages[] is empty produces a warning
    assert any("0-B1" in w for w in warnings)
