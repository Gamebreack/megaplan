#!/usr/bin/env python3
import argparse
import os
import re
import subprocess
import sys

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from _mdparse import (
    parse_backlog_index_text,
    parse_detail_metadata,
    parse_detail_metadata_text,
    parse_markdown_section,
)

try:
    import verify_workflow
except ImportError:
    verify_workflow = None


def parse_id_parts(item_id):
    match = re.match(r"^([a-zA-Z0-9]+)-B([0-9]+)(?:\.B[0-9]+)?$", item_id)
    if match:
        cycle = match.group(1)
        num = int(match.group(2))
        return cycle, num
    return None, None


def cycle_key(cycle_name):
    parts = []
    for idx, part in enumerate(re.split(r"(\d+)", cycle_name)):
        if idx % 2 == 0:
            parts.append(part.upper())
        else:
            parts.append(int(part))
    return tuple(parts)


def parse_backlog_index(backlog_path):
    if not os.path.exists(backlog_path):
        print(f"Error: Backlog file not found at '{backlog_path}'", file=sys.stderr)
        sys.exit(1)

    with open(backlog_path, "r", encoding="utf-8") as f:
        lines = f.readlines()

    in_index = False
    headers = None
    items = []

    for line in lines:
        line_str = line.strip()
        if line_str.startswith("#"):
            if re.match(r"^##+\s+Index", line_str, re.IGNORECASE):
                in_index = True
                continue
            elif in_index:
                in_index = False

        if in_index:
            if line_str.startswith("|"):
                cells = [c.strip() for c in line_str.split("|")[1:-1]]
                if not cells:
                    continue
                if all(re.match(r"^:-*-*|-*-*:-*|-*-*$", cell) for cell in cells):
                    continue
                if headers is None:
                    headers = [c.lower() for c in cells]
                else:
                    item = {}
                    for i, head in enumerate(headers):
                        if i < len(cells):
                            item[head] = cells[i]
                    if "id" in item and item["id"]:
                        clean_id = re.sub(r"[*_`]", "", item["id"]).strip()
                        # Extract ID from markdown link if present
                        link_match = re.match(r"^\[([^\]]+)\]\(([^\)]+)\)$", clean_id)
                        if link_match:
                            clean_id = link_match.group(1).strip()

                        # Ignore placeholder or empty lines
                        if clean_id in ["", "—", "-"]:
                            continue

                        item["id"] = clean_id
                        if "status" in item and item["status"]:
                            item["status"] = re.sub(
                                r"[*_`]", "", item["status"]
                            ).strip()
                        items.append(item)

    if headers is None or "id" not in headers or "status" not in headers:
        print(
            "Error: Could not find a valid backlog table index with 'ID' and 'Status' columns.",
            file=sys.stderr,
        )
        sys.exit(1)

    if "depends on" not in headers:
        print(
            "Warning: 'Depends on' column is missing from backlog table index. Dependency validation will be skipped.",
            file=sys.stderr,
        )

    return items


def parse_detail_status(detail_path):
    metadata = parse_detail_metadata(detail_path)
    return metadata.get("status")


