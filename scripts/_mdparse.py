#!/usr/bin/env python3
"""Shared markdown-parsing helpers for the Megaplan scripts.

Previously `parse_markdown_section` / `parse_metadata_table` / `extract_id` /
`find_repo_root` were copied into compile_spec.py, verify_workflow.py and
validate_backlog.py. They now live here so there is a single source of truth.

Behavior is preserved verbatim for the existing callers. The only additions are
opt-in (`warn=True`) stderr warnings on a missed section lookup and a
`parse_front_matter` helper for YAML-ish front matter.
"""
import os
import re
import sys


def find_repo_root(start=None):
    """Walk upward from `start` (default: cwd) until a repo marker is found.

    Returns the realpath of the directory containing the marker.

    Prefers `.git` over `AGENTS.md`. Skips markers that are themselves
    symlinks (conservative defense against dangling or misleading links).
    Raises ``FileNotFoundError`` when no marker is found in any parent
    (fail closed — no more fallback to ``os.getcwd()``).

    compile_spec.py historically started from the script directory; the other
    scripts started from the current working directory. Pass `start` explicitly
    to preserve each caller's original behavior.
    """
    if start is None:
        start = os.getcwd()
    current = os.path.realpath(start)
    while current != os.path.dirname(current):
        # Check .git first (preferred marker — stronger signal).
        git_candidate = os.path.join(current, ".git")
        if os.path.exists(git_candidate) and not os.path.islink(git_candidate):
            return current

        # Check AGENTS.md.
        agents_candidate = os.path.join(current, "AGENTS.md")
        if os.path.exists(agents_candidate) and not os.path.islink(agents_candidate):
            return current

        current = os.path.dirname(current)
    raise FileNotFoundError(
        f"No repo marker (.git or AGENTS.md) found in any parent of "
        f"{os.path.realpath(start)}"
    )


def parse_markdown_section(content, section_name, warn=False):
    """Extract the body of a markdown section identified by heading name.

    Returns "" when the section is absent. Set `warn=True` to emit a stderr
    warning on a miss (useful for scanners that touch many file shapes);
    existing callers keep `warn=False` so their output is unchanged.
    """
    lines = content.split("\n")
    section_lines = []
    in_section = False
    in_code_block = False
    section_level = None

    for line in lines:
        if line.strip().startswith("```"):
            in_code_block = not in_code_block

        if not in_code_block:
            match = re.match(r"^(#+)\s+(.+)$", line)
            if match:
                level = len(match.group(1))
                name = match.group(2).strip()
                name_clean = re.sub(r"[*_`]", "", name).strip().lower()

                if name_clean == section_name.lower():
                    in_section = True
                    section_level = level
                    continue
                elif in_section and level <= section_level:
                    break

        if in_section:
            section_lines.append(line)

    if in_section:
        return "\n".join(section_lines).strip()

    if warn:
        print(
            f"warning: markdown section '{section_name}' not found", file=sys.stderr
        )
    return ""


def parse_metadata_table(content, strip_emphasis=False):
    """Parse the `## Metadata` pipe-table into a dict.

    Values are returned **as authored** — this is the safe default. Field *names*
    are always normalised (lowercased, emphasis removed) because they are keys.

    Stripping `*`, `_` and backticks from *values* corrupts anything where `_` is
    significant: `scripts/validate_backlog.py` becomes
    `scripts/validatebacklog.py`. That mangling caused D-B4.B1 and then D-B6.B1,
    so it is no longer what a caller gets by accident. Ask for it by name via
    `parse_metadata_table_stripped` when emphasis really is noise (statuses,
    workflow steps) and the value can never be a path, command or filename.
    """
    lines = content.split("\n")
    in_metadata = False
    in_code_block = False
    metadata = {}

    for line in lines:
        if line.strip().startswith("```"):
            in_code_block = not in_code_block
        if in_code_block:
            continue
        match = re.match(r"^(#+)\s+(.+)$", line)
        if match:
            name = re.sub(r"[*_`]", "", match.group(2).strip()).lower()
            if name == "metadata":
                in_metadata = True
                continue
            elif in_metadata:
                break
        if in_metadata and line.strip().startswith("|"):
            cells = [c.strip() for c in line.strip().split("|")[1:-1]]
            if len(cells) >= 2:
                field = re.sub(r"[*_`]", "", cells[0]).strip().lower()
                value = cells[1].strip()
                if strip_emphasis:
                    value = re.sub(r"[*_`]", "", value).strip()
                if field not in ("field",) and not re.match(r"^:?-+:?$", field):
                    metadata[field] = value

    return metadata


