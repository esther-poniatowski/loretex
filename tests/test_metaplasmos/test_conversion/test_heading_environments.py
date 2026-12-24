"""Tests for the environments that replace mapped headings."""

from __future__ import annotations

import pytest

from metaplasmos.conversion import ConversionConfig, MarkdownToLaTeXConverter

SOURCE = """# Overview

Body of the overview.

# Method

Body of the method.
"""


def _converter(environments: dict[str, object]) -> MarkdownToLaTeXConverter:
    config = ConversionConfig.from_dict(
        {"write": {"latex": {"headings": {"environments": environments}}}}
    )
    return MarkdownToLaTeXConverter(config=config)


def test_named_environment_opens_without_an_argument() -> None:
    """A string value opens its environment without passing the heading text."""
    # Arrange
    converter = _converter({"Overview": "abstract"})

    # Act
    latex = converter.convert_string(SOURCE)

    # Assert
    assert latex == (
        "\\begin{abstract}\n\nBody of the overview.\n\n\\end{abstract}"
        "\n\n\\section{Method}\n\nBody of the method."
    )


def test_title_template_passes_the_heading_text() -> None:
    """A mapping with a title template passes the heading text as the argument."""
    # Arrange
    converter = _converter(
        {"Overview": {"environment": "summarybox", "title_template": "[{title}]"}}
    )

    # Act
    latex = converter.convert_string(SOURCE)

    # Assert
    assert latex.startswith("\\begin{summarybox}[Overview]\n\nBody of the overview.")
    assert "\\end{summarybox}\n\n\\section{Method}" in latex


def test_title_is_converted_as_inline_markdown() -> None:
    """The heading text passed to the environment carries its inline conversion."""
    # Arrange
    converter = _converter(
        {"Scope *of* work": {"environment": "summarybox", "title_template": "{{{title}}}"}}
    )

    # Act
    latex = converter.convert_string("# Scope *of* work\n\nText.")

    # Assert
    assert latex.startswith("\\begin{summarybox}{Scope \\textit{of} work}")


def test_environment_without_template_from_mapping_takes_no_argument() -> None:
    """A mapping without a title template behaves as the string form."""
    # Arrange
    converter = _converter({"Overview": {"environment": "abstract"}})

    # Act
    latex = converter.convert_string(SOURCE)

    # Assert
    assert latex.startswith("\\begin{abstract}\n")


def test_title_template_survives_a_chapter_override() -> None:
    """An override of another heading key keeps the configured environment and its template."""
    # Arrange
    converter = _converter(
        {"Overview": {"environment": "summarybox", "title_template": "[{title}]"}}
    )

    # Act
    latex = converter.convert_string(SOURCE, {"read": {"headings": {"drop_first_heading": False}}})

    # Assert
    assert latex.startswith("\\begin{summarybox}[Overview]")


def test_to_dict_round_trips_both_forms() -> None:
    """The serialized configuration rebuilds the same environments."""
    # Arrange
    config = ConversionConfig.from_dict(
        {
            "write": {
                "latex": {
                    "headings": {
                        "environments": {
                            "Abstract": "abstract",
                            "Overview": {
                                "environment": "summarybox",
                                "title_template": "[{title}]",
                            },
                        }
                    }
                }
            }
        }
    )

    # Act
    rebuilt = ConversionConfig.from_dict(config.to_dict())

    # Assert
    assert rebuilt.latex.headings.environments == config.latex.headings.environments
    assert config.to_dict()["write"]["latex"]["headings"]["environments"]["Abstract"] == "abstract"


@pytest.mark.parametrize(
    ("entry", "error", "message"),
    [
        ({"title_template": "[{title}]"}, ValueError, "requires a nonempty 'environment'"),
        ({"environment": "box", "title": "x"}, ValueError, "headings.environments\\['Overview'\\] key"),
        ({"environment": "box", "title_template": 3}, TypeError, "title_template"),
        (["box"], TypeError, "Expected a string or a mapping"),
    ],
)
def test_invalid_entries_are_rejected(
    entry: object, error: type[Exception], message: str
) -> None:
    """An entry without an environment, with an unknown key or with a wrong type is rejected."""
    with pytest.raises(error, match=message):
        ConversionConfig.from_dict(
            {"write": {"latex": {"headings": {"environments": {"Overview": entry}}}}}
        )
