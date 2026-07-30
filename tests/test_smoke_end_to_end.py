"""D-B12 — end-to-end smoke test of the *installed* megaplan product.

Not a unit test: nothing here imports the framework. A throwaway git project is
bootstrapped from this working tree and then driven through the whole documented
lifecycle using only the documented CLI, exactly as a user would.

The module-scoped `smoke` fixture drives that sequence **once** and records every
subprocess under a label; each test then asserts on one recorded step, so a
failure names its own gate instead of a line number in a 300-line script. Set
`MEGAPLAN_SMOKE_TRANSCRIPT=<path>` to dump every recorded command and its output.
"""
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

pytestmark = pytest.mark.slow

REPO_ROOT = Path(__file__).parent.parent
BOOTSTRAP = REPO_ROOT / "scripts" / "bootstrap.py"
CLI = os.path.join("scripts", "megaplan", "megaplan.py")
COMPILE_SPEC = os.path.join("scripts", "megaplan", "compile_spec.py")
COMPILE_AGENTS = os.path.join("scripts", "megaplan", "compile_agents.py")
ITEM = os.path.join("docs", "megaplan", "backlog-items", "0-B1.md")
METHODOLOGY = os.path.join("docs", "megaplan", "methodology.md")

# --------------------------------------------------------------------------- #
# The project the smoke test builds
# --------------------------------------------------------------------------- #

PYPROJECT = """[tool.pytest.ini_options]
testpaths = ["tests"]
"""

GITIGNORE_EXTRA = """
__pycache__/
.pytest_cache/
docs/megaplan/.hook-bypass.log
"""

PLACEHOLDER_TEST = '''"""A passing test, so the suite is non-empty before any B-item starts."""


def test_the_suite_runs():
    assert True
'''

COLLECTION_ERROR_TEST = '''"""The canonical TDD red: import the module that does not exist yet."""
from src.temperature import celsius_to_fahrenheit


def test_freezing():
    assert celsius_to_fahrenheit(0) == 32.0
'''

FAILING_TEST = '''"""0-B1: Celsius to Fahrenheit.

The import sits inside each test on purpose: a module-level import of code that
does not exist yet is a *collection* error, and pytest prints no FAILED node id
for it (see D-B3.B3 in D-B12's Notes).
"""
import pytest


@pytest.mark.parametrize(
    "celsius,expected",
    [(0, 32.0), (100, 212.0), (37, 98.6), (-40, -40.0)],
)
def test_converts(celsius, expected):
    from src.temperature import celsius_to_fahrenheit

    assert celsius_to_fahrenheit(celsius) == expected


def test_rejects_below_absolute_zero():
    from src.temperature import celsius_to_fahrenheit

    with pytest.raises(ValueError):
        celsius_to_fahrenheit(-273.16)
'''

PRODUCTION_CODE = '''"""Temperature conversion (0-B1)."""

ABSOLUTE_ZERO_C = -273.15


def celsius_to_fahrenheit(celsius):
    """Convert `celsius` to Fahrenheit, rounded to one decimal place."""
    if celsius < ABSOLUTE_ZERO_C:
        raise ValueError(f"{celsius} is below absolute zero")
    return round(celsius * 9 / 5 + 32, 1)
'''

LEGACY_CODE = '''"""Superseded by src/temperature.py; deleted by 0-B1."""


def c_to_f(c):
    return c * 1.8 + 32
'''

ITEM_MD = """# 0-B1: Celsius to Fahrenheit conversion

## Metadata

| Field | Value |
|-------|-------|
| ID | 0-B1 |
| Status | in-progress |
| Workflow Step | document (pre) |
| Owner | — |
| Verification | TDD |
| Validated-by | — |
| Depends on | — |
| Target | src/temperature.py, src/__init__.py, tests/test_temperature.py, docs/megaplan/glossary.md |
| Last updated | 2026-07-30 |

## Outcome

A caller can convert a Celsius reading to Fahrenheit without writing the formula
by hand.

## Scope

- [ ] `celsius_to_fahrenheit` in `src/temperature.py` converts a Celsius reading,
      rounds to one decimal place, and rejects a temperature below absolute zero.

## Non-goals

- Fahrenheit to Celsius. Kelvin.

## Test plan

| Level | File | Intent |
|-------|------|--------|
| Unit | `tests/test_temperature.py` | freezing, boiling, body temperature, -40 (the crossover), and below absolute zero |

## Verification & Acceptance Criteria

- [ ] `pytest` passes.

## Traceability

- Glossary: `Celsius reading`.

## Notes

Authored by megaplan's own D-B12 smoke test. The project exists to exercise the
installed product; the conversion is real so that red and green are real.
"""

