"""Reading of inline Markdown into inline nodes.

:class:`InlineParser` reads the text of one block in two passes. The first pass takes the inline
regions that Merismos returns for the text: code spans, formulas, Markdown links and wikilinks.
The second pass reads the constructs that Merismos does not define, such as emphasis, citations
and footnotes, with rules applied one after the other in a fixed order.

Both passes replace what they read with markers that stand for nodes, so that each later rule
sees the remaining text in place. A construct that encloses content, such as emphasis or the
text of a link, writes an opening and a closing marker around that content, and the later rules
read the content between them. The markers are characters of the Unicode private use areas,
which no rule matches; a final pass builds the node tree from the markers and splits the
remaining text into literal text and raw TeX.
"""

from __future__ import annotations

import re
from functools import partial
from urllib.parse import unquote
from typing import Callable, Mapping, Sequence, get_args

from merismos import Region, Span, inline_regions

from ._lines import LineView, split_lines
from .labels import slugify
from .nodes import (
    Citation,
    CitationEntry,
    Code,
    CrossReference,
    Emphasis,
    Footnote,
    Image,
    Inline,
    LineBreak,
    Link,
    MarkedSpan,
    Math,
    Node,
    Quoted,
    RawInline,
    Strong,
    Text,
    WikiLink,
)
from .read_config import ReadConfig

_LEAF = "\ue000"
_OPEN = "\ue001"
_CLOSE = "\ue002"
_INDEX_BASE = 0xF0000

_MARKER = re.compile(rf"([{_LEAF}{_OPEN}{_CLOSE}])(.)", re.DOTALL)
_RAW_TEX = re.compile(
    r"\\(?:[A-Za-z@]+\*?(?:\[[^\[\]{}]*\]|\{(?:[^{}]|\{[^{}]*\})*\})*|[^A-Za-z])",
)
# A backslash before an ASCII punctuation character escapes it, as Merismos and CommonMark read.
_ESCAPE = re.compile(r"\\([!-/:-@\[-`{-~])")

RAW_TEX_ESCAPES = frozenset("()[],;:\\")
"""Characters whose escape stays raw TeX: the formula delimiters ``\\(``, ``\\)``, ``\\[`` and
``\\]``, the spaces ``\\,``, ``\\;`` and ``\\:``, and the line break ``\\\\``.

Obsidian reads these escapes as literal characters. A source written for LaTeX means the TeX
command, and Merismos reads the same regions in both cases, so the reader keeps the command.
"""

INLINE_KINDS = frozenset({"inline-code", "inline-math", "display-math", "link"})
"""Kinds of the Merismos regions that the inline reader takes; their child regions follow."""


