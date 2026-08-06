"""Tests for the user-facing install docs (README, AGENTS.md, SKILL.md, next-steps).

Covers B4: pipe-args in the one-liner, harness compatibility table,
self-test exit code, next-steps content, and marketplace install paths.
"""
import re
import subprocess
import sys
from pathlib import Path
from unittest.mock import patch

import pytest

REPO_ROOT = Path(__file__).parent.parent
README = REPO_ROOT / "README.md"
AGENTS = REPO_ROOT / "AGENTS.md"
SKILL = REPO_ROOT / "skills" / "megaplan" / "SKILL.md"
METHODOLOGY = REPO_ROOT / "docs" / "methodology.md"
BACKLOG_TEMPLATE = REPO_ROOT / "templates" / "backlog.md"
BOOTSTRAP = REPO_ROOT / "scripts" / "bootstrap.py"


# --------------------------------------------------------------------------- #
# B4: user-facing install UX
# --------------------------------------------------------------------------- #


def test_readme_one_liner_uses_python3_dash():
    """The README's one-liner uses `python3 -` (not bare `python3`)."""
    content = README.read_text()
    assert "python3 -" in content, "README.md must use `python3 -` in the one-liner (so flags pass through the pipe)"


def test_readme_documents_pipe_args():
    """The README has an explicit example showing how to pass --ref through the pipe."""
    content = README.read_text()
    assert "python3 - --" in content or "python3 - <flags>" in content, (
        "README.md must show how to pass flags through the pipe (e.g., `python3 - --ref v2.0.0`)"
    )


def test_harness_table_includes_cursor():
    content = README.read_text()
    assert "Cursor" in content, "README.md harness table must include Cursor"


def test_harness_table_includes_aider():
    content = README.read_text()
    assert "Aider" in content, "README.md harness table must include Aider"


def test_harness_table_includes_windsurf():
    content = README.read_text()
    assert "Windsurf" in content, "README.md harness table must include Windsurf"


def test_harness_table_includes_copilot():
    content = README.read_text()
    assert "Copilot" in content or "copilot" in content, (
        "README.md harness table must include Copilot (or GitHub Copilot)"
    )


def test_readme_troubleshooting_has_python_version():
    content = README.read_text()
    if "Troubleshooting" not in content:
        pytest.skip("README.md has no Troubleshooting section")
    troubleshooting_start = content.find("Troubleshooting")
    troubleshooting = content[troubleshooting_start:]
    assert "Python" in troubleshooting[:2000] and ("3.10" in troubleshooting or "3.12" in troubleshooting), (
        "README.md Troubleshooting section must include a Python version entry"
    )


def test_readme_marketplace_section():
    content = README.read_text()
    assert "Marketplace" in content or "marketplace" in content, (
        "README.md must have a Marketplace install section"
    )


def test_next_steps_uses_relative_paths(tmp_path):
    """bootstrap.main()'s Next steps use project-relative paths, not absolute."""
    sys.path.append(str(REPO_ROOT / "scripts"))
    import bootstrap
    project_dir = tmp_path / "project"
    project_dir.mkdir()
    (project_dir / ".git").mkdir()
    (project_dir / ".git" / "hooks").mkdir()
    with patch("sys.argv", [
        "bootstrap.py",
        "--from-local", str(REPO_ROOT),
        "--ref", "main",
        "--project-dir", str(project_dir),
    ]):
        bootstrap.main()
    src = BOOTSTRAP.read_text()
    import re
    m = re.search(r"def _print_next_steps.*?(?=\n\ndef |\nclass |\Z)", src, re.DOTALL)
    assert m, "could not locate _print_next_steps in bootstrap.py"
    fn_body = m.group(0)
    assert "os.path.abspath(project_dir)" not in fn_body, (
        "_print_next_steps should use project-relative paths, not os.path.abspath(project_dir)"
    )


def test_next_steps_explains_b_item_creation(tmp_path):
    """The bootstrap's _print_next_steps mentions copying _template.md to 0-B1.md."""
    src = BOOTSTRAP.read_text()
    import re
    m = re.search(r"def _print_next_steps.*?(?=\n\ndef |\nclass |\Z)", src, re.DOTALL)
    assert m
    fn_body = m.group(0)
    assert "_template.md" in fn_body and "0-B1.md" in fn_body, (
        "_print_next_steps should mention copying _template.md to 0-B1.md"
    )