SECOND_ITEM_MD = """# 0-B2: Fahrenheit to Celsius conversion

## Metadata

| Field | Value |
|-------|-------|
| ID | 0-B2 |
| Status | superseded |
| Workflow Step | — |
| Owner | — |
| Verification | TDD |
| Validated-by | — |
| Depends on | — |
| Target | — |
| Last updated | 2026-07-30 |

## Outcome

Folded into 0-B1; kept for traceability.

## Scope

- [x] Superseded before any code was written.

## Test plan

| Level | File | Intent |
|-------|------|--------|
| — | — | Superseded. |

## Verification & Acceptance Criteria

- [x] Recorded as `superseded`, not deleted.

## Notes

Exists so the smoke test can stage two status changes in one commit and watch the
commit-msg hook refuse it.
"""

GLOSSARY_TERM = (
    "| Celsius reading | A temperature in degrees Celsius, as a number. "
    "| `celsius_to_fahrenheit(37)` | Not a string with a unit suffix. |"
)


# --------------------------------------------------------------------------- #
# Driver
# --------------------------------------------------------------------------- #


class Smoke:
    """Records every subprocess it runs against the throwaway project."""

    def __init__(self, proj):
        self.proj = Path(proj)
        self.steps = {}
        self.order = []

    def run(self, label, cmd, **kwargs):
        assert label not in self.steps, f"duplicate step label: {label}"
        result = subprocess.run(
            cmd,
            cwd=str(self.proj),
            capture_output=True,
            text=True,
            timeout=300,
            **kwargs,
        )
        self.steps[label] = result
        self.order.append(label)
        return result

    def cli(self, label, *args):
        return self.run(label, [sys.executable, CLI, *args])

    def check(self, label):
        return self.cli(label, "check", ITEM)

    def git(self, label, *args):
        return self.run(label, ["git", *args])

    def commit(self, label, message):
        return self.run(label, ["git", "commit", "-m", message])

    def compile_spec(self, label):
        return self.run(label, [sys.executable, COMPILE_SPEC, ITEM])

    def out(self, label):
        result = self.steps[label]
        return result.stdout + result.stderr

    def rc(self, label):
        return self.steps[label].returncode

    # --- project file helpers ---
    def write(self, rel, text):
        path = self.proj / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)
        return path

    def read(self, rel):
        return (self.proj / rel).read_text()

    def edit(self, rel, old, new):
        text = self.read(rel)
        assert old in text, f"{rel}: {old!r} not found"
        (self.proj / rel).write_text(text.replace(old, new, 1))

    def transcript(self):
        chunks = []
        for label in self.order:
            result = self.steps[label]
            chunks.append(
                f"$ # [{label}]\n$ {' '.join(str(a) for a in result.args)}\n"
                f"{(result.stdout + result.stderr).strip()}\n"
                f"(rc={result.returncode})\n"
            )
        return "\n".join(chunks)


def _add_index_row(smoke, row):
    text = smoke.read(os.path.join("docs", "megaplan", "backlog.md"))
    assert text.rstrip().endswith("|"), "backlog index header not found"
    smoke.write(
        os.path.join("docs", "megaplan", "backlog.md"), text.rstrip() + "\n" + row + "\n"
    )


def _set_step(smoke, step):
    """Advance the item's `Workflow Step` and recompile SPEC.md, as the docs say."""
    text = smoke.read(ITEM)
    current = [
        line for line in text.splitlines() if line.startswith("| Workflow Step |")
    ][0]
    smoke.edit(ITEM, current, f"| Workflow Step | {step} |")


# --------------------------------------------------------------------------- #
# The fixture: one full run of the product
# --------------------------------------------------------------------------- #


