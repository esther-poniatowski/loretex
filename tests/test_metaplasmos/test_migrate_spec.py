"""Tests for the script that rewrites a specification from the block conversion."""

from __future__ import annotations

import importlib.util
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[2] / "scripts" / "migrate_spec.py"
_spec = importlib.util.spec_from_file_location("migrate_spec", SCRIPT)
assert _spec is not None and _spec.loader is not None
migrate_spec_module = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(migrate_spec_module)
migrate_spec = migrate_spec_module.migrate_spec


def test_anchor_of_the_conversion_block_never_reached_a_chapter() -> None:
    """The top-level anchor, not the anchor of the conversion block, reaches the chapters."""
    migrated = migrate_spec(
        {
            "anchor_level": 2,
            "conversion": {"headings": {"anchor_level": 3, "commands": {1: "chapter"}}},
            "chapters": [{"file": "a.md"}, {"file": "b.md", "anchor_level": 1}],
        }
    )
    assert migrated["read"]["headings"]["anchor_level"] == 2
    assert migrated["write"]["latex"]["headings"] == {"commands": {1: "chapter"}}
    assert "read" not in migrated["chapters"][0]
    assert migrated["chapters"][1]["read"] == {"headings": {"anchor_level": 1}}


def test_nonempty_block_without_markers_reads_no_marked_span() -> None:
    """A non-empty conversion block that omits the markers turns them off."""
    migrated = migrate_spec({"conversion": {"parsing": {"strip_yaml_front_matter": True}}})
    assert migrated["read"]["inline"] == {"marked_spans": {}}


def test_absent_block_keeps_the_default_markers() -> None:
    """A specification without a conversion block keeps the default marked span."""
    assert migrate_spec({"chapters": [{"file": "a.md"}]}) == {"chapters": [{"file": "a.md"}]}


def test_markers_are_named_in_both_blocks() -> None:
    """Each marker gets one name, shared by the reader block and the writer block."""
    migrated = migrate_spec(
        {"conversion": {"inline": {"custom_markers": {"==": "\\hl{{{text}}}", "++": "\\u{{{text}}}"}}}}
    )
    assert migrated["read"]["inline"]["marked_spans"] == {"highlight": "==", "span1": "++"}
    assert migrated["write"]["latex"]["inline"]["marked_spans"] == {
        "highlight": "\\hl{{{text}}}",
        "span1": "\\u{{{text}}}",
    }


def test_label_prefix_carries_its_separator() -> None:
    """The former prefix and separator become one literal prefix, and the separator is read."""
    migrated = migrate_spec(
        {"conversion": {"labels": {"label_prefix": "sec", "label_separator": "_"}}}
    )
    assert migrated["write"]["latex"]["labels"] == {"label_prefix": "sec_"}
    assert migrated["read"]["labels"] == {"label_separator": "_"}


def test_reader_keys_and_renamed_keys_move_to_read() -> None:
    """Reader keys move to read; emit_first is inverted and passthrough languages renamed."""
    migrated = migrate_spec(
        {
            "rules": {
                "headings": {"emit_first": False},
                "code-blocks": {"passthrough_languages": ["latex"], "environment": "minted"},
                "cross_references": {"prefixes": ["fig"], "template": "\\cref{{{label}}}"},
                "horizontal_rule": "\\hrule",
            }
        }
    )
    assert migrated["read"]["headings"] == {"drop_first_heading": True}
    assert migrated["read"]["code_blocks"] == {"raw_tex_languages": ["latex"]}
    assert migrated["read"]["cross_references"] == {"prefixes": ["fig"]}
    assert migrated["write"]["latex"]["code_blocks"] == {"environment": "minted"}
    assert migrated["write"]["latex"]["cross_references"] == {"template": "\\cref{{{label}}}"}
    assert migrated["write"]["latex"]["horizontal_rule"] == {"template": "\\hrule"}


def test_chapter_options_become_chapter_blocks() -> None:
    """The overrides of a chapter, under any former name, become its blocks."""
    migrated = migrate_spec(
        {"chapters": [{"file": "a.md", "options": {"headings": {"emit_first": True}}}]}
    )
    assert migrated["chapters"][0] == {
        "file": "a.md",
        "read": {"headings": {"drop_first_heading": False}},
    }


def test_assembly_keys_move_under_the_latex_writer() -> None:
    """The keys of the main LaTeX file move into write.latex.assembly; the metadata stays."""
    migrated = migrate_spec(
        {
            "title": "T",
            "template": "main.tex",
            "main_output": "main.tex",
            "document_font": "\\sffamily",
            "chapters": [{"file": "a.md"}],
        }
    )
    assert migrated["title"] == "T"
    assert migrated["write"]["latex"]["assembly"] == {
        "template": "main.tex",
        "main_output": "main.tex",
        "document_font": "\\sffamily",
    }
    assert "template" not in migrated
