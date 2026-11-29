"""Tests for scripts/validate.py. Each test breaks one property in a temporary copy of the repository."""

import contextlib
import io
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import validate  # noqa: E402

SKILL = validate.SKILL
NAME = validate.SKILL_DIR.name


def tracked_files():
    """Tracked files of the repository, or every file outside .git and docs without git."""
    try:
        out = subprocess.run(["git", "ls-files", "-z"], cwd=ROOT, capture_output=True,
                             check=True).stdout.decode()
        files = [Path(p) for p in out.split("\0") if p]
        if files:
            return files
    except (OSError, subprocess.CalledProcessError):
        pass
    return [p.relative_to(ROOT) for p in ROOT.rglob("*")
            if p.is_file() and not {".git", "docs", "__pycache__"} & set(p.relative_to(ROOT).parts)]


class ValidateTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        for rel in tracked_files():
            if (ROOT / rel).is_file():
                (self.root / rel).parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(ROOT / rel, self.root / rel)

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

    def set_description(self, value):
        path = self.root / SKILL
        text = path.read_text(encoding="utf-8")
        start = text.index("description:")
        end = text.index("\n", start)
        path.write_text(text[:start] + "description: " + value + text[end:], encoding="utf-8")

    def assertReports(self, check, fragment):
        errors = self.errors(check)
        self.assertTrue(any(fragment in e for e in errors), errors)

    def test_repository_passes(self):
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual([], validate.validate(self.root))

    def test_main_exits_zero_on_success(self):
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(0, validate.main(["--root", str(self.root)]))

    def test_main_exits_nonzero_on_failure(self):
        self.edit(SKILL, f"name: {NAME}", "name: other")
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(1, validate.main(["--root", str(self.root)]))

    def test_check_exception_fails_validation(self):
        def broken(root):
            raise OSError("unreadable")

        saved = validate.CHECKS
        validate.CHECKS = [("broken", broken)]
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                errors = validate.validate(self.root)
        finally:
            validate.CHECKS = saved
        self.assertEqual(["broken: OSError: unreadable"], errors)

    def test_missing_frontmatter(self):
        text = (self.root / SKILL).read_text(encoding="utf-8")
        (self.root / SKILL).write_text(text.replace("---\n", "", 2), encoding="utf-8")
        self.assertReports(validate.check_frontmatter, "missing YAML frontmatter")

    def test_wrong_skill_name(self):
        self.edit(SKILL, f"name: {NAME}", f"name: {NAME.upper()}")
        self.assertReports(validate.check_frontmatter, "name is")

    def test_short_description(self):
        self.set_description('"Too short."')
        self.assertReports(validate.check_frontmatter, "description")

    def test_max_length_description_passes(self):
        self.set_description('"' + ("a" * 1024) + '"')
        self.assertEqual([], self.errors(validate.check_frontmatter))

    def test_overlong_description_fails(self):
        self.set_description('"' + ("a" * 1025) + '"')
        self.assertReports(validate.check_frontmatter, "too long")

    def test_unquoted_colon_space_fails(self):
        self.set_description("Does a thing: and then another thing, long enough to pass.")
        self.assertReports(validate.check_frontmatter, 'contains ": "')

    def test_quoted_colon_space_passes(self):
        self.set_description('"Does a thing: and then another thing, long enough to pass."')
        self.assertEqual([], self.errors(validate.check_frontmatter))

    def test_single_quoted_passes(self):
        self.set_description("'Does a thing: and then another, long enough to pass here.'")
        self.assertEqual([], self.errors(validate.check_frontmatter))

    def test_unquoted_plain_without_colon_passes(self):
        self.set_description("Does a thing and then another thing, long enough to pass")
        self.assertEqual([], self.errors(validate.check_frontmatter))

    def test_leading_indicator_fails(self):
        self.set_description("[stub] does a thing and then another thing, long enough")
        self.assertReports(validate.check_frontmatter, "indicator")

    def test_unterminated_quote_fails(self):
        self.set_description('"Does a thing and then another thing, long enough to pass')
        self.assertReports(validate.check_frontmatter, "unterminated")

    def test_missing_description(self):
        path = self.root / SKILL
        text = path.read_text(encoding="utf-8")
        start = text.index("description:")
        end = text.index("\n", start)
        path.write_text(text[:start] + text[end + 1:], encoding="utf-8")
        self.assertReports(validate.check_frontmatter, "missing description")

    def test_missing_name(self):
        self.edit(SKILL, f"name: {NAME}\n", "")
        self.assertReports(validate.check_frontmatter, "missing name")

    def test_broken_link(self):
        (self.root / SKILL).write_text((self.root / SKILL).read_text(encoding="utf-8")
                                       + "\n[x](missing.md)\n", encoding="utf-8")
        self.assertReports(validate.check_links, "broken link")

    def test_valid_link_with_title_passes(self):
        path = self.root / "CONTRIBUTING.md"
        path.write_text(path.read_text(encoding="utf-8") + '\n[guide](README.md "Guide")\n',
                        encoding="utf-8")
        self.assertEqual([], self.errors(validate.check_links))

    def test_broken_link_with_title_fails(self):
        (self.root / SKILL).write_text((self.root / SKILL).read_text(encoding="utf-8")
                                       + '\n[guide](missing.md "Guide")\n', encoding="utf-8")
        self.assertReports(validate.check_links, "broken link missing.md")

    def test_valid_reference_link_passes(self):
        path = self.root / "CONTRIBUTING.md"
        path.write_text(path.read_text(encoding="utf-8") + "\n[guide][docs]\n\n[docs]: README.md\n",
                        encoding="utf-8")
        self.assertEqual([], self.errors(validate.check_links))

    def test_broken_reference_link_fails(self):
        (self.root / SKILL).write_text((self.root / SKILL).read_text(encoding="utf-8")
                                       + "\n[guide][docs]\n\n[docs]: missing.md\n", encoding="utf-8")
        self.assertReports(validate.check_links, "broken link missing.md")

    def test_valid_angle_bracket_link_with_spaces_passes(self):
        (self.root / "guide file.md").write_text("# Guide\n", encoding="utf-8")
        path = self.root / "CONTRIBUTING.md"
        path.write_text(path.read_text(encoding="utf-8") + "\n[guide](<guide file.md>)\n",
                        encoding="utf-8")
        self.assertEqual([], self.errors(validate.check_links))

    def test_broken_angle_bracket_link_with_spaces_fails(self):
        (self.root / SKILL).write_text((self.root / SKILL).read_text(encoding="utf-8")
                                       + "\n[guide](<missing file.md>)\n", encoding="utf-8")
        self.assertReports(validate.check_links, "broken link missing file.md")


if __name__ == "__main__":
    unittest.main()