@pytest.fixture(scope="module")
def smoke(tmp_path_factory):
    if shutil.which("git") is None:  # pragma: no cover - environment guard
        pytest.skip("git is required for the end-to-end smoke test")
    proj = tmp_path_factory.mktemp("megaplan-smoke")
    s = Smoke(proj)

    # ---- 1. a fresh git project, installed from this working tree ----------
    s.run("git-init", ["git", "init", "--quiet"])
    s.git("git-config-email", "config", "user.email", "smoke@example.invalid")
    s.git("git-config-name", "config", "user.name", "Smoke Operator")
    s.run(
        "install",
        [
            sys.executable,
            str(BOOTSTRAP),
            "--from-local",
            str(REPO_ROOT),
            "--project-dir",
            str(proj),
        ],
    )

    # A Python project needs a test runner config; megaplan does not ship one.
    s.write("pyproject.toml", PYPROJECT)
    s.write("conftest.py", "")  # puts the project root on sys.path for `src.`
    s.write(os.path.join("tests", "test_placeholder.py"), PLACEHOLDER_TEST)
    gitignore = s.read(".gitignore")
    s.write(".gitignore", gitignore.rstrip() + GITIGNORE_EXTRA)

    # ---- 2. the very first commit of the installed tree --------------------
    s.git("stage-install", "add", "-A")
    s.commit("commit-install-bare", "chore: install megaplan")
    s.commit(
        "commit-install-skip",
        "chore: install megaplan\n\n[megaplan skip]",
    )

    # ---- 3. is the install trustworthy? -----------------------------------
    s.cli("selftest", "selftest", ".")
    s.run(
        "hooks-present",
        [
            "python3",
            "-c",
            "import os,sys;"
            "h=[os.path.join('.git','hooks',n) for n in ('pre-commit','commit-msg')];"
            "print([(p, os.path.exists(p), os.access(p, os.X_OK)) for p in h])",
        ],
    )

    # ---- 4. every documented subcommand and flag --------------------------
    nogit = proj.parent / "not-a-git-repo"
    nogit.mkdir(exist_ok=True)
    surface = {
        "cli-help": ["--help"],
        "cli-init-help": ["init", "--help"],
        "cli-check-help": ["check", "--help"],
        "cli-next-help": ["next", "--help"],
        "cli-status-help": ["status", "--help"],
        "cli-selftest-help": ["selftest", "--help"],
        "cli-review-help": ["review", "--help"],
        # `init`'s flags, without a network: bootstrap refuses a non-git dir
        # before it clones anything.
        "cli-init-flags": [
            "init", "--force", "--ref", "v2.0.0", "--project-dir", str(nogit),
        ],
        "cli-init-with-wiki": ["init", "--with-wiki", "--project-dir", str(nogit)],
        "cli-check-no-arg": ["check"],
        "cli-next": ["next"],
        "cli-next-dir": ["next", "."],
        "cli-status": ["status", "."],
        "cli-status-verifier": ["status", ".", "--run-verifier"],
        "cli-selftest-cwd": ["selftest"],
    }
    for label, args in surface.items():
        s.cli(label, *args)

    # ---- 5. document (pre): author a real B-item -------------------------
    s.write(ITEM, ITEM_MD)
    _add_index_row(
        s,
        "| 0-B1 | Celsius to Fahrenheit conversion | in-progress | — | — | "
        "[0-B1](backlog-items/0-B1.md) |",
    )
    s.edit(os.path.join("docs", "megaplan", "glossary.md"), "| | | | |", GLOSSARY_TERM)
    s.compile_spec("compile-spec-pre")

    # The CLI's remaining surface, now that an item exists.
    s.cli("cli-check-item", "check", ITEM)
    s.cli("cli-check-project-dir", "check", ITEM, "--project-dir", ".")
    s.cli("cli-check-run-verifier", "check", ITEM, "--run-verifier")
    s.cli("cli-review", "review", ITEM)
    s.cli("cli-review-md", "review", ITEM, "--format", "md")
    s.cli("cli-review-project-dir", "review", ITEM, "--project-dir", ".")

    # 5a. An empty suite: pytest exits 5, which the red gate reads as failure.
    placeholder = s.proj / "tests" / "test_placeholder.py"
    parked = s.proj / "tests" / "placeholder.parked"
    os.replace(placeholder, parked)
    s.run("empty-suite-pytest", ["python3", "-m", "pytest", "-q"])
    s.check("red-gate-on-empty-suite")
    os.replace(parked, placeholder)

    # 5b. The red gate, blocking: the suite passes, so there is no red.
    s.check("red-gate-blocks-while-suite-passes")

    # 5c. The canonical red — a test importing the module it is about to drive
    # into existence — is a collection error, and pytest names no FAILED node.
    s.write(os.path.join("tests", "test_collection_error.py"), COLLECTION_ERROR_TEST)
    s.check("red-gate-on-collection-error")
    (s.proj / "tests" / "test_collection_error.py").unlink()

    # 5d. The failing test, written first, shaped so the failure is a FAILED node.
    s.write(os.path.join("tests", "test_temperature.py"), FAILING_TEST)
    s.check("red-gate-passes-on-observed-failure")

    # ---- 6. red -> green -------------------------------------------------
    _set_step(s, "red")
    s.compile_spec("compile-spec-red")
    s.check("green-gate-blocks-while-test-still-fails")
    s.write(os.path.join("src", "temperature.py"), PRODUCTION_CODE)
    s.write(os.path.join("src", "__init__.py"), "")
    s.check("green-gate-passes-when-test-passes")

    # ---- 7. green -> blue -> document (post) -----------------------------
    _set_step(s, "green")
    s.compile_spec("compile-spec-green")
    s.check("blue-gate-passes")
    _set_step(s, "blue")
    s.compile_spec("compile-spec-blue")
    s.check("lint-gate-passes")

    # ---- 8. the claim gates ---------------------------------------------
    _set_step(s, "document (post)")
    s.compile_spec("compile-spec-post")
    s.check("claim-gate-blocks-on-unchecked-box")

    s.edit(ITEM, "- [ ] `celsius_to_fahrenheit`", "- [x] `celsius_to_fahrenheit`")
    s.edit(ITEM, "- [ ] `pytest` passes.", "- [x] `pytest` passes.")
    s.edit(
        ITEM,
        "| Target | src/temperature.py,",
        "| Target | src/missing.py, src/temperature.py,",
    )
    s.compile_spec("compile-spec-missing-target")
    s.check("claim-gate-blocks-on-missing-target-path")

    s.write(os.path.join("src", "legacy.py"), LEGACY_CODE)
    s.edit(ITEM, "| Target | src/missing.py,", "| Target | -src/legacy.py,")
    s.compile_spec("compile-spec-deletion-target")
    s.check("deletion-target-blocks-while-path-exists")

    (s.proj / "src" / "legacy.py").unlink()
    s.check("deletion-target-passes-once-path-is-gone")

    # ---- 9. the freshness gate ------------------------------------------
    os.utime(s.proj / METHODOLOGY, None)
    s.check("freshness-gate-blocks-on-stale-agents-md")
    s.run("regenerate-agents", [sys.executable, COMPILE_AGENTS])
    s.check("freshness-gate-passes-after-regeneration")
    s.git("agents-md-diff", "status", "--porcelain", "AGENTS.md")
    s.cli("selftest-after-authoring-an-item", "selftest", ".")
    # Keep the item's own diff clean whatever the regeneration did.
    s.git("restore-agents", "checkout", "--", "AGENTS.md")
    (s.proj / "AGENTS.md").touch()

    # ---- 10. the commit-msg hook ----------------------------------------
    s.git("stage-item", "add", "-A")
    s.commit("commit-msg-blocks-bare-message", "wip")
    s.commit("commit-item", "feat(0-B1): add celsius_to_fahrenheit")

    # Two status changes in one commit.
    _set_step(s, "complete")
    s.edit(ITEM, "| Status | in-progress |", "| Status | review |")
    s.edit(
        os.path.join("docs", "megaplan", "backlog.md"),
        "| 0-B1 | Celsius to Fahrenheit conversion | in-progress |",
        "| 0-B1 | Celsius to Fahrenheit conversion | review |",
    )
    s.write(os.path.join("docs", "megaplan", "backlog-items", "0-B2.md"), SECOND_ITEM_MD)
    _add_index_row(
        s,
        "| 0-B2 | Fahrenheit to Celsius conversion | superseded | — | — | "
        "[0-B2](backlog-items/0-B2.md) |",
    )
    s.compile_spec("compile-spec-review")
    s.git("stage-two-items", "add", "-A")
    s.commit("commit-msg-blocks-two-items", "feat(0-B1): close the item")

    # Split it, one B-item per commit — which means undoing one of them first.
    s.git("unstage", "reset", "--quiet")
    s.edit(ITEM, "| Status | review |", "| Status | in-progress |")
    s.edit(ITEM, "| Workflow Step | complete |", "| Workflow Step | document (post) |")
    s.edit(
        os.path.join("docs", "megaplan", "backlog.md"),
        "| 0-B1 | Celsius to Fahrenheit conversion | review |",
        "| 0-B1 | Celsius to Fahrenheit conversion | in-progress |",
    )
    s.compile_spec("compile-spec-split")
    s.git(
        "stage-second-item",
        "add",
        os.path.join("docs", "megaplan", "backlog-items", "0-B2.md"),
        os.path.join("docs", "megaplan", "backlog.md"),
    )
    s.commit("commit-second-item", "docs(0-B2): record it as superseded")

    _set_step(s, "complete")
    s.edit(ITEM, "| Status | in-progress |", "| Status | review |")
    s.edit(
        os.path.join("docs", "megaplan", "backlog.md"),
        "| 0-B1 | Celsius to Fahrenheit conversion | in-progress |",
        "| 0-B1 | Celsius to Fahrenheit conversion | review |",
    )
    s.compile_spec("compile-spec-final")
    s.git("stage-final", "add", "-A")
    s.commit("commit-final", "feat(0-B1): close at review")

    # ---- 11. the review packet ------------------------------------------
    # Through the installed CLI (broken — D-B6.B2) and, so the packet's own
    # behaviour can still be observed, from this working tree against the
    # project.
    s.cli("review-packet-installed", "review", ITEM)
    s.run(
        "review-packet",
        [
            sys.executable,
            str(REPO_ROOT / "scripts" / "review_packet.py"),
            ITEM,
            "--project-dir",
            ".",
        ],
    )

    # ---- 12. `done` is the operator's word ------------------------------
    s.edit(ITEM, "| Status | review |", "| Status | done |")
    s.edit(
        os.path.join("docs", "megaplan", "backlog.md"),
        "| 0-B1 | Celsius to Fahrenheit conversion | review |",
        "| 0-B1 | Celsius to Fahrenheit conversion | done |",
    )
    s.cli("done-without-validated-by", "status", ".")
    s.edit(ITEM, "| Validated-by | — |", "| Validated-by | Smoke Operator 2026-07-30 |")
    s.cli("done-with-validated-by", "status", ".")

    # Hand the item back at `review`: an agent may not leave `done` behind.
    s.edit(ITEM, "| Status | done |", "| Status | review |")
    s.edit(ITEM, "| Validated-by | Smoke Operator 2026-07-30 |", "| Validated-by | — |")
    s.edit(
        os.path.join("docs", "megaplan", "backlog.md"),
        "| 0-B1 | Celsius to Fahrenheit conversion | done |",
        "| 0-B1 | Celsius to Fahrenheit conversion | review |",
    )

    dump = os.environ.get("MEGAPLAN_SMOKE_TRANSCRIPT")
    if dump:
        Path(dump).write_text(s.transcript())
    return s