def test_next_steps_points_to_example(tmp_path):
    """The bootstrap's _print_next_steps mentions the example project URL."""
    src = BOOTSTRAP.read_text()
    import re
    m = re.search(r"def _print_next_steps.*?(?=\n\ndef |\nclass |\Z)", src, re.DOTALL)
    assert m
    fn_body = m.group(0)
    assert "github.com/Gamebreack/megaplan" in fn_body and "examples" in fn_body, (
        "_print_next_steps should point at the example project"
    )


def test_self_test_failure_exit_code_nonzero(tmp_path):
    """When self-test fails, bootstrap.main() returns non-zero."""
    sys.path.append(str(REPO_ROOT / "scripts"))
    import bootstrap
    project_dir = tmp_path / "project"
    project_dir.mkdir()
    (project_dir / ".git").mkdir()
    (project_dir / ".git" / "hooks").mkdir()
    bootstrap.lay_out_framework(
        str(REPO_ROOT), str(project_dir), force=False
    )
    manifest = project_dir / "docs" / "megaplan" / ".integrity-manifest.json"
    if manifest.exists():
        manifest.unlink()
    with patch("sys.argv", [
        "bootstrap.py",
        "--from-local", str(REPO_ROOT),
        "--ref", "main",
        "--project-dir", str(project_dir),
    ]):
        rc = bootstrap.main()
    assert rc != 0, "bootstrap should return non-zero when self-test fails"


def test_backlog_template_no_templates_path():
    content = BACKLOG_TEMPLATE.read_text()
    assert "backlog-items/_template.md" in content or "<!-- templates/backlog-item.md" in content, (
        "templates/backlog.md should reference the new template path or have a comment marking the change"
    )


def test_agents_md_under_kiss_limit():
    content = AGENTS.read_text()
    lines = content.count("\n") + 1
    assert lines <= 200, f"AGENTS.md is {lines} lines, exceeds the 200-line K.I.S.S. limit"


def test_no_scripts_megaplan_tracked_in_repo():
    """No file under scripts/megaplan/ is tracked in git."""
    import subprocess
    result = subprocess.run(
        ["git", "ls-files", "scripts/megaplan/"],
        cwd=str(REPO_ROOT),
        capture_output=True,
        text=True,
    )
    assert result.stdout.strip() == "", f"Found tracked files under scripts/megaplan/: {result.stdout}"


# --------------------------------------------------------------------------- #
# D-B3: the red/green evidence file is committed audit trail
# --------------------------------------------------------------------------- #

WORKFLOW_STATE_REL = "docs/megaplan/.workflow-state.json"


def test_workflow_state_is_not_gitignored():
    """The red/green evidence file is committed, so nothing may ignore it."""
    import subprocess

    result = subprocess.run(
        ["git", "check-ignore", "-v", WORKFLOW_STATE_REL],
        cwd=str(REPO_ROOT),
        capture_output=True,
        text=True,
    )
    assert result.returncode != 0, (
        f"{WORKFLOW_STATE_REL} is gitignored by: {result.stdout.strip()}"
    )


def test_methodology_documents_the_workflow_state_conflict_hazard():
    """`.workflow-state.json` is documented as committed, with the conflict hazard."""
    content = METHODOLOGY.read_text()
    windows = [
        content[max(0, m - 400) : m + 400]
        for m in _all_indexes(content, ".workflow-state.json")
    ]
    assert windows, "methodology.md must mention docs/megaplan/.workflow-state.json"
    assert any(
        "committed" in w and "conflict" in w.lower() for w in windows
    ), (
        "methodology.md must state that .workflow-state.json is committed and that "
        "parallel agents conflict on it"
    )


def test_target_deletion_prefix_is_documented_for_authors():
    """A `-`-prefixed `Target` path means "must NOT exist" — say so where authors look."""
    for doc in (REPO_ROOT / "templates" / "backlog-item.md", METHODOLOGY):
        assert "must NOT exist" in doc.read_text(), (
            f"{doc.name} must document the `-` Target prefix for deletions"
        )


def _all_indexes(haystack, needle):
    start = 0
    while True:
        found = haystack.find(needle, start)
        if found == -1:
            return
        yield found
        start = found + 1


# --------------------------------------------------------------------------- #
# E-B1: `review` satisfies a dependency (D-B5.B3)
# --------------------------------------------------------------------------- #


