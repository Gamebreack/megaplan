#!/usr/bin/env python3
"""Dumb-install bootstrap for the Megaplan framework (Python 3.10+ and git).

    curl -sSL .../megaplan/main/scripts/bootstrap.py | python3 -

Shallow-clones the framework at the requested ref, lays the files out, installs
the pre-commit hook, self-tests. Re-runs skip existing files; --force overwrites.
This file lives only in the framework repo — it is fetched by URL, never laid out.
"""
import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

REPO_OWNER = "Gamebreack"
REPO_NAME = "megaplan"
REPO_URL = f"https://github.com/{REPO_OWNER}/{REPO_NAME}.git"

GIT_MISSING_MSG = (
    "Error: `git` was not found on PATH. Megaplan's bootstrap installs by "
    "cloning the framework repo; install git (or pass --from-local PATH to "
    "use a checkout you already have)."
)
WITH_WIKI_REMOVED_MSG = (
    "Error: --with-wiki was removed. The AI wiki is now an optional add-on at "
    "contrib/wiki/ in the megaplan repo; copy it in by hand if you want it."
)

# (source_path_in_framework, dest_path_in_project)
LAYOUT = [
    ("AGENTS.md", "AGENTS.md"),
    ("docs/methodology.md", "docs/megaplan/methodology.md"),
    ("templates/megaplan.md", "docs/megaplan/megaplan.md"),
    ("templates/backlog.md", "docs/megaplan/backlog.md"),
    ("templates/glossary.md", "docs/megaplan/glossary.md"),
    ("templates/backlog-item.md", "docs/megaplan/backlog-items/_template.md"),
    ("templates/adr.md", "docs/megaplan/adr/_template.md"),
]
# Framework scripts, all under scripts/megaplan/ in the project.
SCRIPT_FILES = [
    "_mdparse.py",
    "compile_agents.py",
    "compile_spec.py",
    "validate_backlog.py",
    "verify_workflow.py",
    "setup_hooks.py",
    "megaplan.py",
    "bootstrap.py",
    "review_packet.py",
]
MANIFEST_REL = ("docs", "megaplan", ".integrity-manifest.json")

# Strict semver tag: v1.2.3, v1.2.3-rc1. Not v2.0.0-fix, not v1.
_TAG_RE = re.compile(r"^v\d+\.\d+\.\d+(-[A-Za-z0-9.]*[0-9][A-Za-z0-9.]*)?$")
_TEXT_EXTENSIONS = {".md", ".py"}

# Framework-repo path -> project path, applied inside laid-out text files.
# Every relocating LAYOUT entry is a rewrite; these are the extras.
USER_PROJECT_PATH_REWRITES = [
    ("scripts/", "scripts/megaplan/"),
    ("references/methodology.md", "docs/megaplan/methodology.md"),
    ("examples/simple-todo-api/", f"https://github.com/{REPO_OWNER}/{REPO_NAME}/tree/main/examples/simple-todo-api/"),
] + [(s, d) for s, d in LAYOUT if s != d]


# --- clone -------------------------------------------------------------------

def git_available():
    """True when a `git` executable is on PATH."""
    return shutil.which("git") is not None


def _run_git(args):
    return subprocess.run(["git", *args], capture_output=True, text=True, timeout=300)


def _version_key(tag):
    """Sort key for a `_TAG_RE` tag; a release sorts above its pre-releases."""
    core, _, pre = tag[1:].partition("-")
    return (tuple(int(n) for n in core.split(".")), 0 if pre else 1, pre)


def resolve_default_ref(url=REPO_URL):
    """Newest semver tag at `url`, or None meaning "git picks the default branch".

    Any failure (no network, no tags) degrades to None with a warning.
    """
    result = _run_git(["ls-remote", "--tags", "--refs", url])
    if result.returncode != 0:
        print(
            "warning: could not list remote tags "
            f"({result.stderr.strip() or 'git ls-remote failed'}); "
            "using the default branch",
            file=sys.stderr,
        )
        return None
    tags = [
        t
        for t in (
            ln.partition("\t")[2].strip().removeprefix("refs/tags/")
            for ln in result.stdout.splitlines()
        )
        if _TAG_RE.match(t)
    ]
    return max(tags, key=_version_key) if tags else None


