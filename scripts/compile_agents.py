#!/usr/bin/env python3
"""Compile `AGENTS.md` from the agent-marked sections of `docs/methodology.md`.

`AGENTS.md` is a build artifact, not an authored file. `docs/methodology.md` is
the single authored source; every heading-delimited section in it declares its
audience with exactly one marker pair:

    <!-- agent -->  … <!-- /agent -->    reaches AGENTS.md
    <!-- human -->  … <!-- /human -->    stays in methodology.md

Unmarked prose is a compile error, so new content cannot silently miss the
agent. Rationale, trade-offs, history and onboarding narrative belong in
`<!-- human -->`: a rule's justification is a ready-made argument for its own
exception, and the agent copy carries imperatives and commands only.

Usage: python scripts/compile_agents.py [--check]
"""
import argparse
import os
import re
import sys

BANNER = "<!-- generated from docs/methodology.md — do not edit -->"

AGENT_OPEN, AGENT_CLOSE = "<!-- agent -->", "<!-- /agent -->"
HUMAN_OPEN, HUMAN_CLOSE = "<!-- human -->", "<!-- /human -->"

# The source doc, relative to the repo root. The framework repo keeps it at
# docs/; a bootstrapped project gets it at docs/megaplan/.
METHODOLOGY_CANDIDATES = ["docs/methodology.md", "docs/megaplan/methodology.md"]

_HEADING_RE = re.compile(r"^(#{1,6})\s+(.*)$")
_COMMENT_RE = re.compile(r"^<!--.*-->$")
# A thematic break separates sections; it belongs to no audience.
_BREAK_RE = re.compile(r"^(-{3,}|\*{3,}|_{3,})$")


class MarkupError(ValueError):
    """Raised when a section is unmarked or carries more than one marker."""


def _split_sections(text):
    """Split `text` into [(level, heading_line, title, body_lines)].

    A section runs from one heading line to the next heading of any level.
    Content before the first heading becomes a level-0 section whose heading
    line is None. Fenced code blocks never yield headings.
    """
    sections = [(0, None, "(preamble)", [])]
    in_fence = False
    for line in text.splitlines():
        if line.lstrip().startswith("```"):
            in_fence = not in_fence
        match = None if in_fence else _HEADING_RE.match(line)
        if match:
            sections.append((len(match.group(1)), line, match.group(2).strip(), []))
        else:
            sections[-1][3].append(line)
    # A leading block that is only blank lines and HTML comments is document
    # metadata (e.g. a version stamp), not prose: it needs no audience marker.
    if len(sections) > 1 and all(
        not line.strip() or _COMMENT_RE.match(line.strip()) for line in sections[0][3]
    ):
        sections.pop(0)
    return sections


def _is_prose(line):
    """True when `line` is content that must declare an audience."""
    stripped = line.strip()
    return bool(stripped) and not _BREAK_RE.match(stripped)


def _classify(title, body_lines):
    """Return ("agent"|"human"|None, content_lines) for one section body.

    None means the body is blank — a heading that only introduces subsections.
    Raises MarkupError on unmarked prose or on more than one marker.
    """
    opens = [
        (kind, i)
        for i, line in enumerate(body_lines)
        for kind, token in (("agent", AGENT_OPEN), ("human", HUMAN_OPEN))
        if line.strip() == token
    ]
    if len(opens) > 1:
        raise MarkupError(
            f"section '{title}' carries {len(opens)} markers — exactly one of "
            f"{AGENT_OPEN} / {HUMAN_OPEN} is allowed per section"
        )
    if not opens:
        if any(_is_prose(line) for line in body_lines):
            raise MarkupError(
                f"unmarked content under '{title}' — wrap the section body in "
                f"{AGENT_OPEN} … {AGENT_CLOSE} or {HUMAN_OPEN} … {HUMAN_CLOSE}"
            )
        return None, []

    kind, start = opens[0]
    close = AGENT_CLOSE if kind == "agent" else HUMAN_CLOSE
    end = None
    for i in range(start + 1, len(body_lines)):
        if body_lines[i].strip() == close:
            end = i
            break
    if end is None:
        raise MarkupError(f"section '{title}' opens {kind} but never closes it")

    outside = body_lines[:start] + body_lines[end + 1:]
    if any(_is_prose(line) for line in outside):
        raise MarkupError(
            f"content outside the marker in section '{title}' — the whole body "
            "must be inside one marker pair"
        )
    return kind, body_lines[start + 1 : end]


def compile_agents(methodology_text):
    """Return the `AGENTS.md` content for `methodology_text`.

    Deterministic, offline, no dependencies. A heading is emitted when its own
    body is agent-marked or when any nested section below it is.
    """
    sections = _split_sections(methodology_text)
    classified = [
        (level, heading, title, *_classify(title, body))
        for level, heading, title, body in sections
    ]

    keep = [False] * len(classified)
    for i, (level, _, _, kind, _) in enumerate(classified):
        if kind != "agent":
            continue
        keep[i] = True
        for j in range(i - 1, -1, -1):  # mark the enclosing headings
            if classified[j][0] < level:
                keep[j] = True
                level = classified[j][0]
                if level == 0:
                    break

    out = [BANNER]
    for i, (_, heading, _, kind, content) in enumerate(classified):
        if not keep[i]:
            continue
        if heading is not None:
            out += ["", heading]
        if kind == "agent":
            out += content
    return "\n".join(out).rstrip("\n") + "\n"


def find_methodology(repo_root):
    """Return the path to the authored methodology doc, or None."""
    for rel in METHODOLOGY_CANDIDATES:
        candidate = os.path.join(repo_root, *rel.split("/"))
        if os.path.exists(candidate):
            return candidate
    return None


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--repo-root",
        default=None,
        help="Project root (default: the parent of this script's directory).",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Exit non-zero if AGENTS.md differs from the generated output.",
    )
    args = parser.parse_args(argv)

    repo_root = args.repo_root or os.path.dirname(
        os.path.dirname(os.path.abspath(__file__))
    )
    # In a bootstrapped project the scripts live at scripts/megaplan/, one
    # level deeper than in the framework repo.
    if find_methodology(repo_root) is None:
        repo_root = os.path.dirname(repo_root)

    methodology = find_methodology(repo_root)
    if methodology is None:
        print(
            "Error: no methodology.md found at "
            + " or ".join(METHODOLOGY_CANDIDATES),
            file=sys.stderr,
        )
        return 1

    with open(methodology, "r", encoding="utf-8") as f:
        source = f.read()
    try:
        generated = compile_agents(source)
    except MarkupError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1

    agents_path = os.path.join(repo_root, "AGENTS.md")
    if args.check:
        current = ""
        if os.path.exists(agents_path):
            with open(agents_path, "r", encoding="utf-8") as f:
                current = f.read()
        if current != generated:
            print(
                "AGENTS.md is stale — run python scripts/compile_agents.py",
                file=sys.stderr,
            )
            return 1
        print("AGENTS.md is current.")
        return 0

    with open(agents_path, "w", encoding="utf-8") as f:
        f.write(generated)
    print(f"Compiled '{os.path.relpath(methodology, repo_root)}' -> 'AGENTS.md'")
    return 0


if __name__ == "__main__":
    sys.exit(main())