def test_methodology_documents_review_satisfies_a_dependency():
    """`review` satisfies a dependency, and why `done` cannot be required.

    An agent may never write `done` (D-B5), so a dependency check that only
    accepted `done`/`superseded` made every cycle self-blocking the moment its
    items reached `review` and awaited the operator (D-B5.B3).
    """
    content = METHODOLOGY.read_text()
    windows = [
        content[max(0, m - 300) : m + 500]
        for m in _all_indexes(content, "satisfies a dependency")
    ]
    assert windows, "methodology.md must state that `review` satisfies a dependency"
    assert any("`review`" in w for w in windows), (
        "the dependency-satisfaction statement must name `review`"
    )
    assert any(
        "never write" in w.lower() and "done" in w.lower() for w in windows
    ), (
        "methodology.md must explain that requiring `done` would self-block "
        "every cycle, since an agent may never write it"
    )


# --------------------------------------------------------------------------- #
# D-B7: no core script depends on the extracted wiki add-on
# --------------------------------------------------------------------------- #


def test_no_core_script_imports_contrib():
    """No core script imports the extracted wiki add-on.

    A prose pointer to `contrib/wiki/` is fine (bootstrap prints one when
    `--with-wiki` is used); an *import* or a `sys.path` entry is not.
    """
    import ast

    WIKI_MODULES = {"ingest_wiki", "validate_wiki", "_wiki_map"}
    offenders = []
    for py in sorted((REPO_ROOT / "scripts").glob("*.py")):
        text = py.read_text()
        tree = ast.parse(text)
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                names = [a.name for a in node.names]
            elif isinstance(node, ast.ImportFrom):
                names = [node.module or ""]
            else:
                continue
            for name in names:
                root = name.split(".")[0]
                if root in WIKI_MODULES or root == "contrib":
                    offenders.append(f"{py.name}: imports {name}")
        for lineno, line in enumerate(text.splitlines(), 1):
            if "sys.path" in line and "contrib" in line:
                offenders.append(f"{py.name}:{lineno}: sys.path points at contrib/")
    assert not offenders, f"core scripts still depend on the wiki add-on: {offenders}"

    for gone in ("ingest_wiki.py", "validate_wiki.py", "_wiki_map.py"):
        assert not (REPO_ROOT / "scripts" / gone).exists(), (
            f"scripts/{gone} must move to contrib/wiki/"
        )
    assert (REPO_ROOT / "contrib" / "wiki" / "README.md").exists(), (
        "contrib/wiki/README.md pointer must exist"
    )


# --------------------------------------------------------------------------- #
# D-B9: AGENTS.md is generated; SKILL.md is a pointer
# --------------------------------------------------------------------------- #


def test_committed_agents_md_matches_generator_output():
    """`AGENTS.md` on disk is exactly what `compile_agents.py` emits."""
    sys.path.append(str(REPO_ROOT / "scripts"))
    import compile_agents

    expected = compile_agents.compile_agents(METHODOLOGY.read_text())
    assert AGENTS.read_text() == expected, (
        "AGENTS.md is stale — run python scripts/compile_agents.py"
    )


def test_skill_md_is_at_most_40_lines():
    lines = SKILL.read_text().splitlines()
    assert len(lines) <= 40, f"SKILL.md is {len(lines)} lines, must be <= 40"


def test_methodology_carries_the_kiss_section_agent_marked():
    """The K.I.S.S./anti-bloat content lives in methodology.md, agent-marked."""
    content = METHODOLOGY.read_text()
    assert "K.I.S.S." in content, "methodology.md must carry the K.I.S.S. section"

    idx = content.index("K.I.S.S.")
    heading_start = content.rindex("\n#", 0, idx)
    next_heading = content.find("\n## ", idx)
    section = content[heading_start : next_heading if next_heading != -1 else len(content)]
    assert "<!-- agent -->" in section, (
        "the K.I.S.S. section must be <!-- agent -->-marked so it reaches AGENTS.md"
    )


def test_no_rationale_prose_reaches_agents_md():
    """Three phrases that exist only inside <!-- human --> blocks stay out."""
    agents = AGENTS.read_text()
    for phrase in (
        "An AI session starts with zero memory",
        "Canonical patterns",
        "Why it works for AI agents",
    ):
        assert phrase not in agents, f"rationale leaked into AGENTS.md: {phrase!r}"


def _relative_links(text):
    import re

    for label, target in re.findall(r"\[([^\]]*)\]\(([^)]+)\)", text):
        target = target.split("#")[0].strip()
        if not target or target.startswith(("http://", "https://", "mailto:")):
            continue
        yield label, target


