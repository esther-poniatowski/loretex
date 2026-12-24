"""Reading of Markdown blocks into the document model.

:class:`MarkdownParser` reads the blocks of a source over views of its lines, which keep their
source offsets inside every container. Merismos segments the whole source first, under the
contract ``merismos:span-kinds@1``, and its regions decide the block kinds that it defines: the
front matter, the headings, the fenced and indented code, the display formulas and the
quotations, callouts included. The parser reads the other blocks itself: the lists, the tables,
the horizontal rules, the image lines and the paragraphs. The inline reader then reads the text of
each block from the regions of Merismos that lie in its lines.
"""

from __future__ import annotations

from dataclasses import dataclass, field
import re
from typing import Sequence

from merismos import Region, content_view, segment

from ._lines import LineView, split_lines
from .constants import TAB_WIDTH
from .exceptions import InvalidImageError, InvalidListError
from .inline_parser import InlineParser
from .nodes import (
    BlockQuote,
    Callout,
    CodeBlock,
    Document,
    HorizontalRule,
    Image,
    Inline,
    List,
    ListItem,
    MathBlock,
    Node,
    LeadIn,
    Paragraph,
    RawBlock,
    Section,
    Strong,
    Table,
    TableCell,
    Text,
)
from .read_config import ReadConfig

BLOCK_KINDS = frozenset({"heading", "fenced-code", "indented-code", "quotation"})
"""Kinds of the Merismos regions that open a block wherever they start a line."""

_FORMULA_LABEL = re.compile(r"^\s+\{#(?P<label>[A-Za-z0-9:_-]+)\}\s*$")
"""Label written after the closing delimiter of a display formula, such as ``{#eq:energy}``."""


@dataclass
class _ReadContext:
    """Source, regions, settings and inline reader of one call of :meth:`MarkdownParser.parse`."""

    source: str
    settings: ReadConfig
    inline: InlineParser
    regions: Sequence[Region]
    blocks: dict[int, Region] = field(default_factory=dict)
    formulas: dict[int, Region] = field(default_factory=dict)

    def __post_init__(self) -> None:
        for region in self.regions:
            if region.kind in BLOCK_KINDS:
                self.blocks.setdefault(region.range.start, region)
            elif region.kind == "display-math":
                self.formulas.setdefault(region.range.start, region)

    def block_at(self, line: LineView) -> Region | None:
        """Return the block region that starts on a line, after its indentation, if any."""
        for offset in range(line.start, line.start + line.indent + 1):
            region = self.blocks.get(offset)
            if region is not None:
                return region
        return None

    def formula_at(self, line: LineView) -> tuple[Region, str | None] | None:
        """Return the display formula that fills a line from its indentation, with its label.

        A formula is a block when no text precedes it on its first line, and when at most a
        label written ``{#label}`` follows it on its last line. A formula inside a sentence is
        inline content of its paragraph.
        """
        for offset in range(line.start, line.start + line.indent + 1):
            region = self.formulas.get(offset)
            if region is None:
                continue
            line_end = self.source.find("\n", region.range.end)
            rest = self.source[region.range.end : line_end if line_end >= 0 else None]
            rest = rest.rstrip("\r")
            if rest.strip() == "":
                return region, None
            label = _FORMULA_LABEL.match(rest)
            return (region, label.group("label")) if label else None
        return None

    def read_inline(self, views: Sequence[LineView]) -> list[Inline]:
        """Read the text of a block whose lines are given."""
        return self.inline.parse_views(views, self.regions)


