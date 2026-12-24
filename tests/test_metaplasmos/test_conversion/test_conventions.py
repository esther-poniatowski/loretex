"""Tests for the conventions read into typed nodes: lead-ins, quotations and bare citation keys."""

from __future__ import annotations

import pytest

from metaplasmos.api import convert_string
from metaplasmos.conversion import ConversionConfig, LeadIn, MarkdownParser, Paragraph

LEAD_INS = {"read": {"paragraphs": {"lead_ins": True}}}
QUALIFIED = {
    "read": {
        "paragraphs": {"lead_ins": True, "lead_in_qualifiers": ["(draft|final)(?: version)?"]}
    },
    "write": {
        "latex": {
            "paragraphs": {
                "lead_in_template": "\\lead{{{label}}} ",
                "qualified_lead_in_template": "\\lead[{qualifier}]{{{label}}} ",
            }
        }
    },
}
QUOTES = {
    "read": {"inline": {"straight_quotes": True}},
    "write": {"latex": {"inline": {"quotation_template": "\\enquote{{{text}}}"}}},
}
BARE = {
    "read": {"citations": {"bare_key_pattern": "[a-z]+\\d{4}"}},
    "write": {"latex": {"citations": {"cite_template": "\\parencite{{{keys}}}"}}},
}


def test_conventions_are_off_by_default() -> None:
    """Without the settings, the three conventions stay emphasis, quotes and text."""
    output = convert_string('**Method.** We cite [doe2020] and "quote".')
    assert output == '\\textbf{Method.} We cite [doe2020] and "quote".'


@pytest.mark.parametrize(
    "source", ["**Method.** We measure.", "**Method**. We measure.", "**Method** We measure."]
)
def test_default_lead_in_keeps_the_strong_label(source: str) -> None:
    """The default template keeps the strong label and gives it one final period."""
    assert convert_string(source, config=LEAD_INS) == "\\textbf{Method.} We measure."


@pytest.mark.parametrize(
    ("source", "expected"),
    [
        ("**Method.** We measure.", "\\lead{Method} We measure."),
        ("**Method** (draft). We measure.", "\\lead[draft]{Method} We measure."),
        ("**Method** (final version). We measure.", "\\lead[final]{Method} We measure."),
        ("**Method** (see below). We measure.", "\\lead{Method} (see below). We measure."),
    ],
)
def test_lead_in_templates_and_qualifiers(source: str, expected: str) -> None:
    """A qualifier that a pattern matches selects the qualified template; another stays text."""
    assert convert_string(source, config=QUALIFIED) == expected


def test_only_an_opening_strong_is_a_lead_in() -> None:
    """Strong emphasis inside a paragraph stays strong emphasis."""
    assert convert_string("We **measure** here.", config=QUALIFIED) == "We \\textbf{measure} here."


def test_lead_in_node() -> None:
    """The reader builds a lead-in node with its label and qualifier."""
    settings = ConversionConfig.from_dict(QUALIFIED).read
    paragraph = MarkdownParser().parse("**Method** (draft). Text.", settings).children[0]
    assert isinstance(paragraph, Paragraph)
    lead_in = paragraph.children[0]
    assert isinstance(lead_in, LeadIn)
    assert (lead_in.qualifier, lead_in.qualifier_text) == ("draft", "draft")


def test_straight_quotes_become_quotations() -> None:
    """A text between straight double quotes is written with the quotation template."""
    output = convert_string('A "quoted *word*" and `"code"`.', config=QUOTES)
    assert output == 'A \\enquote{quoted \\textit{word}} and \\texttt{"code"}.'


def test_bare_citation_keys() -> None:
    """Keys in brackets that the pattern matches are a citation; other brackets stay text."""
    output = convert_string("See [doe2020, roe2021], [a note] and [doe2020](u).", config=BARE)
    assert output == "See \\parencite{doe2020,roe2021}, [a note] and \\href{u}{doe2020}."


def test_invalid_pattern_is_rejected() -> None:
    """A qualifier pattern that does not compile stops the reading of the settings."""
    with pytest.raises(ValueError, match="invalid pattern"):
        ConversionConfig.from_dict({"read": {"paragraphs": {"lead_in_qualifiers": ["("]}}})


@pytest.mark.parametrize(
    ("source", "settings"),
    [
        ("**Method** (draft). We measure.", QUALIFIED),
        ('A "quoted *word*" here.', QUOTES),
        ("See [doe2020, roe2021].", BARE),
    ],
)
def test_conventions_survive_a_markdown_round_trip(source: str, settings: dict) -> None:
    """Written as Markdown and read again, each convention yields the same LaTeX."""
    written = convert_string(source, config=settings, to="markdown")
    assert convert_string(written, config=settings) == convert_string(source, config=settings)
