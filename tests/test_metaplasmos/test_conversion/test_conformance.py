"""
Agreement of the Markdown reader with the conformance cases of Merismos.

The file ``tests/fixtures/merismos/markdown.yml`` copies the conformance cases of the contract
``merismos:span-kinds@1`` from commit ``d8b2396`` of Merismos, the release 0.2.0 that Metaplasmos
pins, since the package ships no case file. Each case fixes the regions that Obsidian 1.15.0
reads in a text.

The reader agrees with a case when the document model holds the same multiset of constructs as
the case: each code block, code span, formula, heading level, quotation, front matter and link
destination, with the text that a reader compares. Link texts, which the model holds as inline
content, stay out of the comparison, as does every construct outside the contract, such as an
autolink.
"""

from __future__ import annotations

from collections import Counter
from pathlib import Path
from typing import Any, Iterable
from urllib.parse import unquote

import pytest
import yaml

from metaplasmos.conversion import (
    BlockQuote,
    Callout,
    Code,
    CodeBlock,
    ConversionConfig,
    Emphasis,
    Footnote,
    LeadIn,
    Link,
    List,
    MarkdownParser,
    MarkedSpan,
    Math,
    MathBlock,
    Node,
    Paragraph,
    Quoted,
    RawBlock,
    Section,
    Strong,
    Table,
    WikiLink,
)

CASES_FILE = Path(__file__).resolve().parents[2] / "fixtures" / "merismos" / "markdown.yml"
CONTRACT = "merismos:span-kinds@1"
COMPARED_KINDS = {
    "frontmatter",
    "fenced-code",
    "indented-code",
    "inline-code",
    "display-math",
    "inline-math",
    "heading",
    "quotation",
    "link-destination",
}

Observation = tuple[str, Any]


def _load_cases() -> list[dict[str, Any]]:
    """Read the cases of the copied conformance file, and check its contract."""
    data = yaml.safe_load(CASES_FILE.read_text(encoding="utf-8"))
    assert data["contract"] == CONTRACT
    return [case for case in data["cases"] if case["source"] == "markdown"]


CASES = _load_cases()


def _region_text(text: str, region: dict[str, Any]) -> str:
    """Return the content of an expected region without its gaps."""
    start, end = region["content"]
    gaps = region.get("gaps") or []
    return "".join(
        text[index]
        for index in range(start, end)
        if not any(gap_start <= index < gap_end for gap_start, gap_end in gaps)
    )


def _normalize(kind: str, content: str | None) -> Observation:
    """Reduce a construct to the part that both readings state the same way."""
    if kind in ("fenced-code", "indented-code"):
        return ("code-block", (content or "").rstrip("\n"))
    if kind in ("quotation", "frontmatter"):
        return (kind, None)
    if kind == "link-destination":
        return (kind, unquote(content or "").replace("\\", ""))
    return (kind, (content or "").strip())


def expected(case: dict[str, Any]) -> Counter[Observation]:
    """Return the constructs that a case expects."""
    found: Counter[Observation] = Counter()
    for region in case["regions"]:
        kind = region["kind"]
        if kind not in COMPARED_KINDS:
            continue
        if kind == "heading":
            found[("heading", region["attributes"]["level"])] += 1
        else:
            content = _region_text(case["text"], region) if region.get("content") else None
            found[_normalize(kind, content)] += 1
    return found


def observed(text: str) -> Counter[Observation]:
    """Return the constructs of the document model that the reader builds for a text."""
    found: Counter[Observation] = Counter()
    settings = ConversionConfig.from_dict({"read": {"parsing": {"strip_yaml_front_matter": True}}})
    document = MarkdownParser().parse(text, settings.read)
    if document.front_matter is not None:
        found[("frontmatter", None)] += 1

    def walk_inline(nodes: Iterable[Node]) -> None:
        for node in nodes:
            if isinstance(node, Code):
                found[_normalize("inline-code", node.text)] += 1
            elif isinstance(node, Math):
                kind = "display-math" if node.display else "inline-math"
                found[_normalize(kind, node.content)] += 1
            elif isinstance(node, Link):
                if node.form != "auto":
                    found[_normalize("link-destination", node.url)] += 1
                walk_inline(node.children)
            elif isinstance(node, WikiLink):
                found[_normalize("link-destination", node.target)] += 1
            elif isinstance(node, (Strong, Emphasis, MarkedSpan, Footnote, Quoted, LeadIn)):
                walk_inline(node.children)

    def walk(nodes: Iterable[Node]) -> None:
        for node in nodes:
            if isinstance(node, Section):
                found[("heading", node.level)] += 1
                walk_inline(node.title)
            elif isinstance(node, Paragraph):
                walk_inline(node.children)
            elif isinstance(node, (CodeBlock, RawBlock)):
                content = node.content if isinstance(node, CodeBlock) else node.text
                found[_normalize("fenced-code", content)] += 1
            elif isinstance(node, MathBlock):
                found[_normalize("display-math", node.content)] += 1
            elif isinstance(node, Callout):
                found[("quotation", None)] += 1
                walk_inline(node.title or [])
                walk(node.children)
            elif isinstance(node, BlockQuote):
                found[("quotation", None)] += 1
                walk(node.children)
            elif isinstance(node, List):
                for item in node.items:
                    walk(item.content)
            elif isinstance(node, Table):
                for cell in [*node.header, *(cell for row in node.rows for cell in row)]:
                    walk_inline(cell.children)

    walk(document.children)
    return found


def test_case_file_holds_the_pinned_cases() -> None:
    """The copied file holds the 55 Markdown cases of the pinned release, all observed."""
    assert len(CASES) == 55
    assert all(case["observed"] for case in CASES)


@pytest.mark.parametrize("case", CASES, ids=[case["id"] for case in CASES])
def test_reader_agrees_with_the_case(case: dict[str, Any]) -> None:
    """The reader builds the constructs that Obsidian reads in the text of the case."""
    assert observed(case["text"]) == expected(case)