class MarkdownParser:
    """Read Markdown blocks into the document model; an :class:`InlineParser` reads their text."""

    _list_item_pattern = re.compile(
        r"^(?P<indent>[ \t]*)(?P<marker>(?:[-*+])|(?:\d+\.))\s+(?P<content>.*)$"
    )
    _image_line_pattern = re.compile(
        r"^<img src=\"(?P<path>[^\"]+)\.svg\" width=\"(?P<width>\d+)\"[^>]*>$"
    )
    _table_row_pattern = re.compile(r"^\|(.+)\|$")
    _table_separator_pattern = re.compile(r"^\|[\s:|-]+\|$")
    _horizontal_rule_pattern = re.compile(r"^[ \t]*([-*_])(?:[ \t]*\1){2,}[ \t]*$")
    _quote_prefix = re.compile(r"^[ \t]*> ?")
    _callout_header = re.compile(r"^\[!(?P<type>[^\]]+)\][+-]?(?P<title>.*)$")

    def parse(self, source: str, settings: ReadConfig | None = None) -> Document:
        """Read a Markdown source into a document.

        Parameters
        ----------
        source : str
            Markdown source.
        settings : ReadConfig, optional
            Settings of the reader; the default reads with the default settings.

        Returns
        -------
        Document
            Document that holds the blocks of the source, titled by its first heading.
        """
        settings = settings or ReadConfig()
        source, footnotes = _extract_footnotes(source)
        regions = list(segment(source, "markdown"))
        lines = split_lines(source)
        front_matter = None
        opening = next((region for region in regions if region.kind == "frontmatter"), None)
        if opening is not None and settings.parsing.strip_yaml_front_matter:
            front_matter = content_view(source, opening).text
            lines = [line for line in lines if line.start > opening.range.end]
        ctx = _ReadContext(
            source=source,
            settings=settings,
            inline=InlineParser(settings, footnotes),
            regions=regions,
        )
        children = self._parse_lines(lines, ctx)
        first = next((child for child in children if isinstance(child, Section)), None)
        dropped = None
        if first is not None and settings.headings.drop_first_heading:
            children.remove(first)
            dropped = first
        return Document(
            children=children,
            title=first.title if first is not None else None,
            front_matter=front_matter,
            dropped_heading=dropped,
        )

    # --- Blocks ------------------------------------------------

    def _parse_lines(self, lines: Sequence[LineView], ctx: _ReadContext) -> list[Node]:
        """Read the blocks of a container, given the views of its lines."""
        nodes: list[Node] = []
        i = 0
        while i < len(lines):
            line = lines[i]
            if line.is_blank():
                i += 1
                continue

            region = ctx.block_at(line)
            if region is not None:
                consumed = _lines_until(lines, i, region.range.end)
                nodes.append(self._read_block(region, lines[i : i + consumed], ctx))
                i += consumed
                continue

            formula = ctx.formula_at(line)
            if formula is not None:
                region, label = formula
                consumed = _lines_until(lines, i, region.range.end)
                nodes.append(
                    MathBlock(
                        content=_formula_text(ctx.source, region),
                        label=label,
                        paragraph_break_before=i > 0 and lines[i - 1].is_blank(),
                        paragraph_break_after=i + consumed < len(lines)
                        and lines[i + consumed].is_blank(),
                    )
                )
                i += consumed
                continue

            if self._horizontal_rule_pattern.match(line.text):
                nodes.append(HorizontalRule())
                i += 1
                continue

            if self._list_item_pattern.match(line.text):
                list_node, consumed = self._parse_list(lines, i, ctx)
                nodes.append(list_node)
                i += consumed
                continue

            if self._image_line_pattern.match(line.text.strip()):
                nodes.append(self._parse_image_line(line, i))
                i += 1
                continue

            if self._is_table_start(lines, i):
                table, consumed = self._parse_table(lines, i, ctx)
                nodes.append(table)
                i += consumed
                continue

            consumed = self._paragraph_length(lines, i, ctx)
            children = ctx.read_inline(lines[i : i + consumed])
            if ctx.settings.paragraphs.lead_ins:
                children = _read_lead_in(children, ctx.settings.paragraphs.lead_in_qualifiers)
            nodes.append(Paragraph(children=children))
            i += consumed
        return nodes

    def _paragraph_length(self, lines: Sequence[LineView], start: int, ctx: _ReadContext) -> int:
        """Count the lines of the paragraph that starts at a line.

        A paragraph ends before a blank line, a block region, a display formula on lines of its
        own, a horizontal rule, a list item, an image line or a table. An inline region that
        crosses a blank line, such as a display formula, keeps the paragraph open to its end.
        """
        open_until = -1
        i = start
        while i < len(lines):
            line = lines[i]
            if i > start and line.start > open_until:
                if (
                    line.is_blank()
                    or ctx.block_at(line) is not None
                    or ctx.formula_at(line) is not None
                    or self._horizontal_rule_pattern.match(line.text)
                    or self._list_item_pattern.match(line.text)
                    or self._image_line_pattern.match(line.text.strip())
                    or self._is_table_start(lines, i)
                ):
                    break
            for region in ctx.regions:
                if line.start <= region.range.start <= line.end and region.kind != "frontmatter":
                    open_until = max(open_until, region.range.end)
            i += 1
        return i - start

    def _read_block(
        self, region: Region, lines: Sequence[LineView], ctx: _ReadContext
    ) -> Node:
        """Build the node of a block region from the lines that it covers."""
        if region.kind == "heading":
            return self._read_heading(region, ctx)
        if region.kind == "quotation":
            return self._read_quotation(region, lines, ctx)
        text = _strip_line_ending(content_view(ctx.source, region).text)
        if region.kind == "indented-code":
            return CodeBlock(language=None, content=text)
        info = str(region.attributes.get("info") or "").strip()
        language = info.split()[0] if info else None
        indent = region.range.start - lines[0].start
        if indent:
            text = "\n".join(_remove_indent(line, indent) for line in text.split("\n"))
        if ctx.settings.code_blocks.is_raw_tex(language):
            return RawBlock(format="tex", text=text)
        return CodeBlock(language=language, content=text)

    def _read_heading(self, region: Region, ctx: _ReadContext) -> Section:
        """Build a heading, whose level the reader takes relative to the anchor."""
        assert region.content is not None
        view = LineView(region.content.start, ctx.source[region.content.start : region.content.end])
        level = int(region.attributes["level"])  # type: ignore[arg-type]
        text = view.text.strip()
        return Section(
            level=ctx.settings.headings.relative_level(level),
            title=ctx.read_inline([view.strip()]),
            text=text,
            identifier=ctx.inline.heading_identifier(text),
        )

    def _read_quotation(
        self, region: Region, lines: Sequence[LineView], ctx: _ReadContext
    ) -> Node:
        """Build a callout or a quotation from its lines, without their markers."""
        inner = []
        for line in lines:
            prefix = self._quote_prefix.match(line.text)
            inner.append(line.narrow(prefix.end()) if prefix else line)
        callout_type = region.attributes.get("callout")
        if callout_type is None:
            return BlockQuote(children=self._parse_lines(inner, ctx))
        header = self._callout_header.match(inner[0].text)
        title = None
        if header is not None:
            title_view = inner[0].narrow(header.start("title")).strip()
            title = ctx.read_inline([title_view]) if title_view.text else None
        return Callout(
            callout_type=str(callout_type),
            title=title,
            children=self._parse_lines(inner[1:], ctx),
        )

    def _parse_image_line(self, line: LineView, line_idx: int) -> Image:
        """Read an HTML image tag that fills a line."""
        match = self._image_line_pattern.match(line.text.strip())
        if not match:
            raise InvalidImageError(line_idx + 1, line.text)
        return Image(source_path=match.group("path"), width_px=int(match.group("width")))

    # --- Lists -------------------------------------------------

    def _parse_list(
        self, lines: Sequence[LineView], start_idx: int, ctx: _ReadContext
    ) -> tuple[List, int]:
        """Read the items of a list that starts at a line."""
        match = self._list_item_pattern.match(lines[start_idx].text)
        if not match:
            raise InvalidListError(start_idx + 1, lines[start_idx].text)
        base_indent = _indent_width(match.group("indent"))
        ordered = match.group("marker").endswith(".")
        list_node = List(ordered=ordered)

        i = start_idx
        while i < len(lines):
            line = lines[i]
            if line.is_blank():
                i += 1
                continue
            item_match = self._list_item_pattern.match(line.text)
            if not item_match or self._horizontal_rule_pattern.match(line.text):
                break
            if _indent_width(item_match.group("indent")) != base_indent:
                break
            if item_match.group("marker").endswith(".") != ordered:
                break
            item, consumed = self._parse_list_item(lines, i, item_match, ctx)
            list_node.items.append(item)
            i += consumed
        return list_node, i - start_idx

    def _parse_list_item(
        self,
        lines: Sequence[LineView],
        start_idx: int,
        match: re.Match[str],
        ctx: _ReadContext,
    ) -> tuple[ListItem, int]:
        """Read a list item and its continuation lines, without its marker and indentation."""
        base_indent = _indent_width(match.group("indent"))
        content_indent = match.start("content")
        item_lines: list[LineView] = []
        first = lines[start_idx].narrow(content_indent)
        # Trailing spaces of the first line of an item carry no meaning, as before.
        first = LineView(first.start, first.text.rstrip())
        if not first.is_blank():
            item_lines.append(first)

        i = start_idx + 1
        while i < len(lines):
            line = lines[i]
            if line.is_blank():
                item_lines.append(LineView(line.start, ""))
                i += 1
                continue
            next_match = self._list_item_pattern.match(line.text)
            if next_match and _indent_width(next_match.group("indent")) <= base_indent:
                break
            if _indent_width(line.text) <= base_indent:
                break
            if len(line.text) <= content_indent:
                item_lines.append(line.narrow(line.indent))
            else:
                item_lines.append(line.narrow(min(content_indent, line.indent)))
            i += 1
        children = self._parse_lines(item_lines, ctx) if item_lines else []
        return ListItem(content=children), i - start_idx

    # --- Tables ------------------------------------------------

    def _is_table_start(self, lines: Sequence[LineView], idx: int) -> bool:
        """Whether a table, a header row and a separator row, starts at a line."""
        if idx + 1 >= len(lines):
            return False
        return (
            self._table_row_pattern.match(lines[idx].text.strip()) is not None
            and self._table_separator_pattern.match(lines[idx + 1].text.strip()) is not None
        )

    def _parse_table(
        self, lines: Sequence[LineView], start_idx: int, ctx: _ReadContext
    ) -> tuple[Table, int]:
        """Read a Markdown table that starts at a line.

        The header cells are read as written. A body cell may end with its spans, such as
        ``{col=2}``; a cell that spans several columns replaces the cells that follow it.
        """
        header = [
            TableCell(children=ctx.read_inline([cell]))
            for cell in self._row_cells(lines[start_idx], ctx)
        ]
        alignments = self._parse_alignments(lines[start_idx + 1].text.strip())

        rows: list[list[TableCell]] = []
        i = start_idx + 2
        while i < len(lines):
            if not self._table_row_pattern.match(lines[i].text.strip()):
                break
            rows.append(self._parse_body_cells(self._row_cells(lines[i], ctx), ctx))
            i += 1
        return Table(alignments=alignments, header=header, rows=rows), i - start_idx

    def _row_cells(self, line: LineView, ctx: _ReadContext) -> list[LineView]:
        """Split a table row at its pipes, outside the inline regions and the escapes."""
        row = line.strip()
        inside = row.narrow(1)
        inside = LineView(inside.start, inside.text[:-1]) if inside.text.endswith("|") else inside
        covered = [
            region.range
            for region in ctx.regions
            if region.kind != "frontmatter"
            and inside.start <= region.range.start < inside.end
        ]
        cells: list[LineView] = []
        cell_start = 0
        index = 0
        while index < len(inside.text):
            offset = inside.start + index
            char = inside.text[index]
            if char == "\\":
                index += 2
                continue
            if char == "|" and not any(span.start <= offset < span.end for span in covered):
                cells.append(LineView(inside.start + cell_start, inside.text[cell_start:index]))
                cell_start = index + 1
            index += 1
        cells.append(LineView(inside.start + cell_start, inside.text[cell_start:]))
        return [cell.strip() for cell in cells]

    def _parse_body_cells(self, cells: list[LineView], ctx: _ReadContext) -> list[TableCell]:
        """Read the cells of a body row with their spans."""
        body: list[TableCell] = []
        idx = 0
        while idx < len(cells):
            content, col_span, row_span = _parse_cell_span(cells[idx])
            body.append(
                TableCell(children=ctx.read_inline([content]), col_span=col_span, row_span=row_span)
            )
            idx += col_span if col_span > 1 else 1
        return body

    def _parse_alignments(self, separator_line: str) -> list[str]:
        """Read the alignment of each column from the separator row."""
        alignments: list[str] = []
        for cell in (cell.strip() for cell in separator_line.strip("|").split("|")):
            if cell.startswith(":") and cell.endswith(":"):
                alignments.append("c")
            elif cell.endswith(":"):
                alignments.append("r")
            else:
                alignments.append("l")
        return alignments


