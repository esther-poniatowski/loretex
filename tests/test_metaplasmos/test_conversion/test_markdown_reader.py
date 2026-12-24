"""Tests for the readings that the Markdown reader takes from Merismos, as Obsidian reads them."""

from __future__ import annotations

import pytest

from metaplasmos.api import convert_string
from metaplasmos.conversion import (
    BlockQuote,
    CodeBlock,
    ConversionConfig,
    Link,
    MarkdownParser,
    Paragraph,
    WikiLink,
)


def read(text: str, **read_settings: object):
    """Read a source into a document with the given reader settings."""
    return MarkdownParser().parse(text, ConversionConfig.from_dict({"read": read_settings}).read)


@pytest.mark.parametrize(
    ("source", "expected"),
    [
        ("> A quoted line.", "\\begin{quote}\nA quoted line.\n\\end{quote}"),
        ("> [!note]- Title\n> Body.", "\\begin{notebox}[Title]\nBody.\n\\end{notebox}"),
        (
            "> [!note] Title\n> Body\ncontinued.",
            "\\begin{notebox}[Title]\nBody\ncontinued.\n\\end{notebox}",
        ),
        ("## Heading ##", "\\subsection{Heading}"),
        ("   # Heading", "\\section{Heading}"),
        ("~~~python\nx = 1\n~~~", "\\begin{lstlisting}\nx = 1\n\\end{lstlisting}"),
        ("```python title=a.py\nx = 1\n```", "\\begin{lstlisting}\nx = 1\n\\end{lstlisting}"),
        ("```\ncode", "\\begin{lstlisting}\ncode\n\\end{lstlisting}"),
        ("Para.\n\n    code line", "Para.\n\n\\begin{lstlisting}\ncode line\n\\end{lstlisting}"),
        ("$$\nx", "$$x$$"),
        ("* * *", "\\hrule"),
        ("_see $x$ here_", "\\textit{see $x$ here}"),
        ("Text[^n].\n\n[^n]: Uses `code`.", "Text\\footnote{Uses \\texttt{code}.}."),
        ("Use ``a`b`` here.", "Use \\texttt{a`b} here."),
        ('[text](https://example.org "Title")', "\\href{https://example.org}{text}"),
        ("[text](<https://example.org/a b>)", "\\href{https://example.org/a b}{text}"),
    ],
)
def test_reading_follows_obsidian(source: str, expected: str) -> None:
    """Each construct reads as Obsidian reads it, and the writer writes the result."""
    assert convert_string(source) == expected


@pytest.mark.parametrize(
    ("source", "expected"),
    [
        ("Inline \\(a+b\\) and a\\,b.", "Inline \\(a+b\\) and a\\,b."),
        ("\\[\na+b\n\\]", "\\[\na+b\n\\]"),
        ("A \\\\ B and \\*c\\*", "A \\\\ B and *c*"),
    ],
)
def test_escaped_tex_commands_stay_raw_tex(source: str, expected: str) -> None:
    """Unlike Obsidian, the reader keeps an escaped formula delimiter, space or line break as TeX."""
    assert convert_string(source) == expected


def test_quotation_is_a_block_quote() -> None:
    """A quotation that is not a callout becomes a quotation node holding its blocks."""
    document = read("> First.\n>\n> Second.")
    assert isinstance(document.children[0], BlockQuote)
    assert len(document.children[0].children) == 2


def test_unclosed_fence_runs_to_the_end() -> None:
    """An unclosed fence holds the rest of its container, instead of stopping the reading."""
    assert read("```py\na\n\nb").children == [CodeBlock(language="py", content="a\n\nb")]


def test_pipe_inside_a_code_span_splits_no_cell() -> None:
    """A pipe inside a code span belongs to the cell, so the row keeps two cells."""
    output = convert_string("| A | B |\n|---|---|\n| `a|b` | c |")
    assert "\\texttt{a|b} & c \\\\" in output


def test_internal_link_decodes_its_target() -> None:
    """A link to ``#My%20Title`` targets the identifier of the heading ``My Title``."""
    output = convert_string("# My Title\n\n[it](#My%20Title)")
    assert output.endswith("\\ref{my-title}")


def test_front_matter_is_set_apart() -> None:
    """With the front matter stripped, the document keeps its YAML apart from the body."""
    document = read("---\na: 1\n---\nText.", parsing={"strip_yaml_front_matter": True})
    assert document.front_matter == "a: 1\n"
    assert len(document.children) == 1


def test_embeds_are_recorded() -> None:
    """An embed is a link whose ``embed`` flag is set; the writer keeps its ``!``."""
    paragraph = read("![alt](figure.png) ![[Note]]").children[0]
    assert isinstance(paragraph, Paragraph)
    link, wiki = paragraph.children[0], paragraph.children[2]
    assert isinstance(link, Link) and link.embed
    assert isinstance(wiki, WikiLink) and wiki.embed
    assert convert_string("![alt](figure.png)") == "!\\href{figure.png}{alt}"
