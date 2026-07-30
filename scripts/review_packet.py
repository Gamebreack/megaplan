#!/usr/bin/env python3
"""Build the operator's review packet for a B-item.

Deterministic and offline: no network, no LLM, no verdict. It reports what the
item claims, what megaplan observed, what actually changed, and where the two
disagree. Exit 1 when the Gaps section is non-empty.
"""
import os
import re
import subprocess
import sys

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

from _mdparse import (  # noqa: E402
    extract_id,
    parse_markdown_section,
    parse_metadata_table,
    parse_metadata_table_stripped,
)
from verify_workflow import (  # noqa: E402
    evaluate_target_paths,
    load_workflow_state,
    parse_target_paths,
)

# Bookkeeping every item touches. Their presence in a diff is not a claim about
# scope, so they are never flagged as changed-outside-Target.
# The plan tree itself, in any `docs/megaplan/` in the repo. Every item edits it,
# so its presence in a diff is not a claim about scope. Deliberately *not*
# exhaustive over `docs/megaplan/`: `adr/` and `glossary.md` are deliverables and
# stay flagged. Matched as substrings so nested trees (examples/) are covered too.
BOOKKEEPING = (
    "docs/megaplan/backlog.md",
    "docs/megaplan/megaplan.md",
    "docs/megaplan/.workflow-state.json",
    "docs/megaplan/backlog-items/",
    "docs/megaplan/cycles/",
)
_PATH_TOKEN = re.compile(r"[\w./-]+\.[A-Za-z0-9]{1,5}")


def _git(repo_root, *args):
    result = subprocess.run(
        ["git", *args], cwd=repo_root, capture_output=True, text=True
    )
    return result.stdout if result.returncode == 0 else ""


def _item_commits(repo_root, item_id):
    """Commits whose subject names `item_id`, oldest first.

    The one-commit-per-B-item rule (D-B10) makes the subject an authoritative
    label, so this is the item's own diff. Deviation from the spec's literal
    `<recorded_at_commit>..HEAD`, recorded in D-B6's Notes: that range also
    contains every *other* item committed in between.
    """
    out = []
    for line in _git(repo_root, "log", "--format=%h %s").splitlines():
        if re.search(r"\(" + re.escape(item_id) + r"\)", line):
            out.append(line.split()[0])
    return list(reversed(out))


def _scope_bullets(scope):
    """Checkbox bullets, with wrapped continuation lines folded into the bullet."""
    bullets = []
    for line in scope.splitlines():
        if re.match(r"^\s*-\s*\[", line):
            bullets.append(line.strip())
        elif bullets and line.startswith((" ", "\t")) and line.strip():
            bullets[-1] += " " + line.strip()
    return bullets


def _declared_paths(target_val):
    """`Target` paths with any `-` deletion prefix and backticks removed."""
    out = []
    for raw in parse_target_paths(target_val):
        cleaned = raw[1:] if raw.startswith("-") else raw
        cleaned = cleaned.strip().strip("`").strip().rstrip("/")
        if cleaned:
            out.append(cleaned)
    return out


def _is_declared(path, declared, item_path):
    if path == item_path or path == "SPEC.md":
        return True
    if any(marker in path for marker in BOOKKEEPING):
        return True
    return any(path == d or path.startswith(d + "/") for d in declared)


