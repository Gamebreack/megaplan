#!/usr/bin/env python3
import argparse
import json
import os
import re
import shutil
import subprocess
import sys

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from _mdparse import (
    extract_id,
    find_repo_root,
    parse_markdown_section,
    parse_metadata_table,
)


WORKFLOW_STEPS = ["document-pre", "red", "green", "blue", "document-post", "complete"]
STEP_DISPLAY = {
    "document-pre": "document (pre)",
    "red": "red",
    "green": "green",
    "blue": "blue",
    "document-post": "document (post)",
    "complete": "COMPLETE",
}


def command_exists(cmd):
    first_word = cmd.split()[0]
    return shutil.which(first_word) is not None


def get_tool_type(cmd):
    parts = cmd.split()
    if not parts:
        return None
    first = parts[0]
    if first == "python" and len(parts) > 2 and parts[1] == "-m":
        return parts[2]
    return first


def is_project_type(tool_type, repo_root):
    if tool_type == "npm":
        return os.path.exists(os.path.join(repo_root, "package.json"))
    elif tool_type == "cargo":
        return os.path.exists(os.path.join(repo_root, "Cargo.toml"))
    elif tool_type == "go":
        return os.path.exists(os.path.join(repo_root, "go.mod"))
    elif tool_type in ("pytest", "python", "ruff"):
        for filename in [
            "pyproject.toml",
            "setup.py",
            "requirements.txt",
            "tox.ini",
            "pytest.ini",
        ]:
            if os.path.exists(os.path.join(repo_root, filename)):
                return True
        for root, dirs, files in os.walk(repo_root):
            rel_root = os.path.relpath(root, repo_root)
            if rel_root == os.path.join("scripts", "megaplan") or rel_root.startswith(os.path.join("scripts", "megaplan") + os.sep):
                dirs[:] = []
                continue
            dirs[:] = [
                d
                for d in dirs
                if not d.startswith(".") and d not in ("venv", ".venv", "env", "node_modules", "build", "dist")
            ]
            if rel_root == "scripts":
                dirs[:] = [d for d in dirs if d != "megaplan"]
            if any(f.endswith(".py") for f in files):
                return True
        return False
    elif tool_type == "eslint":
        for filename in [
            ".eslintrc",
            ".eslintrc.json",
            ".eslintrc.js",
            "eslint.config.js",
            "package.json",
        ]:
            if os.path.exists(os.path.join(repo_root, filename)):
                return True
        return False
    return True


def get_workflow_step(metadata):
    raw = metadata.get("workflow step", "").strip().lower()
    if raw in ("—", "-", ""):
        return None
    normalized = raw.replace(" ", "-").replace("_", "-")
    if normalized == "document-(pre)":
        normalized = "document-pre"
    elif normalized == "document-(post)":
        normalized = "document-post"
    return normalized


def get_next_step(current_step):
    try:
        idx = WORKFLOW_STEPS.index(current_step)
        if idx < len(WORKFLOW_STEPS) - 1:
            return WORKFLOW_STEPS[idx + 1]
    except ValueError:
        pass
    return None


def run_command(cmd, cwd=None):
    try:
        result = subprocess.run(
            cmd, shell=True, capture_output=True, text=True, timeout=120, cwd=cwd
        )
        return result.returncode == 0, result.stdout, result.stderr
    except subprocess.TimeoutExpired:
        return False, "", "Command timed out after 120 seconds"
    except Exception as e:
        return False, "", str(e)


def check_layer1_spec(b_item_path, repo_root):
    errors = []
    spec_path = os.path.join(repo_root, "SPEC.md")

    if not os.path.exists(spec_path):
        errors.append(
            "Layer 1 FAIL: SPEC.md not found at project root. "
            "Run: python scripts/compile_spec.py " + b_item_path
        )
        return errors

    try:
        with open(spec_path, "r", encoding="utf-8") as f:
            spec_content = f.read()
        expected_source = os.path.basename(b_item_path)
        if expected_source not in spec_content:
            errors.append(
                f"Layer 1 FAIL: SPEC.md does not correspond to the current B-item '{expected_source}'. "
                "Re-run: python scripts/compile_spec.py " + b_item_path
            )
            return errors
    except Exception as e:
        errors.append(f"Layer 1 FAIL: Could not read SPEC.md: {e}")
        return errors

    spec_mtime = os.path.getmtime(spec_path)
    item_mtime = os.path.getmtime(b_item_path)

    if item_mtime > spec_mtime:
        errors.append(
            "Layer 1 FAIL: SPEC.md is stale (source B-item was modified after compilation). "
            "Re-run: python scripts/compile_spec.py " + b_item_path
        )

    return errors