# --------------------------------------------------------------------------- #
# The install
# --------------------------------------------------------------------------- #


def test_install_succeeds_and_self_tests(smoke):
    assert smoke.rc("install") == 0, smoke.out("install")
    assert "Self-test: OK" in smoke.out("install"), smoke.out("install")


def test_selftest_passes_on_the_fresh_install(smoke):
    assert smoke.rc("selftest") == 0, smoke.out("selftest")
    assert "selftest OK" in smoke.out("selftest")


def test_both_hooks_are_installed_and_executable(smoke):
    reported = smoke.out("hooks-present")
    for hook in ("pre-commit", "commit-msg"):
        assert f"hooks/{hook}', True, True" in reported.replace('"', "'"), reported


# `megaplan review` cannot run in an installed project at all: the bootstrap
# never copies review_packet.py. Filed as D-B6.B2, not fixed here.
CLI_KNOWN_BROKEN = {"cli-review", "cli-review-md", "cli-review-project-dir"}


def test_every_documented_cli_invocation_runs_without_a_traceback(smoke):
    offenders = {
        label: smoke.out(label)
        for label in smoke.order
        if label.startswith("cli-")
        and label not in CLI_KNOWN_BROKEN
        and "Traceback" in smoke.out(label)
    }
    assert not offenders, f"CLI invocations raised: {list(offenders)}"


