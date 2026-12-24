"""Tests for the reader settings and the LaTeX writer settings, the blocks read and write."""

from __future__ import annotations

from pathlib import Path

import pytest
import yaml
from typer.testing import CliRunner

from metaplasmos.api import convert_spec, convert_string
from metaplasmos.cli import app
from metaplasmos.config.exceptions import SpecValidationError
from metaplasmos.conversion import ConversionConfig


def latex(**groups: object) -> dict:
    """Return settings that set groups of the LaTeX writer."""
    return {"write": {"latex": groups}}


def test_heading_levels_are_relative_to_the_anchor() -> None:
    """With anchor 2, ``##`` is the top section, and ``#`` above the anchor is too."""
    settings = {"read": {"headings": {"anchor_level": 2}}}
    output = convert_string("# Above\n\n## Top\n\n### Sub", config=settings)
    assert output == "\\section{Above}\n\n\\section{Top}\n\n\\subsection{Sub}"


def test_dropped_first_heading_still_titles_the_document() -> None:
    """A dropped first heading leaves the body; later headings stay."""
    settings = {"read": {"headings": {"drop_first_heading": True}}}
    assert convert_string("# Title\n\nText\n\n# Next", config=settings) == "Text\n\n\\section{Next}"


def test_label_prefix_is_literal_and_identifiers_come_from_the_reader() -> None:
    """The writer prepends its prefix to the identifier that the reader derives."""
    settings = {
        "read": {"labels": {"label_separator": "_"}},
        **latex(labels={"auto_label_headings": True, "label_prefix": "sec:"}),
    }
    output = convert_string("# My Title\n\nSee [it](#My%20Title).", config=settings)
    assert "\\label{sec:my_title}" in output
    assert "\\ref{sec:my_title}" in output


def test_wiki_link_identifier_uses_the_reader_separator() -> None:
    """The identifier of a wiki link uses the separator of the reader settings."""
    settings = {"read": {"wiki_links": {"label_separator": "_"}}}
    assert convert_string("[[Some Note]]", config=settings) == "\\ref{some_note}"


def test_marked_spans_are_matched_by_name() -> None:
    """The reader names each marker, and the writer renders each name with its template."""
    settings = {
        "read": {"inline": {"marked_spans": {"mark": "++"}}},
        **latex(inline={"marked_spans": {"mark": "\\hl{{{text}}}"}}),
    }
    assert convert_string("a ++b++ ==c==", config=settings) == "a \\hl{b} ==c=="


def test_marked_span_without_template_keeps_its_content() -> None:
    """A span that the writer settings do not name is written as its content alone."""
    settings = {"read": {"inline": {"marked_spans": {"other": "++"}}}}
    assert convert_string("a ++b++", config=settings) == "a b"


def test_markers_must_be_distinct() -> None:
    """Two names that share a marker are rejected."""
    with pytest.raises(ValueError, match="distinct"):
        ConversionConfig.from_dict({"read": {"inline": {"marked_spans": {"a": "==", "b": "=="}}}})


def test_raw_tex_block_is_kept() -> None:
    """A code block in a raw TeX language is written as is."""
    settings = {"read": {"code_blocks": {"raw_tex_languages": ["latex"]}}}
    assert convert_string("```latex\n\\clearpage\n```", config=settings) == "\\clearpage"


def test_round_trip_keeps_every_block() -> None:
    """The settings written by ``to_dict`` read back to equal settings."""
    config = ConversionConfig.from_dict(
        {"read": {"headings": {"anchor_level": 3}}, **latex(tables={"include_hlines": False})}
    )
    assert ConversionConfig.from_dict(config.to_dict()) == config


@pytest.mark.parametrize("key", ["conversion", "rules", "anchor_level"])
def test_former_spec_keys_are_rejected(tmp_path: Path, key: str) -> None:
    """A specification of the former format stops with an error that names the key."""
    (tmp_path / "a.md").write_text("# A\n", encoding="utf-8")
    spec = {"output_dir": "out", key: {} if key != "anchor_level" else 2}
    spec["chapters"] = [{"file": "a.md"}]
    path = tmp_path / "metaplasmos.yml"
    path.write_text(yaml.safe_dump(spec), encoding="utf-8")
    with pytest.raises(SpecValidationError, match=key):
        convert_spec(path)


def test_chapter_blocks_override_the_spec_blocks(tmp_path: Path) -> None:
    """The blocks of a chapter override those of the specification, key by key."""
    (tmp_path / "a.md").write_text("## A\n", encoding="utf-8")
    (tmp_path / "b.md").write_text("## B\n", encoding="utf-8")
    spec = {
        "output_dir": "out",
        "read": {"headings": {"anchor_level": 2}},
        "chapters": [
            {"file": "a.md"},
            {"file": "b.md", "read": {"headings": {"anchor_level": 1}}},
        ],
    }
    path = tmp_path / "metaplasmos.yml"
    path.write_text(yaml.safe_dump(spec), encoding="utf-8")
    convert_spec(path)
    assert (tmp_path / "out" / "a.tex").read_text(encoding="utf-8") == "\\section{A}"
    assert (tmp_path / "out" / "b.tex").read_text(encoding="utf-8") == "\\subsection{B}"


def test_cli_anchor_overrides_the_settings_file(tmp_path: Path) -> None:
    """The option ``--anchor`` takes precedence over the anchor of the settings file."""
    source = tmp_path / "a.md"
    source.write_text("## A\n", encoding="utf-8")
    settings = tmp_path / "settings.yml"
    settings.write_text("read:\n  headings:\n    anchor_level: 2\n", encoding="utf-8")
    runner = CliRunner()
    from_file = runner.invoke(app, ["convert-file", str(source), "-c", str(settings)])
    from_option = runner.invoke(app, ["convert-file", str(source), "-c", str(settings), "-a", "1"])
    assert from_file.output.strip() == "\\section{A}"
    assert from_option.output.strip() == "\\subsection{A}"


@pytest.mark.parametrize(
    ("spec_extra", "message"),
    [
        ({"template": "main.tex"}, "template"),
        ({"write": {"latex": {"assembly": {"mystery": 1}}}}, "assembly key"),
        ({"chapters": [{"file": "a.md", "write": {"latex": {"assembly": {}}}}]}, "assembly"),
    ],
)
def test_assembly_keys_belong_to_the_spec_writer_block(
    tmp_path: Path, spec_extra: dict, message: str
) -> None:
    """The keys of the main file sit in write.latex.assembly of the spec, and nowhere else."""
    (tmp_path / "a.md").write_text("# A\n", encoding="utf-8")
    spec = {"output_dir": "out", "chapters": [{"file": "a.md"}], **spec_extra}
    path = tmp_path / "metaplasmos.yml"
    path.write_text(yaml.safe_dump(spec), encoding="utf-8")
    with pytest.raises((SpecValidationError, ValueError), match=message):
        convert_spec(path)