def test_every_relative_link_resolves():
    """Relative links in AGENTS.md, SKILL.md, README.md, methodology.md resolve."""
    broken = []
    for doc in (AGENTS, SKILL, README, METHODOLOGY):
        for label, target in _relative_links(doc.read_text()):
            resolved = (doc.parent / target).resolve()
            if not resolved.exists():
                broken.append(f"{doc.relative_to(REPO_ROOT)}: [{label}]({target})")
    assert not broken, f"broken relative links: {broken}"


def test_only_the_contrib_pointer_mentions_wiki_in_core():
    """D-B7's grep criterion.

    `grep -rn wiki scripts/ templates/ AGENTS.md` must return only the pointer —
    `bootstrap.py`'s `--with-wiki` rejection, which the item's own scope requires
    it to keep so the flag errors instead of silently doing nothing.
    """
    hits = []
    candidates = [
        *sorted((REPO_ROOT / "scripts").rglob("*")),
        *sorted((REPO_ROOT / "templates").rglob("*")),
        AGENTS,
    ]
    for path in candidates:
        if not path.is_file() or "__pycache__" in str(path):
            continue
        if (REPO_ROOT / "scripts" / "megaplan") in path.parents:
            continue  # a local bootstrap install, untracked and gitignored
        for lineno, line in enumerate(path.read_text(errors="ignore").splitlines(), 1):
            if "wiki" in line.lower():
                hits.append(f"{path.relative_to(REPO_ROOT)}:{lineno}: {line.strip()}")

    unexpected = [h for h in hits if not h.startswith("scripts/bootstrap.py:")]
    assert not unexpected, f"core still mentions the wiki outside the pointer: {unexpected}"
    assert any("contrib/wiki/" in h for h in hits), (
        "bootstrap.py must keep the --with-wiki rejection pointing at contrib/wiki/"
    )


def test_pyproject_testpaths_excludes_contrib():
    """Core must be independently testable — that is the point of the extraction."""
    content = (REPO_ROOT / "pyproject.toml").read_text()
    testpaths = re.search(r"testpaths\s*=\s*\[([^\]]*)\]", content)
    assert testpaths, "pyproject.toml must declare pytest testpaths"
    assert "contrib" not in testpaths.group(1), (
        f"contrib must not be collected by a bare pytest run: {testpaths.group(1)}"
    )


def test_contrib_readme_documents_its_opt_in_run():
    """An unrun add-on rots — the README must say how to run it, and say that."""
    content = (REPO_ROOT / "contrib" / "wiki" / "README.md").read_text()
    assert "pytest contrib" in content, (
        "contrib/wiki/README.md must document the opt-in run (`pytest contrib`)"
    )
    assert "rot" in content.lower(), (
        "contrib/wiki/README.md must state that an unrun add-on rots"
    )


# --------------------------------------------------------------------------- #
# D-B2: the committed self-install is gone, and stays gone
# --------------------------------------------------------------------------- #


def _git_out(*args):
    import subprocess

    return subprocess.run(
        ["git", *args], cwd=str(REPO_ROOT), capture_output=True, text=True
    )


def test_duplicated_methodology_and_manifest_are_not_tracked():
    """D-B2 deleted both; nothing may re-add them.

    `docs/megaplan/methodology.md` was a byte-identical dupe of
    `docs/methodology.md`, and the manifest belongs to an install, not the source.
    """
    for path in ("docs/megaplan/methodology.md", "docs/megaplan/.integrity-manifest.json"):
        assert _git_out("ls-files", path).stdout.strip() == "", (
            f"{path} is tracked again — D-B2 removed it"
        )


def test_spec_md_is_ignored_not_tracked_and_the_choice_is_documented():
    """`SPEC.md` was both tracked and ignored, which is incoherent. Pick one."""
    assert _git_out("ls-files", "SPEC.md").stdout.strip() == "", (
        "SPEC.md must not be tracked — it is a per-item ephemeral artifact"
    )
    assert _git_out("check-ignore", "-q", "SPEC.md").returncode == 0, (
        "SPEC.md must be gitignored"
    )
    content = README.read_text()
    assert "SPEC.md" in content and ".gitignore" in content, (
        "README.md must document that SPEC.md is ignored rather than tracked"
    )


# --------------------------------------------------------------------------- #
# D-B8: git is a documented prerequisite of the clone-based bootstrap
# --------------------------------------------------------------------------- #


def _run_cli(*args, cwd=None):
    import subprocess

    return subprocess.run(
        [sys.executable, str(REPO_ROOT / "scripts" / "megaplan.py"), *args],
        cwd=str(cwd or REPO_ROOT),
        capture_output=True,
        text=True,
        timeout=120,
    )