def test_cli_init_with_wiki_directs_the_user_to_contrib(smoke):
    assert smoke.rc("cli-init-with-wiki") != 0, smoke.out("cli-init-with-wiki")
    assert "contrib/" in smoke.out("cli-init-with-wiki"), smoke.out(
        "cli-init-with-wiki"
    )


def test_cli_init_flags_reach_the_bootstrap(smoke):
    """`--force --ref --project-dir` are forwarded, and fail loudly, not silently."""
    out = smoke.out("cli-init-flags")
    assert smoke.rc("cli-init-flags") != 0, out
    assert "not a git repository" in out, out


def test_check_without_an_item_explains_itself(smoke):
    out = smoke.out("cli-check-no-arg")
    assert smoke.rc("cli-check-no-arg") == 1, out
    assert "specify path to a B-item" in out, out


# --------------------------------------------------------------------------- #
# Each gate, blocking
# --------------------------------------------------------------------------- #


def test_red_gate_blocks_while_the_suite_passes(smoke):
    label = "red-gate-blocks-while-suite-passes"
    assert smoke.rc(label) == 1, smoke.out(label)
    assert "red requires a failing test" in smoke.out(label)


def test_green_gate_blocks_while_the_recorded_test_still_fails(smoke):
    label = "green-gate-blocks-while-test-still-fails"
    assert smoke.rc(label) == 1, smoke.out(label)
    assert "Tests failed for red -> green transition" in smoke.out(label)