def load_custom_verifiers(repo_root):
    """Load custom verifier command overrides from .megaplan.json or megaplan.md."""
    custom = {}
    json_config = os.path.join(repo_root, ".megaplan.json")
    if os.path.exists(json_config):
        try:
            with open(json_config, "r", encoding="utf-8") as f:
                data = json.load(f)
                if isinstance(data, dict) and "verifiers" in data and isinstance(data["verifiers"], dict):
                    custom.update(data["verifiers"])
        except (json.JSONDecodeError, OSError):
            pass

    megaplan_md = os.path.join(repo_root, "docs", "megaplan", "megaplan.md")
    if os.path.exists(megaplan_md):
        try:
            with open(megaplan_md, "r", encoding="utf-8") as f:
                content = f.read()
            verifiers_sec = parse_markdown_section(content, "Verifiers")
            if verifiers_sec:
                for line in verifiers_sec.splitlines():
                    line_str = line.strip()
                    if line_str.startswith("|"):
                        cells = [c.strip() for c in line_str.split("|")[1:-1]]
                        if len(cells) >= 2:
                            stage = cells[0].lower()
                            cmd = cells[1]
                            if stage in ("test", "lint", "typecheck") and cmd and not cmd.startswith("-") and cmd.lower() != "command":
                                custom[stage] = cmd
        except OSError:
            pass

    return custom


def check_layer2_verifier(repo_root, skip_stages=None):
    errors = []
    skip_stages = skip_stages or []
    custom_verifiers = load_custom_verifiers(repo_root)

    if "test" not in skip_stages:
        test_cmds = [custom_verifiers["test"]] if "test" in custom_verifiers else [
            "npm test",
            "pytest",
            "cargo test",
            "go test ./...",
            "python -m pytest",
        ]
        for cmd in test_cmds:
            tool_type = get_tool_type(cmd)
            if tool_type and not is_project_type(tool_type, repo_root) and "test" not in custom_verifiers:
                continue
            if not command_exists(cmd):
                continue
            success, stdout, stderr = run_command(cmd, cwd=repo_root)
            if success:
                break
            else:
                errors.append(f"Layer 2 Stage 1 FAIL: Tests failed ({cmd})")
                break

    if "lint" not in skip_stages:
        lint_cmds = [custom_verifiers["lint"]] if "lint" in custom_verifiers else [
            "npm run lint", "ruff check .", "eslint .", "cargo clippy"
        ]
        for cmd in lint_cmds:
            tool_type = get_tool_type(cmd)
            if tool_type and not is_project_type(tool_type, repo_root) and "lint" not in custom_verifiers:
                continue
            if not command_exists(cmd):
                continue
            success, stdout, stderr = run_command(cmd, cwd=repo_root)
            if success:
                break
            else:
                errors.append(
                    f"Layer 2 Stage 2 FAIL: Lint/static analysis failed ({cmd})"
                )
                break

    if "docs" not in skip_stages:
        glossary_path = os.path.join(repo_root, "docs", "megaplan", "glossary.md")
        glossary_map_path = os.path.join(
            repo_root, "docs", "megaplan", "glossary-map.md"
        )
        if not os.path.exists(glossary_path) and not os.path.exists(glossary_map_path):
            errors.append(
                "Layer 2 Stage 3 FAIL: Neither docs/megaplan/glossary.md nor docs/megaplan/glossary-map.md was found"
            )

    return errors