def clone_framework(dest, ref=None, url=REPO_URL):
    """Shallow-clone `url` at `ref` into `dest`; returns `dest`.

    `ref` goes to `--branch`, which accepts tags and branches alike.
    """
    args = ["clone", "--depth", "1", "--quiet"]
    if ref:
        args += ["--branch", ref]
    result = _run_git([*args, url, str(dest)])
    if result.returncode != 0:
        raise RuntimeError(
            f"git clone failed (rc={result.returncode}): "
            f"{result.stderr.strip() or 'no stderr'}"
        )
    return str(dest)


# --- path rewriting + copy ---------------------------------------------------

class PathRewriter:
    """Longest-match-first path substitution over text content.

    Each rule carries a negative lookahead for the part of `to_path` that
    extends past `from_path`, so applying a rule twice is a no-op.
    """

    def __init__(self, substitutions):
        self._rules = []
        for frm, to in sorted(substitutions, key=lambda x: len(x[0]), reverse=True):
            if not frm:
                continue
            suffix = to[len(frm):] if len(frm) <= len(to) else ""
            pattern = re.escape(frm) + (r"(?!" + re.escape(suffix) + r")" if suffix else "")
            self._rules.append((re.compile(pattern), to))

    def rewrite(self, text):
        for compiled, to in self._rules:
            text = compiled.sub(to, text)
        return text