def test_claim_gate_blocks_on_an_unchecked_box(smoke):
    label = "claim-gate-blocks-on-unchecked-box"
    assert smoke.rc(label) == 1, smoke.out(label)
    assert "Unchecked Scope box" in smoke.out(label)


def test_claim_gate_blocks_on_a_missing_target_path(smoke):
    label = "claim-gate-blocks-on-missing-target-path"
    assert smoke.rc(label) == 1, smoke.out(label)
    assert "Target path does not exist on disk: src/missing.py" in smoke.out(label)


def test_deletion_prefixed_target_blocks_while_the_path_exists(smoke):
    label = "deletion-target-blocks-while-path-exists"
    assert smoke.rc(label) == 1, smoke.out(label)
    assert "should have been deleted but still exists: src/legacy.py" in smoke.out(
        label
    )


def test_freshness_gate_blocks_on_a_stale_generated_file(smoke):
    label = "freshness-gate-blocks-on-stale-agents-md"
    assert smoke.rc(label) == 1, smoke.out(label)
    assert "AGENTS.md is stale" in smoke.out(label)


def test_commit_msg_hook_blocks_a_bare_message(smoke):
    label = "commit-msg-blocks-bare-message"
    assert smoke.rc(label) != 0, smoke.out(label)
    assert "must be titled" in smoke.out(label), smoke.out(label)


def test_commit_msg_hook_blocks_a_two_item_commit(smoke):
    label = "commit-msg-blocks-two-items"
    out = smoke.out(label)
    assert smoke.rc(label) != 0, out
    assert "changes the status of 2 B-items" in out, out
    assert "0-B1, 0-B2" in out, out


def test_done_is_refused_without_a_validated_by(smoke):
    label = "done-without-validated-by"
    out = smoke.out(label)
    assert smoke.rc(label) != 0, out
    assert "status is 'done' but Validated-by is empty" in out, out


# --------------------------------------------------------------------------- #
# Each gate, passing once the condition is genuinely met
# --------------------------------------------------------------------------- #


@pytest.mark.parametrize(
    "label",
    [
        "red-gate-passes-on-observed-failure",
        "green-gate-passes-when-test-passes",
        "blue-gate-passes",
        "lint-gate-passes",
        "deletion-target-passes-once-path-is-gone",
        "freshness-gate-passes-after-regeneration",
    ],
)
def test_gate_passes_once_its_condition_is_met(smoke, label):
    assert smoke.rc(label) == 0, smoke.out(label)
    assert "GATE PASSED" in smoke.out(label), smoke.out(label)


def test_red_evidence_records_the_real_failing_node_ids(smoke):
    state = json.loads(
        smoke.read(os.path.join("docs", "megaplan", ".workflow-state.json"))
    )
    assert "0-B1" in state, state
    failing = state["0-B1"]["failing"]
    assert any("test_temperature.py::" in node for node in failing), failing
    assert "__SUITE__" not in failing, failing