def check_layer3_ingestion(repo_root, b_item_path):
    errors = []

    backlog_path = os.path.join(repo_root, "docs", "megaplan", "backlog.md")
    if not os.path.exists(backlog_path):
        errors.append("Layer 3 FAIL: docs/megaplan/backlog.md not found")

    glossary_path = os.path.join(repo_root, "docs", "megaplan", "glossary.md")
    glossary_map_path = os.path.join(repo_root, "docs", "megaplan", "glossary-map.md")
    if not os.path.exists(glossary_path) and not os.path.exists(glossary_map_path):
        errors.append(
            "Layer 3 FAIL: Neither docs/megaplan/glossary.md nor docs/megaplan/glossary-map.md was found"
        )

    item_id = None
    if os.path.exists(b_item_path):
        with open(b_item_path, "r", encoding="utf-8") as f:
            item_id = extract_id(f.read(), b_item_path)

    if item_id and os.path.exists(backlog_path):
        with open(backlog_path, "r", encoding="utf-8") as f:
            backlog_content = f.read()
        if not re.search(r"\b" + re.escape(item_id) + r"\b", backlog_content):
            errors.append(
                f"Layer 3 FAIL: B-item {item_id} not found in backlog.md (dual-update violation)"
            )

    errors.extend(check_layer3_wiki(repo_root, b_item_path))

    return errors


def _is_ancestor(repo_root, sha):
    """True if `sha` is an ancestor of (or equal to) HEAD. None if undecidable."""
    if not sha or sha == "unknown":
        return None
    try:
        result = subprocess.run(
            ["git", "merge-base", "--is-ancestor", sha, "HEAD"],
            capture_output=True,
            text=True,
            cwd=repo_root,
            timeout=30,
        )
        return result.returncode == 0
    except Exception:
        return None


def check_layer3_wiki(repo_root, b_item_path):
    """Opt-in AI-wiki gate. No-op unless docs/megaplan/wiki/ exists.

    Per ADR-001, structural validation (manifest well-formed, front-matter
    parses, refs resolve) is **blocking** because manifest corruption is a
    real bug. The ingestion record (missing or stale entry) is **advisory**
    because the wiki is derived and disposable — surfacing the reminder
    without gating the workflow.
    """
    errors = []
    wiki_dir = os.path.join(repo_root, "docs", "megaplan", "wiki")
    if not os.path.isdir(wiki_dir):
        return errors  # opt-in: project has not adopted the wiki

    if not os.path.exists(b_item_path):
        return errors
    with open(b_item_path, "r", encoding="utf-8") as f:
        content = f.read()
    item_id = extract_id(content, b_item_path)
    metadata = parse_metadata_table(content)
    wiki_impact = metadata.get("wiki-impact", "").strip().lower()

    # Structural validation (import lazily; sibling module). Blocking.
    try:
        import validate_wiki as _vw

        v_errors, v_warnings = _vw.validate_wiki(repo_root)
        for e in v_errors:
            errors.append(f"Layer 3 FAIL (wiki): {e}")
        for w in v_warnings:
            print(f"  ! Layer 3 warning (wiki): {w}", file=sys.stderr)
    except Exception as e:
        errors.append(f"Layer 3 FAIL (wiki): could not run wiki validation: {e}")

    # Ingestion-record requirement, unless the item declares no wiki impact.
    if wiki_impact == "none":
        return errors

    import json

    manifest_path = os.path.join(wiki_dir, "_meta", "manifest.json")
    entry = None
    if os.path.exists(manifest_path):
        try:
            with open(manifest_path, "r", encoding="utf-8") as f:
                entry = json.load(f).get("items", {}).get(item_id)
        except (json.JSONDecodeError, OSError):
            entry = None

    if entry is None:
        # Advisory, not blocking (ADR-001).
        suggested_hint = ""
        # If validate_wiki already loaded a manifest in v_warnings, leave
        # the hint minimal; the deterministic suggestion is in the manifest
        # itself if the agent re-runs ingest.
        print(
            f"  ! Layer 3 advisory (wiki): {item_id} has no ingestion record. "
            f"Confirm Wiki-Impact: none in Metadata, or run "
            f"python scripts/ingest_wiki.py {b_item_path} and patch the "
            f"implicated pages.",
            file=sys.stderr,
        )
        if suggested_hint:
            print(f"    {suggested_hint}", file=sys.stderr)
        return errors

    ancestor = _is_ancestor(repo_root, entry.get("updated_at_commit"))
    if ancestor is False:
        # Advisory, not blocking (ADR-001).
        print(
            f"  ! Layer 3 advisory (wiki): ingestion for {item_id} is stale "
            f"(recorded commit {entry.get('updated_at_commit')} is not in "
            f"HEAD's history). Re-run: "
            f"python scripts/ingest_wiki.py {b_item_path}",
            file=sys.stderr,
        )
    elif ancestor is None:
        # Unknown commit SHA (was never an ancestor) — also advisory.
        print(
            f"  ! Layer 3 advisory (wiki): ingestion for {item_id} references "
            f"unknown commit {entry.get('updated_at_commit')}. Re-run: "
            f"python scripts/ingest_wiki.py {b_item_path}",
            file=sys.stderr,
        )

    # Did-you-forget reminder: even if the manifest entry exists and is
    # fresh, an empty `pages[]` with non-empty `suggested_pages` means the
    # agent acknowledged the deterministic suggestion but never wrote the
    # authored decision. This is the most common lapse.
    if isinstance(entry, dict):
        suggested = entry.get("suggested_pages") or []
        pages = entry.get("pages") or []
        if suggested and not pages:
            paths = [p for p, _ in suggested]
            print(
                f"  ! Layer 3 advisory (wiki): {item_id} has "
                f"{len(suggested)} suggested wiki page(s) but pages[] is "
                f"empty. Confirm Wiki-Impact: none in Metadata, or list the "
                f"pages you patched. suggested_pages: {paths}",
                file=sys.stderr,
            )

    return errors


