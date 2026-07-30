#!/usr/bin/env python3
import argparse
import json
import os
import re
import subprocess
import sys

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from _mdparse import parse_detail_metadata, parse_markdown_section

try:
    import verify_workflow
except ImportError:
    verify_workflow = None

try:
    import validate_wiki
except ImportError:
    validate_wiki = None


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
                        clean_file = re.sub(r"[*_`]", "", file_col).strip()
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


# --------------------------------------------------------------------------- #
# Advisories (non-blocking; the wiki is derived/disposable)
# --------------------------------------------------------------------------- #


WIKI_REL = os.path.join("docs", "megaplan", "wiki")
MANIFEST_REL = os.path.join(WIKI_REL, "_meta", "manifest.json")


def _count_commits_between(repo_root, base_sha, head_sha):
    """Return the number of commits in `base_sha..head_sha`. None if undecidable."""
    try:
        result = subprocess.run(
            ["git", "rev-list", "--count", f"{base_sha}..{head_sha}"],
            cwd=repo_root,
            capture_output=True,
            text=True,
            timeout=30,
        )
        if result.returncode != 0:
            return None
        return int(result.stdout.strip())
    except (subprocess.TimeoutExpired, ValueError, OSError):
        return None


def waiver_advisory(project_root, cycle_id=None):
    """Return advisory strings about `Wiki-Impact: none` rate per cycle.

    Non-blocking: the rate is surfaced for the agent/human to judge. No
    threshold is applied (per ADR-001). Pass `cycle_id` to scan a single
    cycle; pass None to scan all cycles.
    """
    items_dir = os.path.join(project_root, "docs", "megaplan", "backlog-items")
    if not os.path.isdir(items_dir):
        return []

    counts = {}  # cycle -> (waived, total)
    for fname in sorted(os.listdir(items_dir)):
        if not fname.endswith(".md"):
            continue
        item_id = os.path.splitext(fname)[0]
        cycle, _ = parse_id_parts(item_id)
        if not cycle:
            continue
        if cycle_id is not None and cycle != cycle_id:
            continue
        if cycle not in counts:
            counts[cycle] = [0, 0]
        counts[cycle][1] += 1
        metadata = parse_detail_metadata(os.path.join(items_dir, fname))
        if metadata.get("wiki-impact", "").strip().lower() == "none":
            counts[cycle][0] += 1

    advisories = []
    for cycle in sorted(counts, key=cycle_key):
        waived, total = counts[cycle]
        if total == 0:
            continue
        pct = int(round(waived * 100 / total))
        advisories.append(
            f"Cycle {cycle}: {waived}/{total} B-items waived Wiki-Impact ({pct}%) "
            "— confirm cycle scope is consistent"
        )
    return advisories


def freshness_advisory(project_root):
    """Return advisory strings about manifest freshness vs HEAD.

    Non-blocking: surfaces the lag so a stale wiki is visible. The wiki is
    opt-in; missing wiki/ or missing manifest.json returns [].
    """
    manifest_path = os.path.join(project_root, MANIFEST_REL)
    if not os.path.exists(manifest_path):
        return []
    try:
        with open(manifest_path, "r", encoding="utf-8") as f:
            data = json.load(f)
    except (json.JSONDecodeError, OSError):
        return []

    head = subprocess.run(
        ["git", "rev-parse", "--short", "HEAD"],
        cwd=project_root,
        capture_output=True,
        text=True,
    )
    head_sha = head.stdout.strip() if head.returncode == 0 else None
    if not head_sha:
        return []

    advisories = []
    for item_id, entry in (data.get("items") or {}).items():
        if not isinstance(entry, dict):
            continue
        recorded = entry.get("updated_at_commit", "")
        if not recorded or recorded == "unknown":
            continue
        lag = _count_commits_between(project_root, recorded, head_sha)
        if lag is None or lag <= 0:
            continue
        advisories.append(
            f"{item_id}: {lag} commits behind HEAD (recorded {recorded})"
        )
    return advisories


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
    args = parser.parse_args()

    project_root = args.project_root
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

    # Validate AI wiki structure (opt-in: no-op unless docs/megaplan/wiki/ exists)
    if validate_wiki is not None:
        wiki_errors, wiki_warnings = validate_wiki.validate_wiki(project_root)
        for w in wiki_warnings:
            print(f"  ! Wiki warning: {w}", file=sys.stderr)
        errors.extend(f"Wiki: {e}" for e in wiki_errors)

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
                elif dep_status not in ["done", "superseded"]:
                    errors.append(
                        f"Dependency violation: Item {item_id} is '{index_status}', but its dependency '{dep}' is '{dep_status}' (must be 'done' or 'superseded')."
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

                if verify_workflow is not None:
                    norm_step = verify_workflow.get_workflow_step(detail_metadata)
                    if norm_step:
                        gate_errors = verify_workflow.check_step_gate(
                            norm_step,
                            detail_path,
                            project_root,
                            run_verifier=args.run_verifier,
                        )
                        for err in gate_errors:
                            if "Layer 1" not in err:
                                errors.append(
                                    f"Workflow gate error for {item_id} at step '{norm_step}': {err}"
                                )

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
            if status not in ["done", "superseded"]
        ]
        if incomplete_items:
            for later_cycle in sorted_cycles[idx + 1 :]:
                for item_id, status in cycle_items[later_cycle]:
                    if status in ["in-progress", "done"]:
                        errors.append(
                            f"Cycle gating violation: Item {item_id} in later cycle '{later_cycle}' is '{status}', "
                            f"but earlier cycle '{cycle}' has incomplete items: {', '.join(incomplete_items)}"
                        )

    if errors:
        print("Backlog validation failed with the following errors:", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        sys.exit(1)

    # Advisories (non-blocking). Surface per-cycle waiver rate and manifest
    # freshness to stderr; never raise or exit non-zero.
    for adv in waiver_advisory(project_root):
        print(f"  ! {adv}", file=sys.stderr)
    for adv in freshness_advisory(project_root):
        print(f"  ! {adv}", file=sys.stderr)

    print("Backlog validation passed successfully.")
    sys.exit(0)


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
            deps = [d.strip() for d in item.get("depends_on", "").split(",") if d.strip() and d.strip() not in ("—", "-")]
            deps_met = all(status_map.get(d) == "done" for d in deps)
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
