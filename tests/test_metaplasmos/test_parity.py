"""
Parity of the converter output on one fixture per settings group.

Each folder of ``tests/fixtures/parity`` holds the Markdown input ``input.md``, the settings
file ``settings.yml`` that sets the keys of one settings group in the blocks ``read`` and
``write``, and the LaTeX ``expected.tex`` that Metaplasmos wrote for them at commit ``f4eb1b6``,
when the same keys stood in the former block ``conversion``. A structural change of the
converter keeps every expected file byte-identical. A change of output is approved first, and
the expected files are then written again by running this module with the environment variable
``METAPLASMOS_WRITE_PARITY`` set to ``1``.
"""

from __future__ import annotations

import difflib
import os
from pathlib import Path

import pytest
import yaml

from metaplasmos.api import convert_file
from metaplasmos.conversion.config import ConversionConfig

PARITY_DIR = Path(__file__).resolve().parents[1] / "fixtures" / "parity"
WRITE_VARIABLE = "METAPLASMOS_WRITE_PARITY"

# The 17 groups of the former conversion block, which name the fixtures; a fixture missing
# from this list or from the folder fails the coverage test below.
SETTINGS_GROUPS = (
    "headings",
    "inline",
    "links",
    "cross_references",
    "citations",
    "footnotes",
    "images",
    "lists",
    "code_blocks",
    "horizontal_rule",
    "callouts",
    "tables",
    "parsing",
    "math",
    "labels",
    "wiki_links",
    "substitutions",
)


def render(folder: Path) -> str:
    """
    Convert the input of one parity fixture with its conversion block.

    Parameters
    ----------
    folder : Path
        Fixture folder holding ``input.md`` and ``settings.yml``.

    Returns
    -------
    str
        LaTeX written by the converter.
    """
    settings = yaml.safe_load((folder / "settings.yml").read_text(encoding="utf-8")) or {}
    config = ConversionConfig.from_dict(settings)
    return convert_file(folder / "input.md", config=config)


def differing_lines(expected: str, actual: str) -> list[str]:
    """
    List the lines that differ between two texts, each prefixed by ``-`` or ``+``.

    Examples
    --------
    >>> differing_lines("a\\nb\\n", "a\\nc\\n")
    ['-b', '+c']
    >>> differing_lines("a\\n", "a\\n")
    []
    """
    diff = difflib.unified_diff(
        expected.splitlines(), actual.splitlines(), lineterm="", n=0
    )
    return [line for line in diff if line[:1] in "+-" and line[:3] not in ("+++", "---")]


def test_every_settings_group_has_a_fixture() -> None:
    """The fixture folders match the settings groups one to one; hidden folders are no fixtures."""
    folders = sorted(
        path.name
        for path in PARITY_DIR.iterdir()
        if path.is_dir() and not path.name.startswith(".")
    )
    assert folders == sorted(SETTINGS_GROUPS)


def test_differing_lines_reports_a_planted_difference() -> None:
    """The comparison reports a changed line, so a passing parity test is not vacuous."""
    expected = (PARITY_DIR / "headings" / "expected.tex").read_text(encoding="utf-8")
    planted = expected.replace("\\", "\\\\", 1)
    assert differing_lines(expected, planted)
    assert differing_lines(expected, expected) == []


@pytest.mark.parametrize("group", SETTINGS_GROUPS)
def test_output_matches_the_pinned_baseline(group: str) -> None:
    """The output of each fixture equals the output recorded at the pinned baseline."""
    folder = PARITY_DIR / group
    actual = render(folder)
    expected_path = folder / "expected.tex"
    if os.environ.get(WRITE_VARIABLE) == "1":
        expected_path.write_text(actual, encoding="utf-8")
        pytest.skip(f"wrote {expected_path}")
    expected = expected_path.read_text(encoding="utf-8")
    assert differing_lines(expected, actual) == []
    assert actual == expected
