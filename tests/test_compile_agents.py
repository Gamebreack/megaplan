"""Unit tests for `scripts/compile_agents.py` (AGENTS.md is generated)."""

import os
import sys

import pytest

sys.path.append(
    os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "scripts"))
)

try:
    import compile_agents
except ModuleNotFoundError as exc:  # the generator is what this file specifies
    compile_agents = None
    _IMPORT_ERROR = exc
else:
    _IMPORT_ERROR = None


def generator():
    """Return the generator module, failing loudly if it does not exist yet."""
    assert _IMPORT_ERROR is None, f"scripts/compile_agents.py missing: {_IMPORT_ERROR}"
    return compile_agents


MARKED = """# Megaplan — Methodology Reference

<!-- human -->
This is onboarding narrative that explains *why* the system exists.
<!-- /human -->

## The workflow

<!-- agent -->
Every B-item moves through exactly these steps:

```
document (pre) → red → green → blue → document (post) → COMPLETE
```

| Step | What happens |
|---|---|
| **red** | Write failing tests. Run the suite — it must fail. |

Never close an item without updating both status locations.
<!-- /agent -->

## Why it works

<!-- human -->
An AI session starts with zero memory. The trade-off here is throughput versus
trustworthy status, and a future reader would wonder why.
<!-- /human -->
"""


def test_human_block_is_absent_from_output():
    out = generator().compile_agents(MARKED)
    assert "onboarding narrative" not in out
    assert "zero memory" not in out
    assert "trade-off" not in out
    assert "Why it works" not in out


def test_agent_block_appears_verbatim_with_tables_and_fences():
    out = generator().compile_agents(MARKED)
    assert "## The workflow" in out
    assert "document (pre) → red → green → blue → document (post) → COMPLETE" in out
    assert "| **red** | Write failing tests. Run the suite — it must fail. |" in out
    assert "| Step | What happens |" in out
    assert out.count("```") == 2, "the code fence must survive intact"
    assert "Never close an item without updating both status locations." in out
    assert "<!-- agent -->" not in out and "<!-- /agent -->" not in out


def test_unmarked_content_is_a_compile_error_naming_the_heading():
    mod = generator()
    unmarked = (
        "# Title\n\n<!-- human -->\nintro\n<!-- /human -->\n\n"
        "## Orphan Section\n\nThis prose carries no marker at all.\n"
    )
    with pytest.raises(mod.MarkupError) as exc:
        mod.compile_agents(unmarked)
    assert "Orphan Section" in str(exc.value)


def test_two_markers_in_one_section_is_a_compile_error():
    mod = generator()
    both = (
        "# Title\n\n<!-- agent -->\nintro\n<!-- /agent -->\n\n"
        "## Confused\n\n<!-- agent -->\na\n<!-- /agent -->\n"
        "<!-- human -->\nb\n<!-- /human -->\n"
    )
    with pytest.raises(mod.MarkupError) as exc:
        mod.compile_agents(both)
    assert "Confused" in str(exc.value)


def test_output_is_deterministic():
    mod = generator()
    assert mod.compile_agents(MARKED) == mod.compile_agents(MARKED)


def test_banner_is_line_one():
    mod = generator()
    out = mod.compile_agents(MARKED)
    assert out.splitlines()[0] == mod.BANNER
    assert "generated from docs/methodology.md" in mod.BANNER
    assert "do not edit" in mod.BANNER