def _read_lead_in(children: list[Inline], qualifiers: Sequence[str]) -> list[Inline]:
    """Read strong emphasis that opens a paragraph as the lead-in of the paragraph.

    A final period of the label, inside or after the emphasis, belongs to the lead-in, as do
    the spaces after it and a qualifier in parentheses that one of the patterns matches.

    Examples
    --------
    >>> _read_lead_in([Strong([Text("Method.")]), Text(" We measure.")], [])
    [LeadIn(children=[Text(text='Method', literal=False)], qualifier=None, qualifier_text=None), Text(text='We measure.', literal=False)]
    """
    if not children or not isinstance(children[0], Strong):
        return children
    label = list(children[0].children)
    if label and isinstance(label[-1], Text) and label[-1].text.endswith("."):
        trimmed = label[-1].text[:-1]
        label[-1:] = [Text(trimmed)] if trimmed else []
    if not label:
        return children
    rest = list(children[1:])
    qualifier = qualifier_text = None
    if rest and isinstance(rest[0], Text):
        text = rest[0].text
        match = _LEAD_IN_QUALIFIED.match(text)
        selected = match and _qualifier(match.group("text"), qualifiers)
        if match and selected is not None:
            qualifier, qualifier_text = selected, match.group("text")
        else:
            match = _LEAD_IN_END.match(text)
        remainder = text[match.end() :] if match else text
        rest[0:1] = [Text(remainder)] if remainder else []
    return [LeadIn(children=label, qualifier=qualifier, qualifier_text=qualifier_text), *rest]