def validate_glossary(project_root, allow_empty=False):
    errors = []
    glossary_map_path = os.path.join(
        project_root, "docs", "megaplan", "glossary-map.md"
    )
    glossary_files = []
    if os.path.exists(glossary_map_path):
        with open(glossary_map_path, "r", encoding="utf-8") as f:
            content = f.read()

        headers = None
        for line in content.split("\n"):
            line_str = line.strip()
            if line_str.startswith("|"):
                cells = [c.strip() for c in line_str.split("|")[1:-1]]
                if not cells or all(
                    re.match(r"^:-*-*|-*-*:-*|-*-*$", cell) for cell in cells
                ):
                    continue
                if headers is None:
                    headers = [c.lower() for c in cells]
                else:
                    item = {}
                    for i, head in enumerate(headers):
                        if i < len(cells):
                            item[head] = cells[i]
                    file_col = next(
                        (item[k] for k in item if "file" in k or "path" in k), None
                    )
                    if file_col:
                        # Keep `_`: this is a path, and stripping it as emphasis
                        # turned glossary_billing.md into glossarybilling.md
                        # (D-B6.B1, the third instance of that bug).
                        clean_file = re.sub(r"[*`]", "", file_col).strip()
                        link_match = re.match(r"^\[([^\]]+)\]\(([^\)]+)\)$", clean_file)
                        if link_match:
                            clean_file = link_match.group(2).strip()
                        glossary_files.append(clean_file)
        if not glossary_files:
            errors.append("glossary-map.md exists but defines no glossary files.")
    else:
        glossary_files.append("docs/megaplan/glossary.md")

    for rel_path in glossary_files:
        full_path = os.path.join(project_root, rel_path)
        if not os.path.exists(full_path):
            errors.append(f"Glossary file '{rel_path}' not found.")
            continue

        with open(full_path, "r", encoding="utf-8") as f:
            content = f.read()

        terms_section = parse_markdown_section(content, "Terms")
        if not terms_section:
            errors.append(f"Glossary '{rel_path}' is missing a '## Terms' section.")
            continue

        headers = None
        terms_found = 0
        for line in terms_section.split("\n"):
            line_str = line.strip()
            if line_str.startswith("|"):
                cells = [c.strip() for c in line_str.split("|")[1:-1]]
                if not cells or all(
                    re.match(r"^:-*-*|-*-*:-*|-*-*$", cell) for cell in cells
                ):
                    continue
                if headers is None:
                    headers = [c.lower() for c in cells]
                    if "term" not in headers or "definition" not in headers:
                        errors.append(
                            f"Glossary '{rel_path}' 'Terms' table must contain 'Term' and 'Definition' columns."
                        )
                else:
                    if len(cells) >= 2:
                        term = re.sub(r"[*_`]", "", cells[0]).strip()
                        definition = re.sub(r"[*_`]", "", cells[1]).strip()
                        if term and term not in ("", "—", "-"):
                            if not definition or definition in ("", "—", "-"):
                                errors.append(
                                    f"Glossary term '{term}' in '{rel_path}' is declared but has no definition."
                                )
                            terms_found += 1

        if not errors and terms_found == 0:
            if allow_empty:
                sys.stderr.write(f"Notice: Glossary '{rel_path}' contains no terms yet.\n")
            else:
                errors.append(f"Glossary '{rel_path}' contains no terms.")

    return errors


# Directories that never contain a project's own megaplan tree.
SKIP_DIRS = {
    ".git",
    "node_modules",
    ".venv",
    "venv",
    "env",
    "__pycache__",
    ".tox",
    ".mypy_cache",
    ".pytest_cache",
    ".ruff_cache",
    "site-packages",
    "dist",
    "build",
}