class InlineParser:
    """Read inline Markdown into inline nodes.

    Parameters
    ----------
    config : ReadConfig, optional
        Settings of the reader: the prefixes of cross-references, the markers of marked spans
        and the separators of the identifiers.
    footnotes : Mapping[str, str], optional
        Text of each footnote definition by its key; a reference to a key without a
        definition stays literal text.

    Examples
    --------
    >>> InlineParser().parse("a **b** 50%")
    [Text(text='a ', literal=False), Strong(children=[Text(text='b', literal=False)]), \
Text(text=' 50%', literal=False)]
    """

    _line_break_pattern = re.compile(r"<br\s*/?>")
    _footnote_ref_pattern = re.compile(r"\[\^([^\]]+)\]")
    _citation_pattern = re.compile(r"\[@([^\]]+)\]")
    _autolink_pattern = re.compile(r"<(https?://[^>]+)>")
    _bold_pattern = re.compile(r"\*\*([^*\n]+)\*\*")
    _italic_star_pattern = re.compile(r"(?<![A-Za-z0-9*])\*([^*\n]+)\*(?![A-Za-z0-9*])")
    _italic_underscore_pattern = re.compile(r"(?<![A-Za-z0-9_])_([^_\n]+)_(?![A-Za-z0-9_])")
    _image_pattern = re.compile(r"<img src=\"([^\"]+)\.svg\" width=\"(\d+)\"[^>]*>")

    def __init__(
        self,
        config: ReadConfig | None = None,
        footnotes: Mapping[str, str] | None = None,
    ) -> None:
        self._config = config or ReadConfig()
        self._label_separator = self._config.labels.label_separator
        self._wiki_separator = self._config.wiki_links.label_separator
        self._footnotes = dict(footnotes or {})
        prefixes = "|".join(
            re.escape(prefix) for prefix in self._config.cross_references.prefixes
        )
        self._cross_reference_pattern = (
            re.compile(rf"(?<![A-Za-z0-9_@])@((?:{prefixes}):[A-Za-z0-9:_-]+)")
            if prefixes
            else None
        )
        bare = self._config.citations.bare_key_pattern
        self._bare_citation_pattern = (
            re.compile(rf"\[((?:{bare})(?:,\s*(?:{bare}))*)\](?!\()") if bare else None
        )
        self._quote_pattern = (
            re.compile(r'"([^"]+)"') if self._config.inline.straight_quotes else None
        )
        # Longer markers first, so that "===" is read before "==".
        self._markers = sorted(
            self._config.inline.marked_spans.items(), key=lambda item: len(item[1]), reverse=True
        )

    def parse(self, text: str) -> list[Inline]:
        """Read a text as the inline content of one paragraph.

        Parameters
        ----------
        text : str
            Inline Markdown, which may span several lines.

        Returns
        -------
        list[Inline]
            Inline nodes in reading order.
        """
        views = split_lines(text) or [LineView(0, "")]
        regions = inline_regions(text, [Span(view.start, view.end) for view in views])
        return self.parse_views(views, list(regions))

    def parse_views(self, views: Sequence[LineView], regions: Sequence[Region]) -> list[Inline]:
        """Read the lines of one block, given the regions that Merismos returns for the source.

        Parameters
        ----------
        views : Sequence[LineView]
            Lines of the block, without their container prefixes, in order.
        regions : Sequence[Region]
            Regions of the source in the order of Merismos; the regions outside the lines and
            the regions of other kinds are ignored.

        Returns
        -------
        list[Inline]
            Inline nodes in reading order.
        """
        if not views:
            return []
        text, positions = _join(views)
        first, last = views[0].start, views[-1].end
        selected = [
            region
            for region in regions
            if (region.kind in INLINE_KINDS or region.kind.startswith("link-"))
            and first <= region.range.start
            and region.range.end <= last
        ]
        nodes: list[Node] = []
        marked = _RegionMarker(self, text, positions, nodes).emit(0, len(text), selected)
        return _build(self._mark_rules(marked, nodes), nodes)

    def _mark_rules(self, text: str, nodes: list[Node]) -> str:
        """Apply the escapes and the rules of the constructs outside Merismos."""
        text = _substitute(_ESCAPE, text, lambda m: _leaf(nodes, _escaped(m.group(1))))
        text = _substitute(self._line_break_pattern, text, lambda m: _leaf(nodes, LineBreak()))
        for name, marker in self._markers:
            pattern = re.compile(rf"{re.escape(marker)}([^\n]+?){re.escape(marker)}")
            text = _substitute(pattern, text, _enclose(nodes, partial(MarkedSpan, name)))
        text = _substitute(
            self._image_pattern,
            text,
            lambda m: _leaf(nodes, Image(source_path=m.group(1), width_px=int(m.group(2)))),
        )
        text = _substitute(self._citation_pattern, text, lambda m: self._citation(m, nodes))
        if self._bare_citation_pattern is not None:
            text = _substitute(
                self._bare_citation_pattern, text, lambda m: self._bare_citation(m, nodes)
            )
        if self._cross_reference_pattern is not None:
            text = _substitute(
                self._cross_reference_pattern,
                text,
                lambda m: _leaf(nodes, CrossReference(m.group(1))),
            )
        text = _substitute(self._footnote_ref_pattern, text, lambda m: self._footnote(m, nodes))
        text = _substitute(
            self._autolink_pattern,
            text,
            lambda m: _leaf(nodes, Link(url=m.group(1), form="auto")),
        )
        if self._quote_pattern is not None:
            text = _substitute(self._quote_pattern, text, _enclose(nodes, Quoted))
        text = _substitute(self._bold_pattern, text, _enclose(nodes, Strong))
        text = _substitute(self._italic_star_pattern, text, _enclose(nodes, Emphasis))
        return _substitute(self._italic_underscore_pattern, text, _enclose(nodes, Emphasis))

    def _citation(self, match: re.Match[str], nodes: list[Node]) -> str:
        """Read the keys of a citation group, separated by semicolons, with their locators."""
        entries: list[CitationEntry] = []
        for part in match.group(1).split(";"):
            part = part.strip()
            if not part:
                continue
            key, separator, locator = part.partition(",")
            entries.append(
                CitationEntry(
                    key=key.strip().lstrip("@"),
                    locator=locator.strip() if separator else None,
                )
            )
        if not entries:
            return match.group(1)
        return _leaf(nodes, Citation(entries))

    def _bare_citation(self, match: re.Match[str], nodes: list[Node]) -> str:
        """Read citation keys written in brackets without ``@``, separated by commas."""
        keys = [key.strip() for key in match.group(1).split(",")]
        return _leaf(nodes, Citation([CitationEntry(key) for key in keys], bare=True))

    def _footnote(self, match: re.Match[str], nodes: list[Node]) -> str | None:
        """Read the definition of a footnote at its reference.

        The definition is read as a paragraph of its own, without footnotes, so that a
        definition that refers to itself ends.
        """
        content = self._footnotes.get(match.group(1))
        if content is None:
            return None
        children = InlineParser(self._config).parse(content)
        return _leaf(nodes, Footnote(children=children, key=match.group(1)))

    def wiki_link(self, target: str, alias: str | None, embed: bool) -> WikiLink:
        """Build a wikilink, with the identifier derived from its target."""
        return WikiLink(
            target=target,
            alias=alias,
            identifier=slugify(target, self._wiki_separator),
            embed=embed,
        )

    def heading_identifier(self, text: str) -> str:
        """Derive the identifier of a heading or of a link to a heading from its text."""
        return slugify(text, self._label_separator)