def test_the_lifecycle_reaches_review_with_one_commit_per_item(smoke):
    for label in ("commit-item", "commit-second-item", "commit-final"):
        assert smoke.rc(label) == 0, smoke.out(label)
    log = smoke.run("git-log", ["git", "log", "--format=%s"]).stdout
    assert "feat(0-B1): close at review" in log, log
    assert "docs(0-B2): record it as superseded" in log, log
    assert "| Status | review |" in smoke.read(ITEM)


def test_done_passes_once_an_operator_authored_validated_by_is_present(smoke):
    label = "done-with-validated-by"
    assert smoke.rc(label) == 0, smoke.out(label)
    assert "Backlog validation passed" in smoke.out(label), smoke.out(label)


def test_review_packet_reports_no_gaps_on_the_finished_item(smoke):
    out = smoke.out("review-packet")
    assert "None — item is clean." in out, out
    assert smoke.rc("review-packet") == 0, out


# --------------------------------------------------------------------------- #
# Findings the smoke test is here to surface (see D-B12's Notes)
# --------------------------------------------------------------------------- #


def test_finding_first_commit_of_a_fresh_install_is_refused(smoke):
    """D-B10.B1: the install's own first commit cannot satisfy the hook.

    `docs/megaplan/backlog.md` is staged, so the commit-msg gate demands
    `<type>(<ID>): <summary>` — naming a B-item that does not exist yet.
    """
    out = smoke.out("commit-install-bare")
    assert smoke.rc("commit-install-bare") != 0, out
    assert "must be titled" in out, out
    assert smoke.rc("commit-install-skip") == 0, smoke.out("commit-install-skip")
    assert "megaplan skip" in smoke.out("commit-install-skip")


def test_finding_an_empty_suite_satisfies_the_red_gate(smoke):
    """D-B3.B2: `pytest` exit 5 (no tests collected) reads as an observed failure."""
    assert smoke.rc("empty-suite-pytest") == 5, smoke.out("empty-suite-pytest")
    label = "red-gate-on-empty-suite"
    assert smoke.rc(label) == 0, smoke.out(label)
    assert "GATE PASSED" in smoke.out(label)
    assert "per-test tracking unavailable" in smoke.out(label), smoke.out(label)


def test_finding_a_collection_error_records_no_per_test_evidence(smoke):
    """D-B3.B3: the canonical red names no FAILED node, so evidence is `__SUITE__`.

    A test that imports the module it is about to create is the textbook red.
    pytest reports that as a collection ERROR, `parse_failing_node_ids` finds no
    `FAILED` line, and the evidence file falls back to suite-level red.
    """
    label = "red-gate-on-collection-error"
    out = smoke.out(label)
    assert smoke.rc(label) == 0, out
    assert "per-test tracking unavailable" in out, out


def test_finding_review_packet_is_not_installed_by_the_bootstrap(smoke):
    """D-B6.B2: `megaplan review` tracebacks in every installed project.

    `review_packet.py` is missing from `bootstrap.SCRIPT_FILES`, so D-B6's whole
    deliverable — the operator's review packet — is unreachable through the
    front door. This test pins the defect; delete it with the fix.
    """
    out = smoke.out("review-packet-installed")
    assert smoke.rc("review-packet-installed") != 0, out
    assert "No module named 'review_packet'" in out, out


def test_finding_selftest_fails_after_the_first_legitimate_edit(smoke):
    """B-B2.B1: the integrity manifest hashes the files the user must edit.

    Adding one backlog row and one glossary term — the documented first step of
    using megaplan — makes `megaplan selftest` fail for good.
    """
    label = "selftest-after-authoring-an-item"
    out = smoke.out(label)
    assert smoke.rc(label) != 0, out
    assert "hash mismatch" in out, out
    assert "docs/megaplan/backlog.md" in out, out
    assert "docs/megaplan/glossary.md" in out, out


def test_regenerating_agents_md_in_a_project_changes_nothing(smoke):
    """The generated file round-trips through the bootstrap's path rewriting.

    `compile_agents.py` in the project is the documented fix for the freshness
    gate, and it is content-neutral: only the mtime moves.
    """
    assert smoke.rc("regenerate-agents") == 0, smoke.out("regenerate-agents")
    assert smoke.out("agents-md-diff").strip() == "", smoke.out("agents-md-diff")