_LEAD_IN_END = re.compile(r"\s*\.?\s*")
_LEAD_IN_QUALIFIED = re.compile(r"\s*\.?\s*\((?P<text>[^()]*)\)\s*\.?\s*")


def _qualifier(text: str, patterns: Sequence[str]) -> str | None:
    """Return the qualifier that the first matching pattern selects in a text, or ``None``."""
    for pattern in patterns:
        match = re.fullmatch(pattern, text)
        if match:
            return (match.group(1) if match.re.groups else None) or match.group(0)
    return None


def _lines_until(lines: Sequence[LineView], start: int, end: int) -> int:
    """Count the lines from a line whose first character lies before a source offset."""
    count = 0
    while start + count < len(lines) and lines[start + count].start <= end:
        count += 1
    return max(count, 1)


def _formula_text(source: str, region: Region) -> str:
    """Return the TeX of a display formula, without its gaps and the line breaks at its ends."""
    text = content_view(source, region).text
    if "\n" in text:
        return _strip_line_ending(text.lstrip("\r").removeprefix("\n")).rstrip(" \t")
    return text.strip()


def _strip_line_ending(text: str) -> str:
    """Remove one line ending from the end of a text."""
    for ending in ("\r\n", "\n", "\r"):
        if text.endswith(ending):
            return text[: -len(ending)]
    return text


