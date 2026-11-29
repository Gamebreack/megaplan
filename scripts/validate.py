#!/usr/bin/env python3
"""Validate the skill repository. Standard library only.

Checks:
  frontmatter  SKILL.md has a name equal to its folder and a description; values are strict YAML
               (a plain scalar may not contain ": " or start with an indicator character).
  links        every relative Markdown link in tracked files resolves.
  sections     the skill keeps its six required level-2 headings in order.
  templates    all required template files exist with required headings/statuses and no regressions.

Usage: python3 scripts/validate.py [--root PATH]
Exit status is 0 when every check passes, 1 otherwise.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

SKILL_DIR = Path("skills/megaplan")
SKILL = SKILL_DIR / "SKILL.md"
TEMPLATES_DIR = SKILL_DIR / "templates"

LINK_RE = re.compile(r"\[[^\]]*\]\((?:<([^>\n]+)>|([^)\s]+))(?:\s+[^)]*)?\)")
REF_LINK_RE = re.compile(r"^\s*\[[^\]]+\]:\s*<?([^>\n]+?)>?(?:\s+[\"'(].*)?$", re.M)


def read(root: Path, rel: Path) -> str:
    return (root / rel).read_text(encoding="utf-8")


def tracked_markdown(root: Path) -> list[Path]:
    """Tracked .md files, or every .md file outside hidden and docs dirs without git."""
    try:
        out = subprocess.run(
            ["git", "ls-files", "-z", "*.md"], cwd=root, capture_output=True, check=True
        ).stdout.decode()
        files = [Path(p) for p in out.split("\0") if p]
        if files:
            return files
    except (OSError, subprocess.CalledProcessError):
        pass
    skip = {".git", "docs"}
    return [
        p.relative_to(root)
        for p in root.rglob("*.md")
        if not any(part in skip or part.startswith(".") for part in p.relative_to(root).parts[:-1])
    ]


INDICATORS = set("[]{}#&*!|>%@`,?:")
KEY_RE = re.compile(r"^([A-Za-z][A-Za-z0-9_-]*):(?: (.*))?$")


def scalar_error(value: str) -> str | None:
    """Why a frontmatter value is not a safe YAML scalar, or None when it is."""
    if not value:
        return "empty value"
    if value[0] == '"':
        try:
            parsed = json.loads(value)
        except ValueError:
            return "unterminated or badly escaped double-quoted string"
        return None if isinstance(parsed, str) else "not a string"
    if value[0] == "'":
        inner = value[1:-1].replace("''", "")
        if len(value) < 2 or value[-1] != "'" or "'" in inner:
            return "unterminated or badly escaped single-quoted string"
        return None
    if value[0] in INDICATORS or value.startswith("- "):
        return f"plain value starts with the YAML indicator {value[0]!r}; quote it"
    if ": " in value or value.endswith(":"):
        return 'plain value contains ": "; wrap the value in double quotes'
    if " #" in value:
        return 'plain value contains " #"; wrap the value in double quotes'
    return None


def unquote(value: str) -> str:
    if value.startswith('"'):
        return json.loads(value)
    if value.startswith("'"):
        return value[1:-1].replace("''", "'")
    return value


def check_frontmatter(root: Path) -> list[str]:
    text = read(root, SKILL)
    match = re.match(r"---\n(.*?)\n---\n", text, re.DOTALL)
    if not match:
        return [f"{SKILL}: missing YAML frontmatter"]
    errors = []
    fields: dict[str, str] = {}
    bad: set[str] = set()
    for line in match.group(1).splitlines():
        if not line.strip():
            continue
        parsed = KEY_RE.match(line)
        if not parsed:
            errors.append(f"{SKILL}: unsupported frontmatter line {line!r} (use `key: value`)")
            continue
        key, value = parsed.group(1), (parsed.group(2) or "").strip()
        if key in fields:
            errors.append(f"{SKILL}: duplicate key {key!r}")
            continue
        problem = scalar_error(value)
        if problem:
            errors.append(f"{SKILL}: {key}: {problem}")
            bad.add(key)
            continue
        fields[key] = unquote(value)
    for key in ("name", "description"):
        if key not in fields and key not in bad:
            errors.append(f"{SKILL}: missing {key}")
    if "name" in fields and fields["name"] != SKILL_DIR.name:
        errors.append(f"{SKILL}: name is {fields['name']!r}, expected {SKILL_DIR.name!r}")
    if "description" in fields:
        desc_len = len(fields["description"].strip())
        if desc_len < 40:
            errors.append(f"{SKILL}: description is too short")
        elif desc_len > 1024:
            errors.append(f"{SKILL}: description is too long ({desc_len} chars, max 1024)")
    return errors


def check_links(root: Path) -> list[str]:
    errors = []
    for rel in tracked_markdown(root):
        path = root / rel
        if not path.is_file():
            continue
        text = path.read_text(encoding="utf-8")
        targets = [a or b for a, b in LINK_RE.findall(text)] + REF_LINK_RE.findall(text)
        for target in targets:
            if re.match(r"^[a-z]+:", target) or target.startswith("#"):
                continue
            file_part = target.split("#", 1)[0]
            if not (path.parent / file_part).exists():
                errors.append(f"{rel}: broken link {target}")
    return errors


REQUIRED_HEADINGS = [
    "## Files and visibility",
    "## Scoping an item",
    "## The item file",
    "## ADRs",
    "## When an item finishes",
    "## Picking up where you left off",
]


def check_sections(root: Path) -> list[str]:
    """The skill keeps its six required level-2 headings in order."""
    text = read(root, SKILL)
    errors = []
    positions = [
        m.start() if (m := re.search("^" + re.escape(h) + "$", text, re.M)) else -1
        for h in REQUIRED_HEADINGS
    ]
    for heading, pos in zip(REQUIRED_HEADINGS, positions):
        if pos < 0:
            errors.append(f"{SKILL}: missing heading {heading!r}")
    found = [p for p in positions if p >= 0]
    if found != sorted(found):
        errors.append(f"{SKILL}: sections are out of order")
    return errors


REQUIRED_TEMPLATES = [
    "backlog.md",
    "backlog-item.md",
    "adr.md",
    "done.md",
    "glossary.md",
    "megaplan.md",
]
BACKLOG_ITEM_HEADINGS = [
    "## Outcome",
    "## Scope",
    "## Touches",
    "## Not touching",
    "## Acceptance",
    "## Log",
]
BACKLOG_STATUSES = [
    "pending",
    "in-progress",
    "blocked",
    "review",
    "superseded",
]
ADR_HEADINGS = [
    "## Context",
    "## Decision",
    "## Boundaries",
    "## Consequences",
]
MEGAPLAN_HEADINGS = [
    "## What this is",
    "## What already exists",
]
TEMPLATE_HEADINGS = (
    ("backlog-item.md", BACKLOG_ITEM_HEADINGS),
    ("adr.md", ADR_HEADINGS),
    ("megaplan.md", MEGAPLAN_HEADINGS),
)
TEMPLATE_TABLES = (
    ("done.md", "| ID | Date | Verified |"),
    ("glossary.md", "| Term | Meaning | Lives in |"),
)
B01_RE = re.compile(r"\[b01\]|backlog-items/b01\.md")


def check_templates(root: Path) -> list[str]:
    """Template files exist and enforce the v2 structure without regressions."""
    errors = []
    texts: dict[str, str] = {}
    for name in REQUIRED_TEMPLATES:
        rel = TEMPLATES_DIR / name
        path = root / rel
        if not path.is_file():
            errors.append(f"{rel}: missing template")
            continue
        texts[name] = path.read_text(encoding="utf-8")

    for name, headings in TEMPLATE_HEADINGS:
        if name in texts:
            rel = TEMPLATES_DIR / name
            text = texts[name]
            for heading in headings:
                if not re.search("^" + re.escape(heading) + "$", text, re.M):
                    errors.append(f"{rel}: missing heading {heading!r}")

    if "backlog-item.md" in texts and "## Attack" in texts["backlog-item.md"]:
        errors.append(f"{TEMPLATES_DIR / 'backlog-item.md'}: must not contain '## Attack'")

    if "backlog.md" in texts:
        rel = TEMPLATES_DIR / "backlog.md"
        text = texts["backlog.md"]
        for status in BACKLOG_STATUSES:
            if f"`{status}`" not in text:
                errors.append(f"{rel}: missing status `{status}`")

    for name, header in TEMPLATE_TABLES:
        if name in texts and header not in texts[name]:
            errors.append(f"{TEMPLATES_DIR / name}: missing table header {header!r}")

    templates_dir = root / TEMPLATES_DIR
    if templates_dir.is_dir():
        for path in sorted(templates_dir.glob("*.md")):
            if B01_RE.search(path.read_text(encoding="utf-8")):
                errors.append(f"{TEMPLATES_DIR / path.name}: template must not contain b01 link")

    return errors


CHECKS = [
    ("frontmatter", check_frontmatter),
    ("links", check_links),
    ("sections", check_sections),
    ("templates", check_templates),
]


def validate(root: Path) -> list[str]:
    errors = []
    for name, check in CHECKS:
        try:
            found = check(root)
        except (OSError, KeyError, ValueError, TypeError) as exc:
            found = [f"{name}: {type(exc).__name__}: {exc}"]
        errors.extend(found)
        print(f"{'FAIL' if found else 'ok  '} {name}")
    return errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parent.parent)
    args = parser.parse_args(argv)
    errors = validate(args.root.resolve())
    for error in errors:
        print(f"  - {error}")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