WORKFLOW_STATE_REL = os.path.join("docs", "megaplan", ".workflow-state.json")


def load_workflow_state(repo_root):
    state_path = os.path.join(repo_root, WORKFLOW_STATE_REL)
    if not os.path.exists(state_path):
        return {}
    try:
        with open(state_path, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, OSError):
        return {}


def save_workflow_state(repo_root, state):
    state_path = os.path.join(repo_root, WORKFLOW_STATE_REL)
    os.makedirs(os.path.dirname(state_path), exist_ok=True)
    with open(state_path, "w", encoding="utf-8") as f:
        json.dump(state, f, indent=2)


def get_head_sha(repo_root):
    success, stdout, _ = run_command("git rev-parse HEAD", cwd=repo_root)
    if success and stdout.strip():
        return stdout.strip()
    return "HEAD"


def get_test_command(repo_root):
    custom_verifiers = load_custom_verifiers(repo_root)
    if "test" in custom_verifiers:
        return custom_verifiers["test"]
    test_cmds = [
        "pytest",
        "npm test",
        "cargo test",
        "go test ./...",
        "python -m pytest",
    ]
    for cmd in test_cmds:
        tool_type = get_tool_type(cmd)
        if tool_type and not is_project_type(tool_type, repo_root):
            continue
        if command_exists(cmd):
            return cmd
    return None


def parse_failing_node_ids(cmd, stdout, stderr):
    output = (stdout or "") + "\n" + (stderr or "")
    tool_type = get_tool_type(cmd)
    failing = []

    if tool_type == "pytest" or "pytest" in cmd:
        matches = re.findall(r"FAILED\s+([\w./\\-]+::[\w./\\[\]-]+)", output)
        if not matches:
            matches = re.findall(r"([\w./\\-]+::[\w./\\[\]-]+)\s+FAILED", output)
        if matches:
            failing = sorted(list(set(matches)))

    elif tool_type == "npm" or "npm" in cmd:
        matches = re.findall(r"FAIL\s+([\w./\\-]+\.(?:test|spec)\.[jt]sx?)", output)
        if matches:
            failing = sorted(list(set(matches)))

    if not failing:
        print(
            f"advisory: per-test tracking unavailable for {cmd}; using suite-level red/green",
            file=sys.stderr,
        )
        failing = ["__SUITE__"]

    return failing


def parse_target_paths(target_val):
    if not target_val or target_val.strip() in ("", "—", "-"):
        return []
    raw_paths = re.split(r",", target_val)
    paths = []
    for p in raw_paths:
        cleaned = p.strip().strip("`").strip()
        if cleaned and cleaned not in ("—", "-"):
            paths.append(cleaned)
    return paths