def _remove_indent(line: str, width: int) -> str:
    """Remove up to ``width`` leading spaces, as CommonMark does for an indented fence."""
    removed = 0
    while removed < width and removed < len(line) and line[removed] == " ":
        removed += 1
    return line[removed:]


def _indent_width(text: str) -> int:
    """Measure the leading indentation of a text, a tab counting for its tab width."""
    width = 0
    for char in text:
        if char == " ":
            width += 1
        elif char == "\t":
            width += TAB_WIDTH
        else:
            break
    return width


def _parse_cell_span(cell: LineView) -> tuple[LineView, int, int]:
    """Read the spans that end a table cell, such as ``{col=2, row=3}``.

    Returns
    -------
    tuple[LineView, int, int]
        View of the cell without its spans, then its numbers of columns and of rows.

    Examples
    --------
    >>> _parse_cell_span(LineView(0, "Total {col=2}"))
    (LineView(start=0, text='Total'), 2, 1)
    """
    match = re.search(r"\{([^{}]+)\}\s*$", cell.text)
    col_span = 1
    row_span = 1
    if match:
        for entry in match.group(1).split(","):
            entry = entry.strip()
            if "=" not in entry:
                continue
            key, value = [part.strip() for part in entry.split("=", 1)]
            if key == "col":
                col_span = int(value)
            if key == "row":
                row_span = int(value)
        cell = LineView(cell.start, cell.text[: match.start()].rstrip())
    return cell, col_span, row_span


def _extract_footnotes(source: str) -> tuple[str, dict[str, str]]:
    """Separate the definitions of the footnotes from the rest of a source.

    A definition is a line ``[^key]: text`` with its indented continuation lines.

    Returns
    -------
    tuple[str, dict[str, str]]
        Source without the definitions, then the text of each footnote by its key.

    Examples
    --------
    >>> _extract_footnotes("a[^n]\\n[^n]: note\\n")
    ('a[^n]', {'n': 'note'})
    """
    lines = source.splitlines()
    footnotes: dict[str, str] = {}
    output_lines: list[str] = []
    i = 0
    while i < len(lines):
        line = lines[i]
        if line.startswith("[^") and "]: " in line:
            key, rest = line.split("]: ", 1)
            content_lines = [rest.rstrip()]
            i += 1
            while i < len(lines):
                next_line = lines[i]
                if next_line.startswith("[^") and "]: " in next_line:
                    break
                if next_line.strip() == "":
                    content_lines.append("")
                    i += 1
                    continue
                if next_line.startswith("    ") or next_line.startswith("\t"):
                    content_lines.append(next_line.strip())
                    i += 1
                    continue
                break
            footnotes[key[2:]] = "\n".join(content_lines).strip()
            continue
        output_lines.append(line)
        i += 1
    if not footnotes:
        return source, footnotes
    return "\n".join(output_lines), footnotes
