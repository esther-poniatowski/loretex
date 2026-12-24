"""Contract tests for configurable Markdown ports."""

from __future__ import annotations

from pathlib import Path
import stat

import pytest
import yaml
from typer.testing import CliRunner

from metaplasmos.api import convert_spec
from metaplasmos.cli import app
from metaplasmos.config.exceptions import SpecValidationError
from metaplasmos.conversion import (
    ConversionConfig,
    ConversionError,
    MarkdownToLaTeXConverter,
)


def _write_spec(path: Path, data: dict) -> Path:
    path.write_text(yaml.safe_dump(data, sort_keys=False), encoding="utf-8")
    return path


def test_configurable_port_renders_every_declared_output_deterministically(
    tmp_path: Path,
) -> None:
    source = tmp_path / "abstract.md"
    source.write_text(
        """---
role: section
---
# A **structured** title

## Abstract

See @eq:fixed, @fig:all, @sec:method and @tab:cases [@Smith2020; @Jones2021].

$$
x = 1
$$ {#eq:fixed}

```latex
\\input{figure/_figure}
```

## Method

Body.
""",
        encoding="utf-8",
    )
    spec = _write_spec(
        tmp_path / "metaplasmos.yml",
        {
            "output_dir": "out",
            "read": {
                "parsing": {"strip_yaml_front_matter": True},
                "headings": {"drop_first_heading": True},
                "code_blocks": {"raw_tex_languages": ["latex"]},
                "cross_references": {"prefixes": ["eq", "fig", "sec", "tab"]},
            },
            "write": {
                "latex": {
                    "headings": {"environments": {"Abstract": "abstract"}},
                    "cross_references": {"template": "\\ref{{{label}}}"},
                    "citations": {"cite_template": "\\citep{{{keys}}}"},
                }
            },
            "chapters": [
                {
                    "file": "abstract.md",
                    "output": "abstract.tex",
                    "title": {
                        "output": "title.tex",
                        "template": "\\title{{{title}}}\n",
                    },
                }
            ],
        },
    )

    first = convert_spec(spec)
    body_path = tmp_path / "out" / "abstract.tex"
    title_path = tmp_path / "out" / "title.tex"
    first_body = body_path.read_bytes()
    first_title = title_path.read_bytes()
    second = convert_spec(spec)

    body = first_body.decode()
    assert first.chapter_outputs == [body_path]
    assert first.auxiliary_outputs == [title_path]
    assert second == first
    assert body_path.read_bytes() == first_body
    assert title_path.read_bytes() == first_title
    assert title_path.read_text(encoding="utf-8") == ("\\title{A \\textbf{structured} title}\n")
    assert "\\section{A" not in body
    assert "\\begin{abstract}" in body
    assert "\\end{abstract}\n\n\\input{figure/_figure}" in body
    assert "\\begin{equation}\\label{eq:fixed}" in body
    for label in ("eq:fixed", "fig:all", "sec:method", "tab:cases"):
        assert f"\\ref{{{label}}}" in body
    assert "\\citep{Smith2020,Jones2021}" in body


def test_later_conversion_failure_preserves_previous_outputs(tmp_path: Path) -> None:
    good = tmp_path / "good.md"
    bad = tmp_path / "bad.md"
    good.write_text("# Good\n\nAccepted.\n", encoding="utf-8")
    bad.write_text("No heading for the declared title.\n", encoding="utf-8")
    output_dir = tmp_path / "out"
    output_dir.mkdir()
    good_output = output_dir / "good.tex"
    bad_output = output_dir / "bad.tex"
    good_output.write_text("accepted good", encoding="utf-8")
    bad_output.write_text("accepted bad", encoding="utf-8")
    spec = _write_spec(
        tmp_path / "metaplasmos.yml",
        {
            "output_dir": "out",
            "chapters": [
                {"file": "good.md", "output": "good.tex"},
                {
                    "file": "bad.md",
                    "output": "bad.tex",
                    "title": {"output": "bad-title.tex", "template": "{title}"},
                },
            ],
        },
    )

    with pytest.raises(ConversionError, match="requires a heading"):
        convert_spec(spec)

    assert good_output.read_text(encoding="utf-8") == "accepted good"
    assert bad_output.read_text(encoding="utf-8") == "accepted bad"


def test_display_math_preserves_source_paragraph_boundaries() -> None:
    converter = MarkdownToLaTeXConverter()

    continuous = converter.convert_string("Before:\n$$\nx = 1\n$$\nAfter.")
    separated = converter.convert_string("Before.\n\n$$\nx = 1\n$$\n\nAfter.")

    assert "Before:\n$$x = 1$$\nAfter." in continuous
    assert "Before.\n\n$$x = 1$$\n\nAfter." in separated