def _sha256(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def _copy_file(src, dst, rewriter=None, *, force):
    """Copy `src` to `dst`, rewriting paths in text content when `rewriter`.

    Returns True if written, False if skipped (dst exists and not force).
    """
    if os.path.exists(dst) and not force:
        return False
    if os.path.exists(dst) and os.path.realpath(src) == os.path.realpath(dst):
        return True
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    if rewriter is None or os.path.splitext(src)[1].lower() not in _TEXT_EXTENSIONS:
        shutil.copy2(src, dst)
        return True
    with open(src, "r", encoding="utf-8") as f:
        content = rewriter.rewrite(f.read())
    with open(dst, "w", encoding="utf-8") as f:
        f.write(content)
    try:
        shutil.copymode(src, dst)
    except OSError:
        pass
    return True


# --- integrity manifest ------------------------------------------------------

def _write_integrity_manifest(project_dir, results, force, framework_root=None):
    """Write `docs/megaplan/.integrity-manifest.json`: `{files: {}, presence: [], hook: {}}`.

    Framework-owned scripts (`scripts/megaplan/*.py`) are stored in `files` (hashed).
    User-owned docs (`docs/megaplan/*`, `AGENTS.md`, etc.) are stored in `presence` (presence checked).
    Nothing is written when `project_dir` IS `framework_root` (the dogfood
    case) — the framework's own files are outside install-manifest scope.
    """
    if framework_root is not None and os.path.realpath(project_dir) == os.path.realpath(
        framework_root
    ):
        return
    manifest_path = os.path.join(project_dir, *MANIFEST_REL)
    files, presence, hook = {}, [], {}
    if not force and os.path.exists(manifest_path):
        try:
            with open(manifest_path, "r") as f:
                existing = json.load(f)
            files = existing.get("files", {})
            presence = existing.get("presence", [])
            hook = existing.get("hook", {})
        except (json.JSONDecodeError, OSError):
            pass
    for dst_path, status in results:
        if status in ("written", "skipped") and os.path.exists(dst_path):
            rel = os.path.relpath(dst_path, project_dir)
            if rel.startswith(os.path.join("scripts", "megaplan")):
                files[rel] = _sha256(dst_path)
            else:
                if rel not in presence:
                    presence.append(rel)
    # Never create an empty manifest where none existed, so that a *deleted*
    # manifest keeps surfacing as a self-test failure on a non-force re-run.
    if not files and not presence and not hook and not os.path.exists(manifest_path):
        return
    os.makedirs(os.path.dirname(manifest_path), exist_ok=True)
    with open(manifest_path, "w") as f:
        json.dump({"files": files, "presence": presence, "hook": hook}, f, indent=2)


def _update_manifest_hook_hash(project_dir, hook_path):
    """Record an installed hook's SHA-256 in the integrity manifest."""
    manifest_path = os.path.join(project_dir, *MANIFEST_REL)
    if not os.path.exists(manifest_path):
        return
    try:
        with open(manifest_path, "r") as f:
            manifest = json.load(f)
    except (json.JSONDecodeError, OSError):
        manifest = {"files": {}, "presence": []}
    manifest.setdefault("hook", {})
    manifest.setdefault("presence", [])
    if os.path.exists(hook_path):
        manifest["hook"][os.path.basename(hook_path)] = _sha256(hook_path)
    with open(manifest_path, "w") as f:
        json.dump(manifest, f, indent=2)


# --- lay-out -----------------------------------------------------------------

def lay_out_framework(src, project_dir, *, force=False, framework_root=None):
    """Copy the framework from `src` into `project_dir`.

    Text files go through `PathRewriter` unless `project_dir` IS
    `framework_root` (dogfooding), where the copy is byte-for-byte.
    """
    if framework_root is None:
        framework_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    same_repo = os.path.realpath(project_dir) == os.path.realpath(framework_root)
    rewriter = None if same_repo else PathRewriter(USER_PROJECT_PATH_REWRITES)
    plan = list(LAYOUT) + [
        (f"scripts/{f}", os.path.join("scripts", "megaplan", f)) for f in SCRIPT_FILES
    ]
    results = []
    for src_rel, dst_rel in plan:
        src_path, dst_path = os.path.join(src, src_rel), os.path.join(project_dir, dst_rel)
        if not os.path.exists(src_path):
            results.append((dst_path, "missing"))
            print(f"Warning: missing source file: {src_rel}", file=sys.stderr)
            continue
        written = _copy_file(src_path, dst_path, rewriter, force=force)
        results.append((dst_path, "written" if written else "skipped"))

    _ensure_spec_gitignored(project_dir)

    import time
    now = time.time()
    meth_path = os.path.join(project_dir, "docs", "megaplan", "methodology.md")
    agents_path = os.path.join(project_dir, "AGENTS.md")
    if os.path.exists(meth_path):
        meth_src = os.path.join(src, "docs", "methodology.md")
        src_mtime = os.stat(meth_src).st_mtime if os.path.exists(meth_src) else 0
        meth_mtime = max(now, src_mtime + 2.0)
        os.utime(meth_path, (meth_mtime, meth_mtime))
        if os.path.exists(agents_path):
            agents_mtime = meth_mtime + 2.0
            os.utime(agents_path, (agents_mtime, agents_mtime))

    if any(status == "written" for _, status in results):
        _write_integrity_manifest(project_dir, results, force, framework_root)
    return results


def _ensure_spec_gitignored(project_dir):
    """Add `SPEC.md` and `docs/megaplan/.hook-bypass.log` to `.gitignore`.

    Whole-line matching is deliberate: `# comment SPEC.md` and `!SPEC.md` must
    not be mistaken for an existing ignore rule.
    """
    gitignore_path = os.path.join(project_dir, ".gitignore")
    entries = ["SPEC.md", "docs/megaplan/.hook-bypass.log"]
    if not os.path.exists(gitignore_path):
        with open(gitignore_path, "w", encoding="utf-8") as f:
            f.write("\n".join(entries) + "\n")
        print("Notice: Created .gitignore with SPEC.md and docs/megaplan/.hook-bypass.log")
        return
    with open(gitignore_path, "r", encoding="utf-8") as f:
        lines = [line.strip() for line in f.read().splitlines()]
    missing = [e for e in entries if e not in lines]
    if missing:
        with open(gitignore_path, "a", encoding="utf-8") as f:
            f.write("\n" + "\n".join(missing) + "\n")
        print("Notice: Added SPEC.md to .gitignore")


# --- hook install + self-test ------------------------------------------------

def install_pre_commit_hook(project_dir, *, force=False):
    """Install the pre-commit hook via the laid-out `setup_hooks.py`.

    An existing hook is preserved unless `force` (the user may have
    customised it). Returns the hook path either way.
    """
    setup_hooks = os.path.join(project_dir, "scripts", "megaplan", "setup_hooks.py")
    if not os.path.exists(setup_hooks):
        raise FileNotFoundError(
            f"setup_hooks.py not found at {setup_hooks}; did the lay-out run?"
        )
    hook_target = Path(project_dir) / ".git" / "hooks" / "pre-commit"
    if hook_target.exists() and not force:
        _update_manifest_hook_hash(str(project_dir), str(hook_target))
        return hook_target
    os.makedirs(os.path.join(project_dir, ".git", "hooks"), exist_ok=True)
    args = [sys.executable, setup_hooks] + (["--yes"] if force else [])
    result = subprocess.run(args, cwd=project_dir, capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(
            f"setup_hooks.py failed (rc={result.returncode}): {result.stderr}"
        )
    _update_manifest_hook_hash(str(project_dir), str(hook_target))
    return hook_target


def self_test(project_dir):
    """Run `verify_workflow.py --selftest` in `project_dir`."""
    verify = os.path.join(project_dir, "scripts", "megaplan", "verify_workflow.py")
    if not os.path.exists(verify):
        print(f"self-test: {verify} not found", file=sys.stderr)
        return False
    result = subprocess.run(
        [sys.executable, verify, "--selftest", "--project-dir", project_dir],
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        print(f"self-test failed (rc={result.returncode}): {result.stderr}", file=sys.stderr)
    return result.returncode == 0


# --- main --------------------------------------------------------------------

def _parse_args():
    p = argparse.ArgumentParser(
        description="Bootstrap a project with the Megaplan framework"
    )
    p.add_argument("--ref", help="Version to install. Passed to `git clone --branch`, "
                                "so tags and branches both work. Default: newest "
                                "semver tag, else the repo's default branch.")
    p.add_argument("--project-dir", default=os.getcwd(),
                   help="Directory to install into (default: current).")
    p.add_argument("--with-wiki", action="store_true", help=argparse.SUPPRESS)
    p.add_argument("--force", action="store_true",
                   help="Overwrite existing files (default: skip).")
    p.add_argument("--from-local",
                   help="Install from a local checkout instead of cloning.")
    p.add_argument("--skip-self-test", action="store_true",
                   help="Skip the self-test at the end (not recommended).")
    p.add_argument("--skip-hook", action="store_true",
                   help="Skip the pre-commit hook install.")
    return p.parse_args()


def main():
    args = _parse_args()
    if args.with_wiki:
        print(WITH_WIKI_REMOVED_MSG, file=sys.stderr)
        return 1

    project_dir = os.path.abspath(args.project_dir)
    if not args.skip_hook and not os.path.isdir(os.path.join(project_dir, ".git")):
        print(
            f"Error: {project_dir} is not a git repository (no .git/ directory).",
            "Either run `git init` first or pass --skip-hook to install without the hook.",
            file=sys.stderr,
            sep="\n",
        )
        return 1

    # A local source needs neither git nor the network.
    if args.from_local:
        src = os.path.abspath(args.from_local)
        if not os.path.isdir(src):
            print(f"Error: --from-local path is not a directory: {src}", file=sys.stderr)
            return 1
        version = args.ref or "local"
        print(f"Megaplan bootstrap: version {version}")
        return _do_install(src, project_dir, version, args)

    if not git_available():
        print(GIT_MISSING_MSG, file=sys.stderr)
        return 1
    ref = args.ref or resolve_default_ref()
    version = ref or "default branch"
    print(f"Megaplan bootstrap: version {version}")
    with tempfile.TemporaryDirectory() as tmp:
        try:
            src = clone_framework(os.path.join(tmp, "megaplan"), ref=ref)
        except RuntimeError as e:
            print(f"Error: {e}", file=sys.stderr)
            return 1
        return _do_install(src, project_dir, version, args)


def _do_install(src, project_dir, version, args):
    """Lay out, install the hook, self-test. Returns a process exit code."""
    results = lay_out_framework(src, project_dir, force=args.force)
    written = sum(1 for _, s in results if s == "written")
    skipped = sum(1 for _, s in results if s == "skipped")
    print(f"Lay-out: {written} files written, {skipped} skipped.")

    if not args.skip_hook:
        try:
            install_pre_commit_hook(project_dir, force=args.force)
            print("Pre-commit hook installed.")
        except Exception as e:
            print(f"Warning: hook install failed: {e}", file=sys.stderr)

    self_test_ok = True
    if not args.skip_self_test:
        if self_test(project_dir):
            print("Self-test: OK")
        else:
            print("Self-test: FAILED (see above)", file=sys.stderr)
            self_test_ok = False

    _print_next_steps(version, project_dir)
    if not self_test_ok:
        print("Install completed with warnings (self-test failed)", file=sys.stderr)
        return 1
    return 0


def _print_next_steps(version, project_dir):
    print()
    print("Next steps:")
    print("  1. Edit docs/megaplan/megaplan.md to describe your project's vision.")
    print("  2. Copy docs/megaplan/backlog-items/_template.md to docs/megaplan/backlog-items/0-B1.md and fill it in.")
    print("  3. Read docs/megaplan/methodology.md for the full workflow.")
    print("  4. See a complete example at https://github.com/Gamebreack/megaplan/tree/main/examples/simple-todo-api.")
    print("  5. Re-run python scripts/megaplan/verify_workflow.py --selftest any time.")


if __name__ == "__main__":
    sys.exit(main())
