"""Markdown writer of the document model, in the dialect of Obsidian.

:class:`MarkdownWriter` writes each node in the syntax that the Markdown reader reads back into
the same node, so that a document read, written and read again yields the same regions. Text
that the reader took from a source stays as written; only literal text, such as an escaped
character, is escaped. Each link keeps its syntax: a Markdown link stays a Markdown link, and a
wikilink stays a wikilink.
"""

from __future__ import annotations

import re
from typing import Sequence

from .markdown_config import MarkdownConfig
from .nodes import (
    BlockQuote,
    Callout,
    Citation,
    Code,
    CodeBlock,
    CrossReference,
    Document,
    Emphasis,
    Footnote,
    HorizontalRule,
    Image,
    Inline,
    LeadIn,
    LineBreak,
    Link,
    List,
    ListItem,
    MarkedSpan,
    Math,
    MathBlock,
    Node,
    NodeVisitor,
    Paragraph,
    Quoted,
    RawBlock,
    RawInline,
    Section,
    Strong,
    Table,
    TableCell,
    Text,
    WikiLink,
)

_PUNCTUATION = re.compile(r"([!-/:-@\[-`{-~])")
_ALIGNMENT_ROWS = {"l": "---", "c": ":---:", "r": "---:"}


class MarkdownWriter(NodeVisitor[str]):
    """Write Obsidian Markdown from the nodes of the document model.

    Parameters
    ----------
    config : MarkdownConfig, optional
        Settings of the Markdown writer, the block ``write.markdown`` of a specification.

    Examples
    --------
    >>> from metaplasmos.conversion import MarkdownParser
    >>> MarkdownWriter().visit_document(MarkdownParser().parse("# Title\\n\\nSome **bold** text."))
    '# Title\\n\\nSome **bold** text.\\n'
    """

    def __init__(self, config: MarkdownConfig | None = None) -> None:
        self._config = config or MarkdownConfig()
        self._footnotes: list[Footnote] = []
        self._in_table = False

    # --- Blocks ------------------------------------------------

    def visit_document(self, node: Document) -> str:
        """Write a document: its front matter, its blocks, then its footnote definitions."""
        self._footnotes = []
        parts: list[str] = []
        if node.front_matter is not None:
            parts.append(f"---\n{node.front_matter}---")
        children = list(node.children)
        if node.dropped_heading is not None:
            children.insert(0, node.dropped_heading)
        body = self._join_blocks(children)
        if body:
            parts.append(body)
        definitions = self._definitions()
        if definitions:
            parts.append(definitions)
        return "\n\n".join(parts) + "\n" if parts else ""

    def _join_blocks(self, children: Sequence[Node]) -> str:
        """Join blocks with blank lines, except around a display formula that a paragraph holds.

        A formula written without a blank line before or after it stays inside the flow of its
        paragraph, as in the source.
        """
        output = ""
        previous: Node | None = None
        for child in children:
            text = child.accept(self)
            if not text.strip():
                continue
            if previous is None:
                output = text
            else:
                separator = "\n\n"
                if isinstance(child, MathBlock) and not child.paragraph_break_before:
                    separator = "\n"
                if isinstance(previous, MathBlock) and not previous.paragraph_break_after:
                    separator = "\n"
                output += separator + text
            previous = child
        return output

    def _definitions(self) -> str:
        """Write the definitions of the footnotes met in the document, in their order."""
        lines: list[str] = []
        for index, footnote in enumerate(self._footnotes, start=1):
            key = footnote.key or str(index)
            content = self.render_inlines(footnote.children).replace("\n", "\n    ")
            lines.append(f"[^{key}]: {content}")
        return "\n".join(lines)

    def render_inlines(self, nodes: Sequence[Inline]) -> str:
        """Write a sequence of inline nodes."""
        return "".join(node.accept(self) for node in nodes)

    def visit_section(self, node: Section) -> str:
        """Write a heading as a run of ``#``."""
        marks = "#" * self._config.headings.source_level(node.level)
        title = self.render_inlines(node.title)
        return f"{marks} {title}" if title else marks

    def visit_paragraph(self, node: Paragraph) -> str:
        """Write a paragraph."""
        return self.render_inlines(node.children)

    def visit_list(self, node: List) -> str:
        """Write the items of a list, one after the other."""
        items = []
        for index, item in enumerate(node.items, start=1):
            marker = f"{index}. " if node.ordered else "- "
            items.append(_prefix_lines(self.visit_list_item(item), marker, " " * len(marker)))
        return "\n".join(items)

    def visit_list_item(self, node: ListItem) -> str:
        """Write the blocks of a list item, separated by blank lines."""
        return self._join_blocks(node.content)

    def visit_code_block(self, node: CodeBlock) -> str:
        """Write a fenced code block, with a fence longer than any backtick run inside it."""
        fence = _fence(node.content)
        return f"{fence}{node.language or ''}\n{node.content}\n{fence}"

    def visit_raw_block(self, node: RawBlock) -> str:
        """Write a raw TeX block as a code block of the raw TeX language; drop other formats."""
        if node.format != "tex":
            return ""
        fence = _fence(node.text)
        return f"{fence}{self._config.code_blocks.raw_tex_language}\n{node.text}\n{fence}"

    def visit_horizontal_rule(self, node: HorizontalRule) -> str:
        """Write a horizontal rule as ``***``, which no reader takes for front matter."""
        return "***"

    def visit_math_block(self, node: MathBlock) -> str:
        """Write a display formula between ``$$`` lines, with its label after the closing one."""
        label = f" {{#{node.label}}}" if node.label else ""
        return f"$$\n{node.content}\n$${label}"

    def visit_callout(self, node: Callout) -> str:
        """Write a callout as a quotation that opens with its type and title."""
        title = self.render_inlines(node.title) if node.title else ""
        header = f"[!{node.callout_type}]" + (f" {title}" if title else "")
        body = self._join_blocks(node.children)
        text = header + ("\n" + body if body else "")
        return _prefix_lines(text, "> ", "> ")

    def visit_block_quote(self, node: BlockQuote) -> str:
        """Write a quotation, each of its lines after a ``>`` marker."""
        return _prefix_lines(self._join_blocks(node.children), "> ", "> ")

    def visit_image(self, node: Image) -> str:
        """Write an image as the HTML tag that the reader reads."""
        return f'<img src="{node.source_path}.svg" width="{node.width_px}">'

    def visit_table(self, node: Table) -> str:
        """Write a table; a cell spanning columns is followed by the empty cells it covers."""
        rows = [self._row(node.header)]
        rows.append("| " + " | ".join(_ALIGNMENT_ROWS.get(a, "---") for a in node.alignments) + " |")
        rows.extend(self._row(row, spans=True) for row in node.rows)
        return "\n".join(rows)

    def _row(self, cells: Sequence[TableCell], spans: bool = False) -> str:
        """Write one row of a table."""
        written: list[str] = []
        for cell in cells:
            self._in_table = True
            text = self.render_inlines(cell.children)
            self._in_table = False
            if spans:
                marks = []
                if cell.col_span > 1:
                    marks.append(f"col={cell.col_span}")
                if cell.row_span > 1:
                    marks.append(f"row={cell.row_span}")
                if marks:
                    text += "{" + ", ".join(marks) + "}"
            written.append(text)
            if spans:
                written.extend("" for _ in range(cell.col_span - 1))
        return "| " + " | ".join(written) + " |"

    # --- Inline content ----------------------------------------

    def visit_text(self, node: Text) -> str:
        """Write text as the source wrote it, or escape its punctuation when it is literal."""
        text = _PUNCTUATION.sub(r"\\\1", node.text) if node.literal else node.text
        # A pipe of a table cell would end the cell; a code span keeps its pipes whole.
        if self._in_table and not node.literal:
            text = text.replace("|", "\\|")
        return text

    def visit_raw_inline(self, node: RawInline) -> str:
        """Write raw TeX as is, since prose written for LaTeX holds it; drop other formats."""
        return node.text if node.format == "tex" else ""

    def visit_code(self, node: Code) -> str:
        """Write a code span between backtick runs longer than any run inside it."""
        run = "`" * (_longest_run(node.text, "`") + 1)
        padding = " " if node.text.startswith("`") or node.text.endswith("`") else ""
        return f"{run}{padding}{node.text}{padding}{run}"

    def visit_math(self, node: Math) -> str:
        """Write an equation between ``$``, or between ``$$`` for a display equation."""
        delimiter = "$$" if node.display else "$"
        return f"{delimiter}{node.content}{delimiter}"

    def visit_line_break(self, node: LineBreak) -> str:
        """Write a line break as the HTML tag that the reader reads."""
        return "<br>"

    def visit_strong(self, node: Strong) -> str:
        """Write strong emphasis."""
        return f"**{self.render_inlines(node.children)}**"

    def visit_emphasis(self, node: Emphasis) -> str:
        """Write emphasis."""
        return f"*{self.render_inlines(node.children)}*"

    def visit_marked_span(self, node: MarkedSpan) -> str:
        """Write a marked span between the markers of its name; without one, its content."""
        marker = self._config.inline.marked_spans.get(node.name)
        text = self.render_inlines(node.children)
        return f"{marker}{text}{marker}" if marker else text

    def visit_link(self, node: Link) -> str:
        """Write a Markdown link, an autolink, or an embed, in the form of the source."""
        prefix = "!" if node.embed else ""
        if node.form == "auto":
            return f"<{node.url}>"
        url = f"<{node.url}>" if re.search(r"[\s()<>]", node.url) else node.url
        text = node.url if node.form == "url" else self.render_inlines(node.children)
        return f"{prefix}[{text}]({url})"

    def visit_citation(self, node: Citation) -> str:
        """Write a citation group, each key with its locator, separated by semicolons."""
        if node.bare:
            return "[" + ", ".join(entry.key for entry in node.entries) + "]"
        entries = [
            f"@{entry.key}" + (f", {entry.locator}" if entry.locator is not None else "")
            for entry in node.entries
        ]
        return "[" + "; ".join(entries) + "]"

    def visit_cross_reference(self, node: CrossReference) -> str:
        """Write a cross-reference to a full label."""
        return f"@{node.label}"

    def visit_footnote(self, node: Footnote) -> str:
        """Write the reference of a footnote; its definition follows the blocks."""
        self._footnotes.append(node)
        return f"[^{node.key or len(self._footnotes)}]"

    def visit_wiki_link(self, node: WikiLink) -> str:
        """Write a wikilink, with its alias after ``|``."""
        prefix = "!" if node.embed else ""
        alias = f"|{node.alias}" if node.alias is not None else ""
        return f"{prefix}[[{node.target}{alias}]]"


    def visit_quoted(self, node: Quoted) -> str:
        """Write a quotation between straight double quotes."""
        return f'"{self.render_inlines(node.children)}"'

    def visit_lead_in(self, node: LeadIn) -> str:
        """Write a lead-in as strong emphasis ending with a period, then its qualifier."""
        qualifier = f" ({node.qualifier_text})" if node.qualifier_text is not None else ""
        return f"**{self.render_inlines(node.children)}.**{qualifier} "


def _prefix_lines(text: str, first: str, rest: str) -> str:
    """Prefix the first line of a text with one string and every other line with another.

    A blank line takes the prefix without its trailing spaces.
    """
    lines = text.split("\n")
    prefixed = [first + lines[0]]
    prefixed.extend((rest + line) if line else rest.rstrip() for line in lines[1:])
    return "\n".join(prefixed)


def _longest_run(text: str, char: str) -> int:
    """Return the length of the longest run of a character in a text."""
    runs = re.findall(f"{re.escape(char)}+", text)
    return max((len(run) for run in runs), default=0)


def _fence(content: str) -> str:
    """Return a backtick fence longer than any backtick run of a content, of at least three."""
    return "`" * max(3, _longest_run(content, "`") + 1)