def build_review_packet(b_item_path, repo_root, format_md=False):
    """Return `(packet_text, gaps)`. `gaps` is empty when the item is clean."""
    if not os.path.exists(b_item_path):
        return f"Error: {b_item_path} does not exist.", ["File not found"]

    with open(b_item_path, "r", encoding="utf-8") as f:
        content = f.read()

    # `Target` must be read as authored — the emphasis-stripped variant mangles
    # every snake_case path (bug D-B6.B1). Status is emphasis-insensitive.
    meta = parse_metadata_table(content)
    status = parse_metadata_table_stripped(content).get("status", "").lower()
    item_id = extract_id(content, b_item_path)

    sections = []
    gaps = []

    # --- Claims ---
    outcome = parse_markdown_section(content, "Outcome") or ""
    scope = parse_markdown_section(content, "Scope") or ""
    criteria = (
        parse_markdown_section(content, "Verification & Acceptance Criteria")
        or parse_markdown_section(content, "Acceptance criteria")
        or ""
    )
    sections.append(
        f"## Claims\n\n**Status:** {status}\n**Outcome:** {outcome.strip()}\n"
    )

    if scope.strip():
        sections.append(f"### Scope\n{scope.strip()}\n")
    else:
        gaps.append("Missing ## Scope section")

    if criteria.strip():
        sections.append(f"### Acceptance Criteria\n{criteria.strip()}\n")
    else:
        gaps.append("Missing ## Verification & Acceptance Criteria section")

    target_val = meta.get("target", "")
    sections.append(f"**Target:** {target_val or '—'}\n")

    # --- Evidence ---
    sections.append("## Evidence\n")
    state = load_workflow_state(repo_root)
    entry = state.get(item_id)
    if entry:
        sections.append(
            f"**Workflow state:** step={entry.get('step')}, "
            f"verification={entry.get('verification')}"
        )
        if entry.get("test_cmd"):
            sections.append(f"**Test command:** `{entry['test_cmd']}`")
        if entry.get("failing"):
            sections.append(
                f"**Failing tests at red:** {', '.join(entry['failing'])}"
            )
    else:
        sections.append(
            f"**Workflow state:** No `.workflow-state.json` entry for {item_id}"
        )
        gaps.append(f"No .workflow-state.json entry for {item_id}")

    # --- Diff: git diff --stat over the item's own window ---
    sections.append("\n## Diff\n")
    base = (entry or {}).get("recorded_at_commit") or (entry or {}).get("sha")
    commits = _item_commits(repo_root, item_id)
    changed, stats = [], []
    if commits:
        sections.append(f"**Commits naming {item_id}:** {', '.join(commits)}\n")
        for sha in commits:
            stats.append(_git(repo_root, "diff", "--stat", f"{sha}~1..{sha}").strip())
            changed += _git(
                repo_root, "diff", "--name-only", f"{sha}~1..{sha}"
            ).splitlines()
    elif base:
        # Not yet committed: everything since the item entered document (pre).
        sections.append(f"**Range:** `{base}..HEAD` (uncommitted work in progress)\n")
        stats.append(_git(repo_root, "diff", "--stat", f"{base}..HEAD").strip())
        changed += _git(repo_root, "diff", "--name-only", f"{base}..HEAD").splitlines()
    else:
        sections.append(
            "(no commit names this item and no `recorded_at_commit` on record — "
            "cannot bound the item's diff)"
        )
    changed = sorted({p for p in changed if p})
    sections.append("```\n" + ("\n".join(s for s in stats if s) or "(no changes)") + "\n```")

    # The Test plan names files too, and it is just as much the item's own
    # declaration as `Target` is, so a file it names is not an undeclared change.
    plan_section = parse_markdown_section(content, "Test plan") or ""
    declared = _declared_paths(target_val) + _PATH_TOKEN.findall(plan_section)
    item_rel = os.path.relpath(
        os.path.realpath(b_item_path), os.path.realpath(repo_root)
    ).replace(os.sep, "/")
    undeclared = [p for p in changed if not _is_declared(p, declared, item_rel)]
    if undeclared:
        sections.append(
            "\n**Changed but not in `Target`:** " + ", ".join(undeclared)
        )
        for path in undeclared:
            gaps.append(f"Changed file not listed in Target: {path}")

    # --- Checks ---
    sections.append("\n## Checks\n")
    for label, section in (("Scope", scope), ("Criteria", criteria)):
        unchecked = [
            line.strip()
            for line in section.splitlines()
            if re.match(r"^\s*-\s*\[\s*\]", line)
        ]
        for line in unchecked:
            gaps.append(f"Unchecked {label}: {line}")
        sections.append(
            f"**Unchecked {label} boxes:** {len(unchecked)}"
            if unchecked
            else f"**{label} boxes:** All checked ✓"
        )

    target_errors, target_warnings = evaluate_target_paths(
        repo_root, target_val, item_id
    )
    for err in target_errors:
        path = err.rsplit(": ", 1)[-1]
        if "should have been deleted" in err:
            gaps.append(f"Target path should have been deleted but still exists: {path}")
        else:
            gaps.append(f"Target path missing: {path}")
    if target_errors:
        sections.append("**Target paths:** " + "; ".join(target_errors))
    elif declared:
        sections.append("**Target paths:** All present ✓")
    else:
        sections.append("**Target paths:** None declared")
    for warning in target_warnings:
        sections.append(f"**{warning}**")

    # Scope bullets with no matching Test plan row. A bullet naming
    # `scripts/x.py` counts as covered by a row naming `tests/test_x.py`, so the
    # basename stem of every path token is a candidate as well as the token.
    test_plan = plan_section.lower()
    for bullet in _scope_bullets(scope):
        words = re.findall(r"[\w./-]{4,}", bullet.lower())
        words += [
            os.path.splitext(os.path.basename(w))[0] for w in words if "/" in w
        ]
        if words and not any(w in test_plan for w in words):
            gaps.append(f"Scope bullet with no Test plan row: {bullet}")

    # --- Gaps ---
    sections.append("\n## Gaps\n")
    sections.extend(f"- {g}" for g in gaps) if gaps else sections.append(
        "None — item is clean."
    )

    packet = "\n".join(sections)
    if format_md:
        packet = f"# Review Packet: {item_id}\n\n{packet}"
    return packet, gaps


def main():
    import argparse

    parser = argparse.ArgumentParser(
        description="Generate review packet for a B-item"
    )
    parser.add_argument("b_item_path", help="Path to B-item detail file")
    parser.add_argument("--project-dir", default=".", help="Project root directory")
    parser.add_argument(
        "--format", choices=["text", "md"], default="text", help="Output format"
    )
    args = parser.parse_args()

    packet, gaps = build_review_packet(
        args.b_item_path, args.project_dir, format_md=(args.format == "md")
    )
    print(packet)
    return 1 if gaps else 0


if __name__ == "__main__":
    sys.exit(main())