def check_step_gate(current_step, b_item_path, repo_root, run_verifier=False):
    errors = []

    if run_verifier:
        print(
            "warning: --run-verifier is deprecated; tests and lints run on every check.",
            file=sys.stderr,
        )

    item_content = ""
    item_id = ""
    meta = {}
    if os.path.exists(b_item_path):
        with open(b_item_path, "r", encoding="utf-8") as f:
            item_content = f.read()
        item_id = extract_id(item_content, b_item_path)
        meta = parse_metadata_table(item_content)

    verification_mode = (meta.get("verification") or "").strip().lower()

    if current_step == "document-pre":
        spec_errors = check_layer1_spec(b_item_path, repo_root)
        errors.extend(spec_errors)

        if verification_mode == "none":
            notes = parse_markdown_section(item_content, "Notes")
            if not notes or not notes.strip():
                errors.append(
                    "Verification: none requires a populated ## Notes section with manual validation commands and output."
                )
            else:
                state = load_workflow_state(repo_root)
                sha = get_head_sha(repo_root)
                state[item_id] = {
                    "step": "red",
                    "verification": "none",
                    "sha": sha,
                    "recorded_at_commit": sha,
                }
                save_workflow_state(repo_root, state)
        else:
            cmd = get_test_command(repo_root)
            if not cmd:
                errors.append("Gate FAIL: No test runner found for project.")
            else:
                success, stdout, stderr = run_command(cmd, cwd=repo_root)
                if success:
                    errors.append(
                        "red requires a failing test — the suite currently passes. Write the test first."
                    )
                else:
                    failing = parse_failing_node_ids(cmd, stdout, stderr)
                    state = load_workflow_state(repo_root)
                    sha = get_head_sha(repo_root)
                    state[item_id] = {
                        "step": "red",
                        "verification": "tdd",
                        "test_cmd": cmd,
                        "failing": failing,
                        "sha": sha,
                        "recorded_at_commit": sha,
                    }
                    save_workflow_state(repo_root, state)

    elif current_step == "red":
        test_plan = parse_markdown_section(item_content, "Test plan")
        if not test_plan or test_plan.strip() in ("", "—", "-"):
            errors.append("Gate FAIL: No test plan defined in B-item")

        state = load_workflow_state(repo_root)
        if item_id not in state:
            errors.append(f"no red recorded for {item_id} — cannot enter green.")
        else:
            rec_mode = state[item_id].get("verification", "tdd")
            if (verification_mode == "none" and rec_mode != "none") or (
                verification_mode != "none" and rec_mode == "none"
            ):
                errors.append("Verification changed after red — reopen at document (pre).")
            elif verification_mode == "none":
                notes = parse_markdown_section(item_content, "Notes")
                if not notes or not notes.strip():
                    errors.append(
                        "Verification: none requires a populated ## Notes section with manual validation commands and output."
                    )
            else:
                cmd = state[item_id].get("test_cmd") or get_test_command(repo_root)
                if not cmd:
                    errors.append("Gate FAIL: No test runner found for project.")
                else:
                    success, stdout, stderr = run_command(cmd, cwd=repo_root)
                    if not success:
                        errors.append(f"Gate FAIL: Tests failed for red -> green transition ({cmd})")

    elif current_step == "green":
        verifier_errors = check_layer2_verifier(
            repo_root, skip_stages=["lint", "docs"]
        )
        errors.extend(verifier_errors)

    elif current_step == "blue":
        verifier_errors = check_layer2_verifier(repo_root, skip_stages=["docs"])
        errors.extend(verifier_errors)

    elif current_step == "document-post":
        # D-B4 Claim gates: Target paths existence
        target_val = meta.get("target", "")
        for tpath in parse_target_paths(target_val):
            resolved = os.path.realpath(os.path.join(repo_root, tpath))
            if not os.path.exists(resolved):
                errors.append(f"Gate FAIL: Target path does not exist on disk: {tpath}")

        # D-B4 Claim gates: Scope and Acceptance Criteria checkboxes
        scope_sec = parse_markdown_section(item_content, "Scope")
        if not scope_sec or not scope_sec.strip():
            errors.append("Gate FAIL: Missing ## Scope section in B-item.")
        else:
            for line in scope_sec.splitlines():
                if re.match(r"^\s*-\s*\[\s*\]", line):
                    errors.append(f"Gate FAIL: Unchecked Scope box: {line.strip()}")

        criteria_sec = parse_markdown_section(
            item_content, "Verification & Acceptance Criteria"
        ) or parse_markdown_section(item_content, "Acceptance criteria")
        if not criteria_sec or not criteria_sec.strip() or criteria_sec.strip() in ("—", "-"):
            errors.append(
                "Gate FAIL: Missing ## Verification & Acceptance Criteria section in B-item."
            )
        else:
            for line in criteria_sec.splitlines():
                if re.match(r"^\s*-\s*\[\s*\]", line):
                    errors.append(
                        f"Gate FAIL: Unchecked Acceptance Criteria box: {line.strip()}"
                    )

        ingestion_errors = check_layer3_ingestion(repo_root, b_item_path)
        errors.extend(ingestion_errors)
        try:
            import validate_backlog as _vb

            item_id_adv = None
            if os.path.exists(b_item_path):
                with open(b_item_path, "r", encoding="utf-8") as f:
                    item_id_adv = extract_id(f.read(), b_item_path)
            for adv in _vb.freshness_advisory(repo_root):
                if item_id_adv is None or adv.startswith(f"{item_id_adv}:"):
                    print(f"  ! {adv}", file=sys.stderr)
        except Exception:
            pass
        verifier_errors = check_layer2_verifier(repo_root)
        errors.extend(verifier_errors)

    return errors