@pytest.mark.parametrize(
    ("continuous_source", "separated_source", "prefix"),
    [
        (
            "> [!note]\n> Before:\n> $$\n> x = 1\n> $$\n> After.",
            "> [!note]\n> Before.\n>\n> $$\n> x = 1\n> $$\n>\n> After.",
            "\\begin{notebox}\n",
        ),
        (
            "- Before:\n  $$\n  x = 1\n  $$\n  After.",
            "- Before.\n\n  $$\n  x = 1\n  $$\n\n  After.",
            "\\item ",
        ),
    ],
)
def test_nested_display_math_preserves_source_paragraph_boundaries(
    continuous_source: str,
    separated_source: str,
    prefix: str,
) -> None:
    converter = MarkdownToLaTeXConverter()

    continuous = converter.convert_string(continuous_source)
    separated = converter.convert_string(separated_source)

    assert f"{prefix}Before:\n$$x = 1$$\nAfter." in continuous
    assert f"{prefix}Before.\n\n$$x = 1$$\n\nAfter." in separated


def test_title_rendering_failure_preserves_previous_outputs(tmp_path: Path) -> None:
    source = tmp_path / "source.md"
    source.write_text("# Title\n\nBody.\n", encoding="utf-8")
    output_dir = tmp_path / "out"
    output_dir.mkdir()
    body_output = output_dir / "body.tex"
    title_output = output_dir / "title.tex"
    body_output.write_text("accepted body", encoding="utf-8")
    title_output.write_text("accepted title", encoding="utf-8")
    spec = _write_spec(
        tmp_path / "metaplasmos.yml",
        {
            "output_dir": "out",
            "chapters": [
                {
                    "file": "source.md",
                    "output": "body.tex",
                    "title": {
                        "output": "title.tex",
                        "template": "{title} {",
                    },
                }
            ],
        },
    )

    with pytest.raises(ConversionError, match="invalid title template"):
        convert_spec(spec)

    assert body_output.read_text(encoding="utf-8") == "accepted body"
    assert title_output.read_text(encoding="utf-8") == "accepted title"


def test_duplicate_declared_outputs_fail_before_writing(tmp_path: Path) -> None:
    source = tmp_path / "source.md"
    source.write_text("# Title\n\nBody.\n", encoding="utf-8")
    target = tmp_path / "out" / "same.tex"
    target.parent.mkdir()
    target.write_text("accepted", encoding="utf-8")
    spec = _write_spec(
        tmp_path / "metaplasmos.yml",
        {
            "output_dir": "out",
            "chapters": [
                {
                    "file": "source.md",
                    "output": "same.tex",
                    "title": {
                        "output": "same.tex",
                        "template": "\\title{{{title}}}\n",
                    },
                }
            ],
        },
    )

    with pytest.raises(ConversionError, match="duplicate output path"):
        convert_spec(spec)

    assert target.read_text(encoding="utf-8") == "accepted"


def test_cli_resolves_paths_from_the_specification_directory(tmp_path: Path) -> None:
    source = tmp_path / "chapter.md"
    source.write_text("# Relative\n\nBody.\n", encoding="utf-8")
    spec = _write_spec(
        tmp_path / "metaplasmos.yml",
        {"output_dir": "out", "chapters": [{"file": "chapter.md"}]},
    )

    result = CliRunner().invoke(app, ["convert", "--spec", str(spec)])

    assert result.exit_code == 0
    assert (tmp_path / "out" / "chapter.tex").exists()


def test_unknown_title_field_is_rejected(tmp_path: Path) -> None:
    spec = {
        "chapters": [
            {
                "file": "chapter.md",
                "title": {
                    "output": "title.tex",
                    "template": "{title}",
                    "mystery": True,
                },
            }
        ]
    }

    with pytest.raises(SpecValidationError, match="Unknown chapter title key"):
        convert_spec(spec)


@pytest.mark.parametrize(
    "settings",
    [
        {"read": {"headings": {"mystery": True}}},
        {"read": {"cross_references": {"mystery": True}}},
        {"read": {"code_blocks": {"mystery": True}}},
        {"write": {"latex": {"headings": {"mystery": True}}}},
        {"write": {"latex": {"math": {"mystery": True}}}},
        {"write": {"html": {}}},
        {"conversion": {}},
    ],
)
def test_unknown_fields_in_settings_blocks_are_rejected(settings: dict) -> None:
    with pytest.raises(ValueError, match="Unknown .* key"):
        ConversionConfig.from_dict(settings)


def test_replacement_preserves_existing_output_permissions(tmp_path: Path) -> None:
    source = tmp_path / "source.md"
    source.write_text("# Title\n", encoding="utf-8")
    target = tmp_path / "out" / "source.tex"
    target.parent.mkdir()
    target.write_text("accepted", encoding="utf-8")
    target.chmod(0o640)
    spec = _write_spec(
        tmp_path / "metaplasmos.yml",
        {
            "output_dir": "out",
            "chapters": [{"file": "source.md", "output": "source.tex"}],
        },
    )

    convert_spec(spec)

    assert stat.S_IMODE(target.stat().st_mode) == 0o640