def parse_metadata_table_stripped(content):
    """`parse_metadata_table` with markdown emphasis removed from the values.

    Never use this for a value where `_` is significant — paths, commands, IDs,
    filenames. See `parse_metadata_table`.
    """
    return parse_metadata_table(content, strip_emphasis=True)


def parse_detail_metadata_text(content):
    """Parse a detail file's Metadata section from text content, lowercasing values."""
    metadata_table = parse_markdown_section(content, "Metadata")
    if not metadata_table:
        return {}

    result = {}
    for line in metadata_table.split("\n"):
        line_str = line.strip()
        if line_str.startswith("|"):
            cells = [c.strip() for c in line_str.split("|")[1:-1]]
            if len(cells) >= 2:
                field = re.sub(r"[*_`]", "", cells[0]).strip().lower()
                value = re.sub(r"[*_`]", "", cells[1]).strip()
                if field == "field" or re.match(r"^:-*-*|-*-*:-*|-*-*$", field):
                    continue
                result[field] = value.lower()
    return result


def parse_detail_metadata(detail_path):
    """Parse a detail file's Metadata table, lowercasing values.

    Distinct from `parse_metadata_table`: this reads from a path, extracts the
    Metadata section first, and lowercases values (validate_backlog.py relies on
    the lowercasing for status/workflow-step comparisons). It also strips markdown
    emphasis, so — like `parse_metadata_table_stripped` — it must never be used to
    read a path, command, ID or filename.
    """
    if not os.path.exists(detail_path):
        return {}
    with open(detail_path, "r", encoding="utf-8") as f:
        content = f.read()
    return parse_detail_metadata_text(content)


def parse_backlog_index_text(content):
    """Parse the `## Index` section of backlog.md into {item_id: status} dict."""
    index_table = parse_markdown_section(content, "Index")
    if not index_table:
        return {}
    out = {}
    for line in index_table.split("\n"):
        line_str = line.strip()
        if not line_str.startswith("|"):
            continue
        cells = [c.strip() for c in line_str.split("|")[1:-1]]
        if len(cells) < 4:
            continue
        item_id = re.sub(r"[*_`]", "", cells[0]).strip()
        link = re.match(r"^\[([^\]]+)\]\(", item_id)
        if link:
            item_id = link.group(1).strip()
        status = re.sub(r"[*_`]", "", cells[2]).strip().lower()
        if item_id.lower() == "id" or re.match(r"^:-*-*|-*-*:-*|-*-*$", item_id):
            continue
        out[item_id] = status
    return out


def extract_id(content, filepath):
    """Return the B-item/Bug ID from the h1 title, falling back to the filename."""
    title_match = re.search(r"^#\s+(.+)$", content, re.MULTILINE)
    if title_match:
        title = title_match.group(1).strip()
        id_match = re.match(
            r"^([a-zA-Z0-9]+-B[0-9]+(?:\.B[0-9]+)?)", re.sub(r"[*_`]", "", title)
        )
        if id_match:
            return id_match.group(1)
    return os.path.splitext(os.path.basename(filepath))[0]


def parse_front_matter(content):
    """Parse a leading YAML-ish front-matter block (`---` … `---`).

    Supports a small subset: `key: value` and
    `key: [a, b, c]` inline lists. stdlib only — no external YAML dependency,
    matching the repo's zero-dependency posture. Returns ({}, content) when no
    front-matter block is present, otherwise (metadata_dict, remaining_body).
    """
    if not content.startswith("---"):
        return {}, content

    lines = content.split("\n")
    if lines[0].strip() != "---":
        return {}, content

    meta = {}
    end_idx = None
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            end_idx = i
            break
        line = lines[i]
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        m = re.match(r"^([A-Za-z0-9_-]+)\s*:\s*(.*)$", line)
        if not m:
            continue
        key = m.group(1).strip().lower()
        raw = m.group(2).strip()
        if raw.startswith("[") and raw.endswith("]"):
            inner = raw[1:-1].strip()
            items = [x.strip().strip("'\"") for x in inner.split(",") if x.strip()]
            meta[key] = items
        else:
            meta[key] = raw.strip("'\"")

    if end_idx is None:
        # No closing delimiter — treat as a normal document, not front-matter.
        return {}, content

    body = "\n".join(lines[end_idx + 1 :])
    return meta, body