def cmd_check(args):
    if not args.b_item:
        print(
            "Error: Please specify path to a B-item detail file "
            "(e.g. docs/megaplan/backlog-items/0-B1.md).",
            file=sys.stderr,
        )
        return 1

    project_dir = getattr(args, "project_dir", ".") or "."
    b_item_path = (
        args.b_item
        if os.path.isabs(args.b_item)
        else os.path.join(project_dir, args.b_item)
    )

    if not os.path.exists(b_item_path):
        print(f"Error: B-item file not found: {b_item_path}", file=sys.stderr)
        return 1

    try:
        repo_root = find_repo_root()
    except FileNotFoundError:
        print(
            "Error: Could not find project root — neither .git nor AGENTS.md "
            "found in any parent directory.",
            file=sys.stderr,
        )
        return 1

    with open(b_item_path, "r", encoding="utf-8") as f:
        content = f.read()

    metadata = parse_metadata_table(content)
    current_step = get_workflow_step(metadata)

    if current_step is None:
        print(
            "Error: Workflow Step field is missing or empty in B-item metadata.",
            file=sys.stderr,
        )
        print(
            "Add '| Workflow Step | <step> |' to the Metadata table.", file=sys.stderr
        )
        print(
            f"Valid steps: {', '.join(STEP_DISPLAY[s] for s in WORKFLOW_STEPS)}",
            file=sys.stderr,
        )
        return 1

    if current_step not in WORKFLOW_STEPS:
        print(f"Error: Invalid Workflow Step '{current_step}'.", file=sys.stderr)
        print(
            f"Valid steps: {', '.join(STEP_DISPLAY[s] for s in WORKFLOW_STEPS)}",
            file=sys.stderr,
        )
        return 1

    next_step = get_next_step(current_step)
    if next_step is None:
        print(
            f"Item is at final step ({STEP_DISPLAY[current_step]}). Ready to mark COMPLETE."
        )
        return 0

    gate_errors = check_step_gate(
        current_step, b_item_path, repo_root, getattr(args, "run_verifier", False)
    )

    if gate_errors:
        print(
            f"GATE BLOCKED — Cannot advance from '{STEP_DISPLAY[current_step]}' to '{STEP_DISPLAY[next_step]}':",
            file=sys.stderr,
        )
        for err in gate_errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    print(
        f"GATE PASSED — Safe to advance from '{STEP_DISPLAY[current_step]}' to '{STEP_DISPLAY[next_step]}'."
    )
    return 0