def discover_backlog_trees(repo_root):
    """Return every project root under `repo_root` holding docs/megaplan/backlog.md.

    Sorted, deduplicated, real paths. `SKIP_DIRS` are pruned so vendored or
    cached copies are never validated.
    """
    found = set()
    repo_root = os.path.realpath(repo_root)
    for dirpath, dirnames, filenames in os.walk(repo_root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        if "backlog.md" not in filenames:
            continue
        head, megaplan = os.path.split(dirpath)
        project, docs = os.path.split(head)
        if megaplan == "megaplan" and docs == "docs":
            found.add(os.path.realpath(project))
    return sorted(found)


# --------------------------------------------------------------------------- #
# commit-msg gate: one B-item per commit
# --------------------------------------------------------------------------- #

ITEM_ID = r"[a-zA-Z0-9]+-B[0-9]+(?:\.B[0-9]+)?"
COMMIT_MSG_RE = re.compile(
    r"^[a-z]+(?:\([^)]*\))?!?\((" + ITEM_ID + r")\):\s+\S"
    r"|^[a-z]+\((" + ITEM_ID + r")\):\s+\S"
)
SKIP_TOKEN = "[megaplan skip]"
BYPASS_LOG_REL = os.path.join("docs", "megaplan", ".hook-bypass.log")
COMMIT_MSG_FORMAT_HINT = (
    "commit-msg: a commit that changes B-item status must be titled "
    "`<type>(<ID>): <summary>` — e.g. `feat(D-B1): add the thing`."
)
# A brand-new row/file at anything other than `pending` is a status declaration.
_INITIAL_STATUSES = {"pending", "—", "-", ""}


def _git_out(repo_root, *args):
    result = subprocess.run(
        ["git", *args], cwd=repo_root, capture_output=True, text=True, timeout=60
    )
    return result.stdout if result.returncode == 0 else ""


def _row_statuses(diff, sign):
    """Map ID -> status for every `sign`-prefixed backlog index row in `diff`."""
    out = {}
    for line in diff.splitlines():
        if not line.startswith(sign) or line.startswith(sign * 2):
            continue
        cells = [c.strip() for c in line[1:].split("|")]
        if len(cells) < 4:
            continue
        item_id = re.sub(r"[*_`]", "", cells[1]).strip()
        link = re.match(r"^\[([^\]]+)\]\(", item_id)
        if link:
            item_id = link.group(1).strip()
        if re.fullmatch(ITEM_ID, item_id):
            out[item_id] = re.sub(r"[*_`]", "", cells[3]).strip().lower()
    return out


def staged_backlog_paths(repo_root):
    """Staged paths that are a backlog index or a B-item detail file."""
    names = _git_out(repo_root, "diff", "--cached", "--name-only").splitlines()
    return [
        n
        for n in names
        if n.endswith("docs/megaplan/backlog.md")
        or ("docs/megaplan/backlog-items/" in n and n.endswith(".md"))
    ]


def staged_status_changes(repo_root):
    """Return the set of B-item IDs whose status changes in the staged diff."""
    changed = set()

    index_path = os.path.join("docs", "megaplan", "backlog.md")
    staged_index = _git_out(repo_root, "show", f":0:{index_path}")
    head_index = _git_out(repo_root, "show", f"HEAD:{index_path}")
    staged_rows = parse_backlog_index_text(staged_index) if staged_index else {}
    head_rows = parse_backlog_index_text(head_index) if head_index else {}

    for item_id, status in staged_rows.items():
        if item_id in head_rows:
            if head_rows[item_id] != status:
                changed.add(item_id)
        elif status not in _INITIAL_STATUSES:
            changed.add(item_id)

    for path in staged_backlog_paths(repo_root):
        if not ("docs/megaplan/backlog-items/" in path and path.endswith(".md")):
            continue
        item_id = os.path.splitext(os.path.basename(path))[0]
        if not re.fullmatch(ITEM_ID, item_id):
            continue
        staged_content = _git_out(repo_root, "show", f":0:{path}")
        head_content = _git_out(repo_root, "show", f"HEAD:{path}")
        staged_meta = parse_detail_metadata_text(staged_content) if staged_content else {}
        head_meta = parse_detail_metadata_text(head_content) if head_content else {}
        new_status = staged_meta.get("status")
        old_status = head_meta.get("status")
        if new_status is not None and (old_status != new_status) and (old_status is not None or new_status not in _INITIAL_STATUSES):
            changed.add(item_id)

    return changed


def _requests_skip(title, message):
    """True when the message *asks* to bypass the gate.

    The token is a directive, not a substring: it counts in the subject line or
    alone on a line of its own. Prose that merely mentions `[megaplan skip]` —
    a commit documenting the escape hatch, for instance — does not bypass it.
    """
    if SKIP_TOKEN in title:
        return True
    return any(line.strip() == SKIP_TOKEN for line in message.splitlines())


def _record_bypass(repo_root, message, hook="commit-msg"):
    """Append the bypass to `docs/megaplan/.hook-bypass.log`.

    One ledger for both hatches. `hook` names which gate was skipped, so a
    reader can tell a message-format bypass from a validation bypass.
    """
    log_path = os.path.join(repo_root, BYPASS_LOG_REL)
    try:
        os.makedirs(os.path.dirname(log_path), exist_ok=True)
        head = _git_out(repo_root, "rev-parse", "--short", "HEAD").strip() or "unknown"
        lines = message.strip().splitlines()
        summary = lines[0] if lines else "(no message)"
        with open(log_path, "a", encoding="utf-8") as f:
            f.write(f"{head}\t{hook}\t{SKIP_TOKEN}\t{summary}\n")
    except OSError:
        pass  # never block a commit because the log could not be written
    return log_path


def check_commit_msg(msg_path, repo_root="."):
    """The `commit-msg` gate. Returns a process exit code.

    A commit whose staged diff does not touch the backlog is unaffected. One that
    does must be titled `<type>(<ID>): <summary>`, must change at most one
    B-item's status, and must name that item. `[megaplan skip]` bypasses the gate
    loudly and is recorded.
    """
    try:
        with open(msg_path, "r", encoding="utf-8") as f:
            message = f.read()
    except OSError as e:
        print(f"commit-msg: could not read {msg_path}: {e}", file=sys.stderr)
        return 1

    title = next(
        (
            line
            for line in message.splitlines()
            if line.strip() and not line.lstrip().startswith("#")
        ),
        "",
    )

    if not staged_backlog_paths(repo_root):
        return 0  # not a backlog commit — out of scope by design

    if _requests_skip(title, message):
        log_path = _record_bypass(repo_root, message)
        print("", file=sys.stderr)
        print(
            "  !!  WARNING: megaplan skip — the one-commit-per-B-item gate was "
            "BYPASSED.",
            file=sys.stderr,
        )
        print(
            f"  !!  Recorded in {os.path.relpath(log_path, repo_root)}. "
            "Remove '[megaplan skip]' to enforce it.",
            file=sys.stderr,
        )
        print("", file=sys.stderr)
        return 0

    changed = staged_status_changes(repo_root)
    if not changed:
        return 0  # no status change staged — bare commit message accepted

    match = COMMIT_MSG_RE.match(title)
    if not match:
        print(COMMIT_MSG_FORMAT_HINT, file=sys.stderr)
        print(f"  got: {title!r}", file=sys.stderr)
        print(
            f"  status changes staged for: {', '.join(sorted(changed))}",
            file=sys.stderr,
        )
        print(f"  bypass with '{SKIP_TOKEN}' in the message.", file=sys.stderr)
        return 1
    named = match.group(1) or match.group(2)

    if len(changed) > 1:
        print(
            "commit-msg: this commit changes the status of "
            f"{len(changed)} B-items: {', '.join(sorted(changed))}. "
            "Split it — one B-item per commit.",
            file=sys.stderr,
        )
        print(f"  bypass with '{SKIP_TOKEN}' in the message.", file=sys.stderr)
        return 1

    if changed and named not in changed:
        print(
            f"commit-msg: the message names {named} but the staged status change "
            f"is for {', '.join(sorted(changed))}.",
            file=sys.stderr,
        )
        print(f"  bypass with '{SKIP_TOKEN}' in the message.", file=sys.stderr)
        return 1

    return 0


def validate_tree(project_root, run_verifier=False):
    """Return the list of validation errors for one megaplan tree.

    Raises SystemExit when the tree is unparseable (missing backlog.md, no
    usable index table) — the single-path caller relies on that for its
    original output, and `--all` converts it into an error string.
    """
    backlog_path = os.path.join(project_root, "docs", "megaplan", "backlog.md")
    backlog_items_dir = os.path.join(project_root, "docs", "megaplan", "backlog-items")

    if not os.path.exists(backlog_path):
        print(f"Error: Backlog file not found at '{backlog_path}'", file=sys.stderr)
        sys.exit(1)

    items = parse_backlog_index(backlog_path)
    errors = []

    if not items:
        print("Notice: No backlog items found in index table.", file=sys.stderr)

    # Validate Glossary
    glossary_errors = validate_glossary(project_root, allow_empty=(not items))
    errors.extend(glossary_errors)

    # Check for orphaned files (matching both B-item and Bug ID structures)
    all_detail_files = []
    if os.path.exists(backlog_items_dir):
        for f in os.listdir(backlog_items_dir):
            if f.endswith(".md"):
                item_id = os.path.splitext(f)[0]
                if re.match(r"^[a-zA-Z0-9]+-B[0-9]+(?:\.B[0-9]+)?$", item_id):
                    all_detail_files.append(item_id)

    indexed_ids = {item.get("id") for item in items if item.get("id")}
    for detail_id in all_detail_files:
        if detail_id not in indexed_ids:
            errors.append(
                f"Orphaned B-item: Detail file '{detail_id}.md' exists at '{os.path.join(backlog_items_dir, detail_id + '.md')}', but is not listed in the backlog index."
            )

    cycle_items = {}
    status_map = {
        item.get("id"): item.get("status", "").strip().lower()
        for item in items
        if item.get("id")
    }
    ALLOWED_STATUSES = {
        "pending",
        "in-progress",
        "review",
        "done",
        "superseded",
    }

    seen_ids = set()
    for item in items:
        item_id = item.get("id")
        index_status = item.get("status", "").strip()
        index_status = re.sub(r"[*_`]", "", index_status).strip().lower()
        if not item_id:
            continue

        # Check ID regex format
        if not re.match(r"^[a-zA-Z0-9]+-B[0-9]+(?:\.B[0-9]+)?$", item_id):
            errors.append(f"Malformed B-item ID in backlog table index: '{item_id}'")
            continue

        if item_id in seen_ids:
            errors.append(f"Duplicate B-item ID in backlog index: '{item_id}'")
        seen_ids.add(item_id)

        # Check status vocabulary in index
        if index_status not in ALLOWED_STATUSES:
            errors.append(
                f"Invalid status '{index_status}' for item {item_id} in backlog index. Allowed statuses: {sorted(ALLOWED_STATUSES)}"
            )

        detail_path = os.path.join(backlog_items_dir, f"{item_id}.md")
        if not os.path.exists(detail_path):
            errors.append(
                f"Missing B-item: {item_id} listed in index, but no detail file exists at '{detail_path}'"
            )
            continue

        detail_status = parse_detail_status(detail_path)
        if detail_status is None:
            errors.append(
                f"Invalid B-item: {item_id} exists at '{detail_path}', but has no valid status in its Metadata table"
            )
            continue

        # Check status vocabulary in detail file
        if detail_status not in ALLOWED_STATUSES:
            errors.append(
                f"Invalid status '{detail_status}' for item {item_id} in detail file. Allowed statuses: {sorted(ALLOWED_STATUSES)}"
            )

        if index_status != detail_status:
            errors.append(
                f"Status mismatch for {item_id}: index has '{index_status}', detail has '{detail_status}'"
            )

        # Validated-by gate: done requires a human-authored Validated-by
        if detail_status == "done":
            detail_meta = parse_detail_metadata(detail_path)
            validated_by = detail_meta.get("validated-by", "").strip()
            if not validated_by or validated_by in ("—", "-"):
                errors.append(
                    f"{item_id}: status is 'done' but Validated-by is empty. "
                    f"Use 'review' if the agent finished work; 'done' requires a human Validated-by line."
            )

        # Parse and check dependencies from index table if 'Depends on' column is present
        depends_on_raw = item.get("depends on", "").strip()
        dependencies = []
        if depends_on_raw and depends_on_raw not in ["—", "-", ""]:
            for part in re.split(r"[,;]+", depends_on_raw):
                clean_part = re.sub(r"[*_`]", "", part).strip()
                link_match = re.match(r"^\[([^\]]+)\]\(([^\)]+)\)$", clean_part)
                if link_match:
                    clean_part = link_match.group(1).strip()
                if re.match(r"^[a-zA-Z0-9]+-B[0-9]+(?:\.B[0-9]+)?$", clean_part):
                    dependencies.append(clean_part)
                else:
                    errors.append(
                        f"Dependency error for {item_id}: Malformed dependency ID '{clean_part}' listed."
                    )

        if index_status in ["in-progress", "done"]:
            for dep in dependencies:
                dep_status = status_map.get(dep)
                if dep_status is None:
                    if re.match(r"^[a-zA-Z0-9]+-B[0-9]+(?:\.B[0-9]+)?$", dep):
                        errors.append(
                            f"Dependency error for {item_id}: depends on '{dep}', which is not defined in the backlog index."
                        )
                elif dep_status not in ["review", "done", "superseded"]:
                    errors.append(
                        f"Dependency violation: Item {item_id} is '{index_status}', but its dependency '{dep}' is '{dep_status}' (must be 'review', 'done', or 'superseded')."
                    )

        # Validate workflow step field (Karpathy Layer enforcement)
        ALLOWED_WORKFLOW_STEPS = {
            "document-pre",
            "document (pre)",
            "red",
            "green",
            "blue",
            "document-post",
            "document (post)",
            "complete",
        }
        workflow_step = item.get("workflow step")
        if workflow_step:
            clean_step = re.sub(r"[*_`]", "", workflow_step).strip().lower()
            if (
                clean_step not in ("", "—", "-")
                and clean_step not in ALLOWED_WORKFLOW_STEPS
            ):
                errors.append(
                    f"Invalid Workflow Step '{workflow_step}' for item {item_id}. Allowed: {sorted(ALLOWED_WORKFLOW_STEPS)}"
                )

            # Check consistency with detail file
            if clean_step not in ("", "—", "-"):
                detail_metadata = parse_detail_metadata(detail_path)
                detail_workflow = detail_metadata.get("workflow step", "")
                clean_detail_step = (
                    re.sub(r"[*_`]", "", detail_workflow).strip().lower()
                )
                norm_index = (
                    clean_step.replace(" ", "-").replace("(", "").replace(")", "")
                )
                norm_detail = (
                    clean_detail_step.replace(" ", "-")
                    .replace("(", "")
                    .replace(")", "")
                )
                if norm_index != norm_detail:
                    errors.append(
                        f"Workflow step mismatch for {item_id}: index has '{clean_step}', detail has '{clean_detail_step}'"
                    )

        if index_status == "in-progress":
            detail_metadata = parse_detail_metadata(detail_path)
            detail_workflow = detail_metadata.get("workflow step", "")
            if detail_workflow in ("", "—", "-"):
                errors.append(
                    f"Workflow Step missing: Item {item_id} is in-progress but has no Workflow Step set in its detail file metadata"
                )
            else:
                spec_path = os.path.join(project_root, "SPEC.md")
                if os.path.exists(spec_path):
                    spec_mtime = os.path.getmtime(spec_path)
                    detail_mtime = os.path.getmtime(detail_path)
                    if detail_mtime > spec_mtime:
                        errors.append(
                            f"SPEC.md is stale: {item_id} was modified after SPEC.md was compiled. Re-run compile_spec.py"
                        )

                    try:
                        with open(spec_path, "r", encoding="utf-8") as sf:
                            spec_content = sf.read()
                        if os.path.basename(detail_path) not in spec_content:
                            errors.append(
                                f"SPEC.md does not correspond to the current B-item {item_id}. Re-run compile_spec.py"
                            )
                    except Exception as e:
                        errors.append(f"Could not read SPEC.md: {e}")


        # Keep track of status for cycle gating
        cycle, _ = parse_id_parts(item_id)
        if cycle:
            if cycle not in cycle_items:
                cycle_items[cycle] = []
            cycle_items[cycle].append((item_id, index_status))

    # Check cycle gating
    sorted_cycles = sorted(cycle_items.keys(), key=cycle_key)
    for idx, cycle in enumerate(sorted_cycles):
        incomplete_items = [
            item_id
            for item_id, status in cycle_items[cycle]
            if status not in ["review", "done", "superseded"]
        ]
        if incomplete_items:
            for later_cycle in sorted_cycles[idx + 1 :]:
                for item_id, status in cycle_items[later_cycle]:
                    if status in ["in-progress", "done"]:
                        errors.append(
                            f"Cycle gating violation: Item {item_id} in later cycle '{later_cycle}' is '{status}', "
                            f"but earlier cycle '{cycle}' has incomplete items: {', '.join(incomplete_items)}"
                        )

    return errors


def _validate_tree_guarded(project_root, run_verifier):
    """`validate_tree` for the --all loop: an abort becomes an error string."""
    try:
        return validate_tree(project_root, run_verifier)
    except SystemExit as e:
        return [f"validation aborted (exit {e.code}); see the message above"]


def main():
    parser = argparse.ArgumentParser(
        description="Megaplan backlog integrity and workflow validation"
    )
    parser.add_argument(
        "project_root", nargs="?", default=".", help="Path to project root"
    )
    parser.add_argument(
        "--run-verifier",
        action="store_true",
        help="Run tests and linters for in-progress items",
    )
    parser.add_argument(
        "--all",
        action="store_true",
        help="Validate every docs/megaplan/ tree under the given root, not just "
        "the root one.",
    )
    parser.add_argument(
        "--commit-msg",
        metavar="MSGFILE",
        help="Run the commit-msg gate against MSGFILE (used by the git hook).",
    )
    parser.add_argument(
        "--record-bypass",
        metavar="HOOK",
        help="Record that HOOK was bypassed, then exit 0 (used by the git hook).",
    )
    args = parser.parse_args()

    if args.record_bypass:
        # The pre-commit hook runs before the commit message exists, so there is
        # nothing truthful to put in the summary column. Say so rather than
        # logging the *previous* commit's subject, which reads as if that commit
        # were the one bypassed.
        _record_bypass(
            args.project_root,
            "(pre-commit runs before the message exists)",
            hook=args.record_bypass,
        )
        sys.exit(0)

    if args.commit_msg:
        sys.exit(check_commit_msg(args.commit_msg, args.project_root))

    if args.all:
        sys.exit(_main_all(args.project_root, args.run_verifier))

    errors = validate_tree(args.project_root, args.run_verifier)
    if errors:
        print("Backlog validation failed with the following errors:", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        sys.exit(1)

    print("Backlog validation passed successfully.")
    sys.exit(0)


def _main_all(repo_root, run_verifier):
    """Validate every discovered tree, tagging each message with its tree path."""
    trees = discover_backlog_trees(repo_root)
    if not trees:
        print(
            f"Error: no docs/megaplan/backlog.md found under '{repo_root}'",
            file=sys.stderr,
        )
        return 1

    root = os.path.realpath(repo_root)
    failed = []
    for tree in trees:
        label = os.path.relpath(tree, root).replace(os.sep, "/")
        if label == ".":
            label = "<root>"
        errors = _validate_tree_guarded(tree, run_verifier)
        if errors:
            failed.append(label)
            print(
                f"Backlog validation failed in '{label}' with the following errors:",
                file=sys.stderr,
            )
            for err in errors:
                print(f"  - [{label}] {err}", file=sys.stderr)

    if failed:
        print(
            f"Backlog validation failed in {len(failed)} of {len(trees)} tree(s): "
            + ", ".join(failed),
            file=sys.stderr,
        )
        return 1

    print(f"Backlog validation passed successfully in {len(trees)} tree(s).")
    return 0


def cmd_next(project_root):
    """Find and print the next actionable B-item in the backlog."""
    backlog_path = os.path.join(project_root, "docs", "megaplan", "backlog.md")
    if not os.path.exists(backlog_path):
        print(f"Error: Backlog file not found at '{backlog_path}'", file=sys.stderr)
        return 1

    items = parse_backlog_index(backlog_path)
    if not items:
        print("Notice: No backlog items found in index table.")
        return 0

    status_map = {item["id"]: item.get("status", "pending") for item in items}

    for item in items:
        st = item.get("status", "pending")
        if st in ("pending", "in-progress"):
            deps = [d.strip() for d in item.get("depends on", "").split(",") if d.strip() and d.strip() not in ("—", "-")]
            deps_met = all(status_map.get(d) in ("review", "done", "superseded") for d in deps)
            if deps_met:
                print("Next actionable B-item:")
                print(f"  ID: {item['id']}")
                print(f"  Title: {item.get('title', '')}")
                print(f"  Status: {st}")
                print(f"  Detail: {item.get('detail', '')}")
                return 0

    print("No pending B-items found. Backlog is complete!")
    return 0


if __name__ == "__main__":
    sys.exit(main() or 0)