class _RegionMarker:
    """Replace the Merismos regions of a joined text with node markers, from left to right."""

    def __init__(
        self,
        reader: InlineParser,
        text: str,
        positions: dict[int, int],
        nodes: list[Node],
    ) -> None:
        self._reader = reader
        self._text = text
        self._positions = positions
        self._nodes = nodes

    def _at(self, offset: int) -> int:
        """Return the position in the joined text of a source offset."""
        return self._positions[offset]

    def _slice(self, span: Span) -> str:
        """Return the joined text that a source span covers, its gaps excluded."""
        return self._text[self._at(span.start) : self._at(span.end)]

    def emit(self, low: int, high: int, regions: Sequence[Region]) -> str:
        """Return the joined text between two positions, its regions replaced by markers.

        The regions arrive in the order of Merismos, each container before the regions that it
        holds, so the regions that follow a region and end inside it are its descendants.
        """
        parts: list[str] = []
        position = low
        index = 0
        while index < len(regions):
            region = regions[index]
            end = index + 1
            while end < len(regions) and regions[end].range.end <= region.range.end:
                end += 1
            start = self._at(region.range.start)
            parts.append(self._text[position:start])
            parts.append(self._marker(region, regions[index + 1 : end]))
            position = self._at(region.range.end)
            index = end
        parts.append(self._text[position:high])
        return "".join(parts)

    def _marker(self, region: Region, children: Sequence[Region]) -> str:
        """Return the marker of one region, whose child regions it may enclose."""
        nodes = self._nodes
        if region.kind == "inline-code":
            return _leaf(nodes, Code(self._slice(_content(region))))
        if region.kind in ("inline-math", "display-math"):
            content = self._slice(_content(region))
            return _leaf(nodes, Math(content, display=region.kind == "display-math"))
        if region.kind != "link":
            # A child region met alone belongs to a link outside the lines; it reads as text.
            return self._slice(region.range)
        # The children include the regions nested in the link text, such as an embedded image;
        # the destination of the link itself lies outside its link text.
        label = next((child for child in children if child.kind == "link-text"), None)
        destination = next(
            (
                child
                for child in children
                if child.kind == "link-destination"
                and (label is None or not _inside(child.range, label.range))
            ),
            None,
        )
        target = self._slice(_content(destination)) if destination is not None else ""
        embed = bool(region.attributes.get("embed"))
        if region.attributes.get("syntax") == "wiki":
            alias = self._slice(_content(label)).strip() if label is not None else None
            return _leaf(nodes, self._reader.wiki_link(target.strip(), alias, embed))
        url = _ESCAPE.sub(r"\1", target)
        label_text = self._slice(_content(label)) if label is not None else ""
        identifier = (
            self._reader.heading_identifier(unquote(url[1:])) if url.startswith("#") else None
        )
        if identifier is None and label_text.strip() == target.strip():
            return _leaf(nodes, Link(url=url, form="url", embed=embed))
        if label is None:
            return _leaf(nodes, Link(url=url, identifier=identifier, embed=embed))
        assert label is not None
        content_span = _content(label)
        inner = [
            child
            for child in children
            if content_span.start <= child.range.start and child.range.end <= content_span.end
            and child is not label
        ]
        content = self.emit(self._at(content_span.start), self._at(content_span.end), inner)
        return _container(nodes, Link(url=url, identifier=identifier, embed=embed), content)