def cmd_status(args):
    b_item_path = os.path.abspath(args.b_item)

    if not os.path.exists(b_item_path):
        print(f"Error: B-item file not found: {b_item_path}", file=sys.stderr)
        return 1

    try:
        repo_root = find_repo_root()
    except FileNotFoundError:
        print(
            "Error: Could not find project root — neither .git nor AGENTS.md "
            "found in any parent directory.",
            file=sys.stderr,
        )
        return 1

    with open(b_item_path, "r", encoding="utf-8") as f:
        content = f.read()

    metadata = parse_metadata_table(content)
    item_id = extract_id(content, b_item_path)
    current_step = get_workflow_step(metadata)
    status = metadata.get("status", "unknown")
    verification = metadata.get("verification", "TDD")

    print(f"B-item: {item_id}")
    print(f"Status: {status}")
    print(f"Verification: {verification}")
    print(
        f"Workflow Step: {STEP_DISPLAY.get(current_step, current_step) if current_step else 'NOT SET'}"
    )

    if current_step and current_step in WORKFLOW_STEPS:
        idx = WORKFLOW_STEPS.index(current_step)
        print()
        for i, step in enumerate(WORKFLOW_STEPS):
            marker = ">>>" if i == idx else "   "
            done = "[x]" if i < idx else "[ ]"
            print(f"  {marker} {done} {STEP_DISPLAY[step]}")

    spec_path = os.path.join(repo_root, "SPEC.md")
    if os.path.exists(spec_path):
        spec_mtime = os.path.getmtime(spec_path)
        item_mtime = os.path.getmtime(b_item_path)
        freshness = "current" if item_mtime <= spec_mtime else "STALE"
        print(f"\nSPEC.md: {freshness}")
    else:
        print("\nSPEC.md: NOT COMPILED")

    return 0


# --------------------------------------------------------------------------- #
# --selftest: confirm the install is internally consistent
# --------------------------------------------------------------------------- #


REQUIRED_SELFTEST_FILES = [
    "AGENTS.md",
    "scripts/megaplan/verify_workflow.py",
    "scripts/megaplan/validate_backlog.py",
    "scripts/megaplan/compile_spec.py",
    "scripts/megaplan/ingest_wiki.py",
    "scripts/megaplan/validate_wiki.py",
    "scripts/megaplan/setup_hooks.py",
    "scripts/megaplan/megaplan.py",
    "scripts/megaplan/bootstrap.py",
    "scripts/megaplan/_mdparse.py",
    "scripts/megaplan/_wiki_map.py",
    "docs/megaplan/megaplan.md",
    "docs/megaplan/backlog.md",
    "docs/megaplan/glossary.md",
    "docs/megaplan/.integrity-manifest.json",
]


def cmd_selftest(args):
    """Verify the megaplan install in `project_dir` is internally consistent."""
    project_dir = os.path.abspath(args.project_dir)
    if not os.path.isdir(project_dir):
        print(f"selftest FAIL: {project_dir} is not a directory", file=sys.stderr)
        return 1

    templates_dir = os.path.join(project_dir, "templates")
    skills_dir = os.path.join(project_dir, "skills")
    bootstrap_script = os.path.join(project_dir, "scripts", "bootstrap.py")

    if (
        os.path.isdir(templates_dir)
        and os.path.isdir(skills_dir)
        and os.path.isfile(bootstrap_script)
    ):
        print(
            "--selftest verifies an installed project; this is the framework source.",
            file=sys.stderr,
        )
        return 1

    errors = []

    # --- File-presence check (always runs — fast path) ---
    missing = [
        p
        for p in REQUIRED_SELFTEST_FILES
        if not os.path.exists(os.path.join(project_dir, p))
    ]
    if missing:
        errors.append("missing files:")
        for p in missing:
            errors.append(f"  - {p}")

    # --- Trust anchor: integrity manifest ---
    manifest_path = os.path.join(
        project_dir, "docs", "megaplan", ".integrity-manifest.json"
    )
    if not os.path.exists(manifest_path):
        errors.append(
            "No integrity manifest at `docs/megaplan/.integrity-manifest.json`. "
            "Was the install completed?"
        )
    else:
        # --- Import check via subprocess (hidden --selftest-imports flag) ---
        import_check = subprocess.run(
            [sys.executable, __file__, "--selftest-imports", project_dir],
            capture_output=True,
            text=True,
        )
        if import_check.returncode != 0:
            errors.append(import_check.stderr.strip())

        # --- File hash verification ---
        import hashlib
        import json

        try:
            with open(manifest_path, "r") as f:
                manifest = json.load(f)
        except (json.JSONDecodeError, OSError) as e:
            errors.append(f"Could not read integrity manifest: {e}")
            manifest = {}

        for relpath, expected_hash in manifest.get("files", {}).items():
            filepath = os.path.join(project_dir, relpath)
            if not os.path.exists(filepath):
                errors.append(
                    f"File hash mismatch: {relpath} (file missing)"
                )
                continue
            actual_hash = hashlib.sha256(
                open(filepath, "rb").read()
            ).hexdigest()
            if actual_hash != expected_hash:
                errors.append(
                    f"File hash mismatch: {relpath} "
                    f"(expected {expected_hash}, got {actual_hash})"
                )

        # --- Hook hash verification ---
        for hook_name, expected_hash in manifest.get("hook", {}).items():
            hook_path = os.path.join(
                project_dir, ".git", "hooks", hook_name
            )
            if not os.path.exists(hook_path):
                errors.append(
                    f"Hook hash mismatch: .git/hooks/{hook_name} (hook missing)"
                )
                continue
            actual_hash = hashlib.sha256(
                open(hook_path, "rb").read()
            ).hexdigest()
            if actual_hash != expected_hash:
                errors.append(
                    f"Hook hash mismatch: .git/hooks/{hook_name} "
                    f"(expected {expected_hash}, got {actual_hash})"
                )

    if errors:
        for err in errors:
            print(f"selftest FAIL: {err}", file=sys.stderr)
        return 1

    print("selftest OK: Megaplan install is internally consistent.")
    return 0