def test_cli_init_with_wiki_directs_the_user_to_contrib(tmp_path):
    """D-B7's sixth bullet, on the front door this time.

    `bootstrap.py --with-wiki` explains where the add-on went; the unified CLI
    used to die at argparse with `unrecognized arguments: --with-wiki` and no
    direction at all.
    """
    result = _run_cli("init", "--with-wiki", "--project-dir", str(tmp_path))
    output = result.stdout + result.stderr
    assert result.returncode != 0, f"init --with-wiki must fail, got rc=0: {output}"
    assert "contrib/" in output, (
        f"init --with-wiki must direct the user to contrib/: {output!r}"
    )
    assert "Traceback" not in output, output


BACKLOG = REPO_ROOT / "docs" / "megaplan" / "backlog.md"
D_B12 = REPO_ROOT / "docs" / "megaplan" / "backlog-items" / "D-B12.md"


def _status_vocabulary(text):
    """The `Status vocabulary` section of a backlog index."""
    start = text.index("## Status vocabulary")
    end = text.index("\n## ", start + 1)
    return text[start:end]


def test_backlog_status_vocabulary_lists_review():
    """D-B5 added `review`; the framework's own index never learned about it."""
    section = _status_vocabulary(BACKLOG.read_text())
    assert "`review`" in section, (
        f"docs/megaplan/backlog.md must list `review`: {section}"
    )


def test_backlog_drift_note_does_not_send_the_reader_to_done():
    """`done` is the operator's word — a drift note may not tell an agent to write it."""
    section = _status_vocabulary(BACKLOG.read_text())
    assert "mark it `done`" not in section, (
        "docs/megaplan/backlog.md still instructs marking drifted work `done`: "
        f"{section}"
    )


def test_d_b12_notes_carry_the_core_loc_arithmetic():
    """The LOC figure is only useful if the operator can check the addition."""
    notes = D_B12.read_text()
    notes = notes[notes.index("## Notes"):]
    marker = "<!-- core-loc -->"
    assert marker in notes, (
        f"D-B12's Notes must carry a {marker}-marked per-file LOC table"
    )
    table = notes[notes.index(marker):]
    table = table[: table.index("<!-- /core-loc -->")]
    per_file, total = {}, None
    for line in table.splitlines():
        m = re.match(r"^\|\s*`?(scripts/[\w./-]+\.py)`?\s*\|\s*([0-9,]+)\s*\|", line)
        if m:
            per_file[m.group(1)] = int(m.group(2).replace(",", ""))
        m = re.match(r"^\|\s*\*\*total\*\*\s*\|\s*\*\*([0-9,]+)\*\*\s*\|", line, re.I)
        if m:
            total = int(m.group(1).replace(",", ""))
    assert per_file, f"no per-file rows found in the core-loc table: {table}"
    assert total is not None, f"no **total** row found in the core-loc table: {table}"
    assert sum(per_file.values()) == total, (
        f"core-loc arithmetic does not add up: {sum(per_file.values())} != {total}"
    )
    # D-B12.B1: compare against D-B12's closing commit in git history, not the live tree,
    # so historical measurement verification does not freeze future script modifications.
    git_log_res = subprocess.run(
        ["git", "log", "-1", "--format=%H", "--", "docs/megaplan/backlog-items/D-B12.md"],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        check=True,
    )
    commit_sha = git_log_res.stdout.strip()
    for rel, claimed in per_file.items():
        show_res = subprocess.run(
            ["git", "show", f"{commit_sha}:{rel}"],
            cwd=REPO_ROOT,
            capture_output=True,
            text=True,
            check=True,
        )
        actual = len(show_res.stdout.splitlines())
        assert actual == claimed, f"{rel} at commit {commit_sha[:7]}: table says {claimed}, commit had {actual}"


def test_readme_documents_git_as_a_prerequisite():
    """The installer shells out to `git clone`, so `git` must be a stated prereq."""
    content = README.read_text()
    prereq_lines = [
        line for line in content.splitlines() if "prerequisit" in line.lower()
    ]
    assert prereq_lines, "README.md must state the prerequisites"
    # Bolded, so a passing mention like "any git repo" cannot satisfy it.
    assert any(
        re.search(r"\*\*git(?: for windows)?\*\*", line, re.IGNORECASE)
        for line in prereq_lines
    ), f"README.md must name git as a prerequisite: {prereq_lines}"