def _escaped(char: str) -> Inline:
    """Return the node of an escaped character: raw TeX for a TeX command, else literal text."""
    if char in RAW_TEX_ESCAPES:
        return RawInline("tex", "\\" + char)
    return Text(char, literal=True)


def _inside(inner: Span, outer: Span) -> bool:
    """Whether a span lies inside another one."""
    return outer.start <= inner.start and inner.end <= outer.end


def _content(region: Region) -> Span:
    """Return the content span of a region that has one."""
    assert region.content is not None, region.kind
    return region.content


def _join(views: Sequence[LineView]) -> tuple[str, dict[int, int]]:
    """Join the lines of a block with ``\\n``, and map each source offset to its position.

    The end offset of a line maps to the position of the ``\\n`` that joins it to the next line,
    or to the end of the joined text for the last line.
    """
    parts: list[str] = []
    positions: dict[int, int] = {}
    position = 0
    for view in views:
        for offset in range(view.start, view.end):
            positions[offset] = position + offset - view.start
        positions[view.end] = position + len(view.text)
        parts.append(view.text)
        position += len(view.text) + 1
    return "\n".join(parts), positions


def _enclose(nodes: list[Node], make: Callable[[], Node]) -> Callable[[re.Match[str]], str]:
    """Return the replacement of a rule whose first group is the content of a new node."""
    return lambda match: _container(nodes, make(), match.group(1))


def _leaf(nodes: list[Node], node: Node) -> str:
    """Store a node without content and return its marker."""
    nodes.append(node)
    return _LEAF + chr(_INDEX_BASE + len(nodes) - 1)


def _container(nodes: list[Node], node: Node, content: str) -> str:
    """Store a node that encloses content and return the content between its markers."""
    nodes.append(node)
    index = chr(_INDEX_BASE + len(nodes) - 1)
    return f"{_OPEN}{index}{content}{_CLOSE}{index}"


def _substitute(
    pattern: re.Pattern[str],
    text: str,
    replace: Callable[[re.Match[str]], str | None],
) -> str:
    """Replace each match of a rule, unless the match cuts the content of a node in two.

    A replacement of ``None`` keeps the matched text, for a rule that declines a match.
    """

    def apply(match: re.Match[str]) -> str:
        if not _balanced(match.group(0)):
            return match.group(0)
        replacement = replace(match)
        return match.group(0) if replacement is None else replacement

    return pattern.sub(apply, text)


def _balanced(text: str) -> bool:
    """Whether every opening marker of a text is closed in it, in nested order."""
    stack: list[str] = []
    for kind, index in _MARKER.findall(text):
        if kind == _OPEN:
            stack.append(index)
        elif kind == _CLOSE:
            if not stack or stack.pop() != index:
                return False
    return not stack


def _build(text: str, nodes: list[Node]) -> list[Inline]:
    """Build the node tree from a text with node markers."""
    root: list[Inline] = []
    stack: list[tuple[Node, list[Inline]]] = []
    current = root
    position = 0
    for match in _MARKER.finditer(text):
        current.extend(_split_raw_tex(text[position : match.start()]))
        position = match.end()
        kind, node = match.group(1), nodes[ord(match.group(2)) - _INDEX_BASE]
        if kind == _LEAF:
            current.append(_as_inline(node))
        elif kind == _OPEN:
            stack.append((node, current))
            current = []
        else:
            container, parent = stack.pop()
            container.children = current  # type: ignore[attr-defined]
            parent.append(_as_inline(container))
            current = parent
    current.extend(_split_raw_tex(text[position:]))
    return root


def _split_raw_tex(text: str) -> list[Inline]:
    """Split a text without markers into literal text and raw TeX commands."""
    parts: list[Inline] = []
    position = 0
    for match in _RAW_TEX.finditer(text):
        if match.start() > position:
            parts.append(Text(text[position : match.start()]))
        parts.append(RawInline("tex", match.group(0)))
        position = match.end()
    if position < len(text):
        parts.append(Text(text[position:]))
    return parts


def _as_inline(node: Node) -> Inline:
    """Narrow a stored node to an inline node; every rule stores inline nodes only."""
    assert isinstance(node, get_args(Inline))
    return node  # type: ignore[return-value]
