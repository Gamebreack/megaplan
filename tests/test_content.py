"""Tests for skill sections and template checks in scripts/validate.py."""

import contextlib
import io
import shutil
import tempfile
import unittest
from pathlib import Path

import test_validate as tv

validate = tv.validate
SKILL = validate.SKILL
TEMPLATES_DIR = validate.TEMPLATES_DIR


VALID_TEMPLATES = {
    "backlog.md": (
        "# Backlog — <project>\n\n"
        "## Statuses\n\n"
        "| Status | Meaning |\n"
        "|---|---|\n"
        "| `pending` | Defined, not started |\n"
        "| `in-progress` | Being worked now |\n"
        "| `blocked` | Waiting on external input |\n"
        "| `review` | Believed complete, waiting on the operator |\n"
        "| `superseded` | Replaced by another item |\n"
    ),
    "backlog-item.md": (
        "# <id>: <title>\n\n"
        "## Outcome\n\n<outcome>\n\n"
        "## Scope\n\n- [ ] <step>\n\n"
        "## Touches\n\n- `<path>`\n\n"
        "## Not touching\n\n- `<path>`\n\n"
        "## Acceptance\n\n- <criterion>\n\n"
        "## Log\n\n- **<YYYY-MM-DD>** — <note>\n"
    ),
    "adr.md": (
        "# <NNNN>: <title>\n\n"
        "## Context\n\n<context>\n\n"
        "## Decision\n\n<decision>\n\n"
        "## Boundaries\n\n<boundaries>\n\n"
        "## Consequences\n\n<consequences>\n"
    ),
    "done.md": "# Done\n\n| ID | Date | Verified |\n|---|---|---|\n| <id> | <YYYY-MM-DD> | <note> |\n",
    "glossary.md": "# Glossary\n\n| Term | Meaning | Lives in |\n|---|---|---|\n| <term> | <meaning> | `<path>:<line>` |\n",
    "megaplan.md": "# <project>\n\n## What this is\n\n<summary>\n\n## What already exists\n\n<state>\n",
}


class SectionTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        for rel in tv.tracked_files():
            if (tv.ROOT / rel).is_file():
                (self.root / rel).parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(tv.ROOT / rel, self.root / rel)

    def tearDown(self):
        self._tmp.cleanup()

    def edit(self, rel, old, new):
        path = self.root / rel
        text = path.read_text(encoding="utf-8")
        self.assertIn(old, text, f"fixture text not found in {rel}")
        path.write_text(text.replace(old, new, 1), encoding="utf-8")

    def errors(self, check):
        with contextlib.redirect_stdout(io.StringIO()):
            return check(self.root)

    def assertReports(self, check, fragment):
        errors = self.errors(check)
        self.assertTrue(any(fragment in e for e in errors), errors)

    def test_sections_pass(self):
        self.assertEqual([], self.errors(validate.check_sections))

    def test_missing_section_fails(self):
        self.edit(SKILL, "## ADRs", "## Decisions")
        self.assertReports(validate.check_sections, "missing heading")

    def test_out_of_order_fails(self):
        self.edit(SKILL, "## Files and visibility", "## Placeholder")
        self.edit(SKILL, "## Picking up where you left off",
                  "## Picking up where you left off\n\n## Files and visibility")
        self.assertReports(validate.check_sections, "out of order")

    def test_demoted_heading_fails(self):
        self.edit(SKILL, "## Scoping an item", "### Scoping an item")
        self.assertReports(validate.check_sections, "missing heading")


class TemplateTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        tdir = self.root / TEMPLATES_DIR
        tdir.mkdir(parents=True)
        for name, content in VALID_TEMPLATES.items():
            (tdir / name).write_text(content, encoding="utf-8")

    def tearDown(self):
        self._tmp.cleanup()

    def errors(self):
        with contextlib.redirect_stdout(io.StringIO()):
            return validate.check_templates(self.root)

    def assertReports(self, fragment):
        errors = self.errors()
        self.assertTrue(any(fragment in e for e in errors), errors)

    def test_valid_templates_pass(self):
        self.assertEqual([], self.errors())

    def test_missing_template_fails(self):
        for name in VALID_TEMPLATES:
            with self.subTest(template=name):
                path = self.root / TEMPLATES_DIR / name
                saved = path.read_text(encoding="utf-8")
                path.unlink()
                try:
                    self.assertReports("missing template")
                finally:
                    path.write_text(saved, encoding="utf-8")

    def test_backlog_item_missing_heading_fails(self):
        path = self.root / TEMPLATES_DIR / "backlog-item.md"
        saved = path.read_text(encoding="utf-8")
        for heading in validate.BACKLOG_ITEM_HEADINGS:
            with self.subTest(heading=heading):
                path.write_text(saved.replace(heading, "## Replaced", 1), encoding="utf-8")
                self.assertReports(f"missing heading {heading!r}")
        path.write_text(saved, encoding="utf-8")

    def test_backlog_item_demoted_heading_fails(self):
        path = self.root / TEMPLATES_DIR / "backlog-item.md"
        text = path.read_text(encoding="utf-8")
        path.write_text(text.replace("## Acceptance", "### Acceptance", 1), encoding="utf-8")
        self.assertReports("missing heading '## Acceptance'")

    def test_backlog_item_attack_regression_fails(self):
        path = self.root / TEMPLATES_DIR / "backlog-item.md"
        text = path.read_text(encoding="utf-8")
        path.write_text(text + "\n## Attack\n\n<findings>\n", encoding="utf-8")
        self.assertReports("## Attack")

    def test_backlog_missing_status_fails(self):
        path = self.root / TEMPLATES_DIR / "backlog.md"
        saved = path.read_text(encoding="utf-8")
        for status in validate.BACKLOG_STATUSES:
            with self.subTest(status=status):
                path.write_text(saved.replace(f"`{status}`", "removed", 1), encoding="utf-8")
                self.assertReports(f"missing status `{status}`")
        path.write_text(saved, encoding="utf-8")

    def test_adr_missing_heading_fails(self):
        path = self.root / TEMPLATES_DIR / "adr.md"
        saved = path.read_text(encoding="utf-8")
        for heading in validate.ADR_HEADINGS:
            with self.subTest(heading=heading):
                path.write_text(saved.replace(heading, "## Replaced", 1), encoding="utf-8")
                self.assertReports(f"missing heading {heading!r}")
        path.write_text(saved, encoding="utf-8")

    def test_done_missing_table_header_fails(self):
        path = self.root / TEMPLATES_DIR / "done.md"
        text = path.read_text(encoding="utf-8")
        path.write_text(text.replace("| ID | Date | Verified |", "| ID | Date |", 1), encoding="utf-8")
        self.assertReports("| ID | Date | Verified |")

    def test_glossary_missing_table_header_fails(self):
        path = self.root / TEMPLATES_DIR / "glossary.md"
        text = path.read_text(encoding="utf-8")
        path.write_text(text.replace("| Term | Meaning | Lives in |", "| Term | Meaning |", 1),
                        encoding="utf-8")
        self.assertReports("| Term | Meaning | Lives in |")

    def test_megaplan_missing_heading_fails(self):
        path = self.root / TEMPLATES_DIR / "megaplan.md"
        saved = path.read_text(encoding="utf-8")
        for heading in validate.MEGAPLAN_HEADINGS:
            with self.subTest(heading=heading):
                path.write_text(saved.replace(heading, "## Replaced", 1), encoding="utf-8")
                self.assertReports(f"missing heading {heading!r}")
        path.write_text(saved, encoding="utf-8")

    def test_template_b01_bracket_link_fails(self):
        path = self.root / TEMPLATES_DIR / "backlog.md"
        path.write_text(path.read_text(encoding="utf-8") + "\n| [b01] | example |\n", encoding="utf-8")
        self.assertReports("b01")

    def test_template_b01_path_link_fails(self):
        path = self.root / TEMPLATES_DIR / "done.md"
        path.write_text(path.read_text(encoding="utf-8") + "\nSee backlog-items/b01.md\n", encoding="utf-8")
        self.assertReports("b01")


if __name__ == "__main__":
    unittest.main()