def cmd_selftest_imports(project_dir):
    """Check that framework modules import without error.

    Runs in a subprocess via ``--selftest-imports <project_dir>`` so the
    ``sys.path`` mutation does not leak into the parent process.
    """
    sys.path.insert(
        0, os.path.join(project_dir, "scripts", "megaplan")
    )
    for mod in (
        "_mdparse",
        "_wiki_map",
        "validate_backlog",
        "verify_workflow",
        "ingest_wiki",
        "validate_wiki",
    ):
        try:
            __import__(mod)
        except Exception as e:
            print(
                f"selftest FAIL: {mod} import error: {e}",
                file=sys.stderr,
            )
            return 1
    return 0


def main():
    parser = argparse.ArgumentParser(
        description="Megaplan workflow gate enforcement (Karpathy 3-Layer)"
    )
    parser.add_argument(
        "--selftest",
        action="store_true",
        help="Verify the install in --project-dir is internally consistent.",
    )
    parser.add_argument(
        "--project-dir",
        default=".",
        help="Project directory for --selftest (default: current directory).",
    )
    # Hidden flag: runs import checks in a subprocess (not shown in --help).
    parser.add_argument(
        "--selftest-imports",
        metavar="DIR",
        help=argparse.SUPPRESS,
    )
    subparsers = parser.add_subparsers(dest="command")
    subparsers.required = False

    check_parser = subparsers.add_parser(
        "check",
        help="Verify prerequisites for advancing to the next workflow step",
    )
    check_parser.add_argument("b_item", nargs="?", default="", help="Path to the B-item .md file")
    check_parser.add_argument(
        "--run-verifier",
        action="store_true",
        help="Execute Layer 2 verification commands (tests, lint, typecheck)",
    )
    check_parser.add_argument(
        "--project-dir",
        default=".",
        help="Path to project root directory",
    )

    status_parser = subparsers.add_parser(
        "status",
        help="Show current workflow state of a B-item",
    )
    status_parser.add_argument("b_item", nargs="?", default="", help="Path to the B-item .md file")
    status_parser.add_argument(
        "--project-dir",
        default=".",
        help="Path to project root directory",
    )

    args = parser.parse_args()

    if args.selftest_imports:
        sys.exit(cmd_selftest_imports(args.selftest_imports))
    if args.selftest:
        sys.exit(cmd_selftest(args))
    if args.command == "check":
        sys.exit(cmd_check(args))
    elif args.command == "status":
        sys.exit(cmd_status(args))
    else:
        parser.print_help()
        sys.exit(1)


if __name__ == "__main__":
    main()
