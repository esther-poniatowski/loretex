"""Reading of inline Markdown into inline nodes.

:class:`InlineParser` applies the inline rules one after the other to the text of a block, in a
fixed order. Each rule replaces its match with a marker that stands for a node, so that the
later rules see the remaining text in place. A rule that encloses content, such as emphasis,
writes an opening and a closing marker around that content, and the later rules read the
content between them. The markers are characters of the Unicode private use areas, which no
rule matches; a final pass builds the node tree from the markers and splits the remaining text
into literal text and raw TeX.
"""

from __future__ import annotations

import re
from functools import partial
from typing import Callable, Mapping, get_args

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

# The marker of an inline equation keeps the text that the rules read before the inline nodes
# existed: underscores around a word and a number. Emphasis written with underscores around an
# equation therefore stays unread, as it did, until the reader on Merismos replaces these rules.
_MATH_TOKEN = re.compile(r"__LORETEX_MATH_(\d+)__")
_MARKER = re.compile(rf"([{_LEAF}{_OPEN}{_CLOSE}])(.)", re.DOTALL)
_RAW_TEX = re.compile(
    r"\\(?:[A-Za-z@]+\*?(?:\[[^\[\]{}]*\]|\{(?:[^{}]|\{[^{}]*\})*\})*|[^A-Za-z])",
)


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
    [Text(text='a '), Strong(children=[Text(text='b')]), Text(text=' 50%')]
    """

    _inline_code_pattern = re.compile(r"`([^`\n]+)`")
    _inline_math_dollar_pattern = re.compile(r"(?<!\\)\$(?!\$)([^$\n]+?)\$(?!\$)")
    _inline_math_paren_pattern = re.compile(r"\\\((.+?)\\\)")
    _line_break_pattern = re.compile(r"<br\s*/?>")
    _footnote_ref_pattern = re.compile(r"\[\^([^\]]+)\]")
    _wiki_link_pattern = re.compile(r"\[\[([^\]]+)\]\]")
    _citation_pattern = re.compile(r"\[@([^\]]+)\]")
    _link_pattern = re.compile(r"\[([^\]]+)\]\(([^)]+)\)")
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
        config = config or ReadConfig()
        self._label_separator = config.labels.label_separator
        self._wiki_separator = config.wiki_links.label_separator
        self._footnotes = dict(footnotes or {})
        prefixes = "|".join(re.escape(prefix) for prefix in config.cross_references.prefixes)
        self._cross_reference_pattern = (
            re.compile(rf"(?<![A-Za-z0-9_@])@((?:{prefixes}):[A-Za-z0-9:_-]+)")
            if prefixes
            else None
        )
        # Longer markers first, so that "===" is read before "==".
        self._markers = sorted(
            config.inline.marked_spans.items(), key=lambda item: len(item[1]), reverse=True
        )

    def parse(self, text: str) -> list[Inline]:
        """Read the inline content of a block.

        Parameters
        ----------
        text : str
            Inline Markdown, which may span several lines.

        Returns
        -------
        list[Inline]
            Inline nodes in reading order.
        """
        nodes: list[Node] = []
        fragments: list[str] = []
        last = 0
        # A code span ends every other construct: no rule reads across it.
        for match in self._inline_code_pattern.finditer(text):
            fragments.append(self._mark_segment(text[last : match.start()], nodes))
            fragments.append(_leaf(nodes, Code(match.group(1))))
            last = match.end()
        fragments.append(self._mark_segment(text[last:], nodes))
        return _build("".join(fragments), nodes)

    def _mark_segment(self, text: str, nodes: list[Node]) -> str:
        """Apply the rules to a text without code spans, and return it with node markers."""
        text = self._mark_math(text, nodes)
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
        if self._cross_reference_pattern is not None:
            text = _substitute(
                self._cross_reference_pattern,
                text,
                lambda m: _leaf(nodes, CrossReference(m.group(1))),
            )
        text = _substitute(self._footnote_ref_pattern, text, lambda m: self._footnote(m, nodes))
        text = _substitute(self._wiki_link_pattern, text, lambda m: self._wiki_link(m, nodes))
        text = _substitute(self._link_pattern, text, lambda m: self._link(m, nodes))
        text = _substitute(
            self._autolink_pattern,
            text,
            lambda m: _leaf(nodes, Link(url=m.group(1), form="auto")),
        )
        text = _substitute(self._bold_pattern, text, _enclose(nodes, Strong))
        text = _substitute(self._italic_star_pattern, text, _enclose(nodes, Emphasis))
        return _substitute(self._italic_underscore_pattern, text, _enclose(nodes, Emphasis))

    def _mark_math(self, text: str, nodes: list[Node]) -> str:
        """Replace each inline equation, written ``\\(...\\)`` or ``$...$``, with its marker."""

        def replace(match: re.Match[str]) -> str:
            nodes.append(Math(match.group(1)))
            return f"__LORETEX_MATH_{len(nodes) - 1}__"

        text = self._inline_math_paren_pattern.sub(replace, text)
        return self._inline_math_dollar_pattern.sub(replace, text)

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

    def _wiki_link(self, match: re.Match[str], nodes: list[Node]) -> str:
        """Read a wiki link, whose target may be followed by ``|`` and an alias."""
        target, separator, alias = match.group(1).partition("|")
        target = target.strip()
        return _leaf(
            nodes,
            WikiLink(
                target=target,
                alias=alias.strip() if separator else None,
                identifier=slugify(target, self._wiki_separator),
            ),
        )

    def _link(self, match: re.Match[str], nodes: list[Node]) -> str:
        """Read a Markdown link; its text stays in place for the later rules unless it is the URL.

        A link to ``#heading`` targets the identifier derived from the heading text.
        """
        text, url = match.group(1), match.group(2)
        if url.startswith("#"):
            identifier = slugify(url.lstrip("#"), self._label_separator)
            return _leaf(nodes, Link(url=url, identifier=identifier))
        if text.strip() == url.strip():
            return _leaf(nodes, Link(url=url, form="url"))
        return _container(nodes, Link(url=url), text)

    def _footnote(self, match: re.Match[str], nodes: list[Node]) -> str | None:
        """Place the definition of a footnote at its reference, for the later rules to read."""
        content = self._footnotes.get(match.group(1))
        if content is None:
            return None
        return _container(nodes, Footnote(), content)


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
    tokens = re.compile(rf"{_MARKER.pattern}|{_MATH_TOKEN.pattern}", re.DOTALL)
    for match in tokens.finditer(text):
        current.extend(_split_raw_tex(text[position : match.start()]))
        position = match.end()
        if match.group(3) is not None:
            current.append(_as_inline(nodes[int(match.group(3))]))
            continue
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
