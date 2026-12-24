"""Tests for the reading of inline Markdown into nodes, and for the escaping of literal text."""

from __future__ import annotations

import pytest

from metaplasmos.conversion import (
    Citation,
    CitationEntry,
    Code,
    ConversionConfig,
    Emphasis,
    Footnote,
    InlineParser,
    LaTeXGenerator,
    Link,
    MarkedSpan,
    Math,
    RawInline,
    Strong,
    Text,
    convert_string,
)


def write(text: str, config: ConversionConfig | None = None) -> str:
    """Read inline Markdown and write it as LaTeX."""
    config = config or ConversionConfig()
    return LaTeXGenerator(config.latex).render_inlines(InlineParser(config.read).parse(text))


class TestNodeStructure:
    """The reader builds nested inline nodes in place of LaTeX strings."""

    def test_link_text_holds_nodes(self) -> None:
        """The text of a link holds the emphasis written in it."""
        nodes = InlineParser().parse("[a **b**](https://example.org)")
        assert nodes == [
            Link(url="https://example.org", children=[Text("a "), Strong([Text("b")])])
        ]

    def test_link_whose_text_is_its_url(self) -> None:
        """A link whose text is its URL has the form ``url`` and no children."""
        nodes = InlineParser().parse("[https://example.org](https://example.org)")
        assert nodes == [Link(url="https://example.org", form="url")]

    def test_strong_inside_emphasis(self) -> None:
        """Strong emphasis inside emphasis is a child of it."""
        nodes = InlineParser().parse("*a **b** c*")
        assert nodes == [Emphasis([Text("a "), Strong([Text("b")]), Text(" c")])]

    def test_marked_span_holds_a_code_span(self) -> None:
        """A marked span may hold a code span, which is one node inside it."""
        nodes = InlineParser().parse("==a `b` c==")
        assert nodes == [MarkedSpan(name="highlight", children=[Text("a "), Code("b"), Text(" c")])]

    def test_marked_span(self) -> None:
        """Text between two configured markers is a marked span."""
        nodes = InlineParser().parse("==key==")
        assert nodes == [MarkedSpan(name="highlight", children=[Text("key")])]

    def test_math_is_a_leaf(self) -> None:
        """An inline equation is one node, whose content no other rule reads."""
        nodes = InlineParser().parse("$a_b * c$ and $$d$$")
        assert nodes == [Math("a_b * c"), Text(" and "), Math("d", display=True)]

    @pytest.mark.parametrize("char", list("()[],;:\\"))
    def test_escapes_of_tex_commands_stay_raw(self, char: str) -> None:
        """An escaped formula delimiter, space or line break stays the TeX command."""
        assert InlineParser().parse("\\" + char) == [RawInline("tex", "\\" + char)]

    def test_other_escapes_are_literal(self) -> None:
        """An escaped character outside the TeX commands stands for itself."""
        nodes = InlineParser().parse("\\*a\\*")
        assert nodes == [Text("*", literal=True), Text("a"), Text("*", literal=True)]

    def test_citation_entries(self) -> None:
        """The keys and locators of a citation group are read into entries."""
        nodes = InlineParser().parse("[@doe2020, p. 12; @roe2021]")
        assert nodes == [
            Citation([CitationEntry("doe2020", "p. 12"), CitationEntry("roe2021")])
        ]

    def test_footnote_content_is_read(self) -> None:
        """The definition of a footnote is placed at its reference and read by the later rules."""
        nodes = InlineParser(footnotes={"n": "a **b**"}).parse("x[^n]")
        assert nodes == [Text("x"), Footnote([Text("a "), Strong([Text("b")])], key="n")]

    def test_undefined_footnote_stays_text(self) -> None:
        """A reference to a footnote without a definition stays literal text."""
        assert InlineParser().parse("x[^missing]") == [Text("x[^missing]")]

    def test_raw_tex_commands(self) -> None:
        """A TeX command with its arguments is raw TeX; an escaped character is literal."""
        nodes = InlineParser().parse("50\\% of \\url{https://example.org/#x}")
        assert nodes == [
            Text("50"),
            Text("%", literal=True),
            Text(" of "),
            RawInline("tex", "\\url{https://example.org/#x}"),
        ]


class TestTextEscaping:
    """Literal text reaches LaTeX escaped; raw TeX, code and mathematics keep their own rules."""

    @pytest.mark.parametrize(
        ("source", "expected"),
        [
            ("a 50% rise", "a 50\\% rise"),
            ("salt & pepper", "salt \\& pepper"),
            ("item #3", "item \\#3"),
        ],
    )
    def test_special_characters_of_prose(self, source: str, expected: str) -> None:
        """The characters ``%``, ``&`` and ``#`` of prose are escaped."""
        assert write(source) == expected

    def test_raw_tex_is_kept(self) -> None:
        """A command written in the source keeps its characters unescaped."""
        source = "50\\% of \\href{https://example.org/a%20b#x}{a & b}"
        assert write(source) == source

    def test_code_and_math_keep_their_rules(self) -> None:
        """Inline code uses the code map, and an equation is written as is."""
        assert write("`a & b` and $x \\% y$") == "\\texttt{a \\& b} and $x \\% y$"

    def test_escaping_inside_nodes(self) -> None:
        """Text inside emphasis and link text is escaped too."""
        assert write("**5%** [a & b](https://example.org)") == (
            "\\textbf{5\\%} \\href{https://example.org}{a \\& b}"
        )

    def test_empty_map_turns_escaping_off(self) -> None:
        """A specification that sets an empty map keeps prose unescaped."""
        config = ConversionConfig.from_dict(
            {"write": {"latex": {"inline": {"text_escape_map": {}}}}}
        )
        assert write("50% & #1", config) == "50% & #1"

    def test_map_survives_a_round_trip(self) -> None:
        """The map written by ``to_dict`` reads back to the same map."""
        config = ConversionConfig.from_dict(
            {"write": {"latex": {"inline": {"text_escape_map": {"$": "\\$"}}}}}
        )
        round_trip = ConversionConfig.from_dict(config.to_dict())
        assert round_trip.latex.inline.text_escape_map == {"$": "\\$"}

    def test_document_with_escapable_prose(self) -> None:
        """Headings, paragraphs, table cells and footnotes of a document escape their text."""
        source = (
            "# Costs & benefits\n\n"
            "A 5% gain[^n].\n\n"
            "| Item | Share |\n|---|---|\n| R&D | 40% |\n\n"
            "[^n]: Measured on #2.\n"
        )
        latex = convert_string(source)
        assert "\\section{Costs \\& benefits}" in latex
        assert "A 5\\% gain\\footnote{Measured on \\#2.}." in latex
        assert "R\\&D & 40\\% \\\\" in latex
