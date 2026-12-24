"""LaTeX writer of the document model."""

from __future__ import annotations

from typing import Sequence

from .constants import DEFAULT_LITERAL_ESCAPE_MAP
from .latex_config import HeadingEnvironment, LaTeXConfig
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
    Text,
    WikiLink,
)


class LaTeXGenerator(NodeVisitor[str]):
    """Write LaTeX from the nodes of the document model.

    Literal text is escaped with the map ``inline.text_escape_map``, then its typographic
    characters are normalized with ``inline.character_normalization``. Raw TeX is normalized
    and never escaped, so that a command written in the source keeps working.

    Parameters
    ----------
    config : LaTeXConfig, optional
        Settings of the LaTeX writer, the block ``write.latex`` of a specification.
    """

    def __init__(self, config: LaTeXConfig | None = None) -> None:
        self._config = config or LaTeXConfig()

    # --- Blocks ------------------------------------------------

    def visit_document(self, node: Document) -> str:
        """Write the full document."""
        blocks: list[tuple[str, Node | None]] = []
        active_environment: HeadingEnvironment | None = None

        for child in node.children:
            # A heading or a raw TeX block ends the environment of the heading before it.
            closes_environment = isinstance(child, (Section, RawBlock))
            if active_environment and closes_environment:
                blocks.append((active_environment.end(), None))
                active_environment = None

            if isinstance(child, Section):
                environment = self._config.headings.resolve_environment(child.text)
                if environment:
                    blocks.append((environment.begin(self.render_inlines(child.title)), None))
                    active_environment = environment
                    continue

            block = child.accept(self)
            if block.strip() != "":
                blocks.append((block, child))

        if active_environment:
            blocks.append((active_environment.end(), None))
        return self._join_blocks(blocks)

    @staticmethod
    def _join_blocks(
        blocks: Sequence[tuple[str, Node | None]],
        default_separator: str = "\n\n",
    ) -> str:
        """Join written blocks while preserving the paragraph boundaries of display equations."""
        if not blocks:
            return ""

        output = blocks[0][0]
        for (_, previous_node), (text, current_node) in zip(blocks, blocks[1:]):
            paragraph_boundary: bool | None = None
            if isinstance(current_node, MathBlock):
                paragraph_boundary = current_node.paragraph_break_before
            if isinstance(previous_node, MathBlock):
                previous_boundary = previous_node.paragraph_break_after
                paragraph_boundary = (
                    previous_boundary
                    if paragraph_boundary is None
                    else paragraph_boundary or previous_boundary
                )
            if paragraph_boundary is True:
                separator = "\n\n"
            elif paragraph_boundary is False:
                separator = "\n"
            else:
                separator = default_separator
            output += separator + text
        return output

    def _render_blocks(self, children: list[Node]) -> list[tuple[str, Node]]:
        """Write child blocks while retaining the nodes that govern their boundaries."""
        blocks: list[tuple[str, Node]] = []
        for child in children:
            block = child.accept(self)
            if block.strip() != "":
                blocks.append((block, child))
        return blocks

    def render_inlines(self, nodes: Sequence[Inline]) -> str:
        """Write a sequence of inline nodes, such as the title of a heading."""
        return "".join(node.accept(self) for node in nodes)

    def visit_section(self, node: Section) -> str:
        """Write a heading as a sectioning command, with its label when configured."""
        command = self._config.headings.resolve_command(node.level)
        section = f"\\{command}{{{self.render_inlines(node.title)}}}"
        if self._config.labels.auto_label_headings:
            label = self._config.labels.label(node.identifier)
            label_cmd = self._config.labels.label_template.format(label=label)
            return f"{section}\n{label_cmd}"
        return section

    def visit_paragraph(self, node: Paragraph) -> str:
        """Write a paragraph."""
        return self.render_inlines(node.children)

    def visit_list(self, node: List) -> str:
        """Write a list as its configured environment."""
        env = (
            self._config.lists.ordered_environment
            if node.ordered
            else self._config.lists.unordered_environment
        )
        items = [item.accept(self) for item in node.items]
        body = "\n".join(items)
        return f"\\begin{{{env}}}\n{body}\n\\end{{{env}}}"

    def visit_list_item(self, node: ListItem) -> str:
        """Write a list item as ``\\item``."""
        blocks = self._render_blocks(node.content)
        if not blocks:
            return "\\item"

        body = self._join_blocks(blocks, default_separator="\n")
        if isinstance(blocks[0][1], Paragraph):
            return f"\\item {body}"
        return f"\\item\n{body}"

    def visit_block_quote(self, node: BlockQuote) -> str:
        """Write a quotation in its configured environment."""
        body = self._join_blocks(self._render_blocks(node.children))
        environment = self._config.quotations.environment
        return f"\\begin{{{environment}}}\n{body}\n\\end{{{environment}}}"

    def visit_raw_block(self, node: RawBlock) -> str:
        """Write a raw TeX block as is; drop a block of another format."""
        return node.text if node.format == "tex" else ""

    def visit_code_block(self, node: CodeBlock) -> str:
        """Write a code block in its configured environment."""
        begin = self._config.code_blocks.begin(node.language)
        end = self._config.code_blocks.end()
        return f"{begin}\n{node.content}\n{end}"

    def visit_horizontal_rule(self, node: HorizontalRule) -> str:
        """Write a horizontal rule."""
        return self._config.horizontal_rule.render()

    def visit_math_block(self, node: MathBlock) -> str:
        """Write a display equation."""
        return self._config.math.format_block(node.content, node.label)

    def visit_callout(self, node: Callout) -> str:
        """Write a callout as the environment of its type."""
        body = self._join_blocks(self._render_blocks(node.children))
        environment = self._config.callouts.resolve_environment(node.callout_type)
        title = self.render_inlines(node.title) if node.title else None
        if title and self._config.callouts.title_template is not None:
            title_suffix = self._config.callouts.title_template.format(title=title)
            begin = f"\\begin{{{environment}}}{title_suffix}"
        else:
            begin = f"\\begin{{{environment}}}"
        return f"{begin}\n{body}\n\\end{{{environment}}}"

    def visit_image(self, node: Image) -> str:
        """Write an image with the configured graphics block."""
        return self._config.images.format_block(node.source_path, node.width_px)

    def visit_table(self, node: Table) -> str:
        """Write a table in its configured environment."""
        col_spec = "".join(node.alignments)
        header_cells = " & ".join(self.render_inlines(cell.children) for cell in node.header)
        body_lines = []
        for row in node.rows:
            rendered_cells = []
            for cell in row:
                latex = self.render_inlines(cell.children)
                if cell.row_span > 1:
                    command = self._ensure_command(self._config.tables.multirow_command)
                    latex = f"{command}{{{cell.row_span}}}{{*}}{{{latex}}}"
                if cell.col_span > 1:
                    align = self._config.tables.multicolumn_align
                    latex = f"\\multicolumn{{{cell.col_span}}}{{{align}}}{{{latex}}}"
                rendered_cells.append(latex)
            cells = " & ".join(rendered_cells)
            body_lines.append(f"{cells} \\\\")

        environment = self._config.tables.environment
        if self._config.tables.include_hlines:
            return (
                f"\\begin{{{environment}}}{{{col_spec}}}\n"
                f"\\hline\n"
                f"{header_cells} \\\\\n"
                f"\\hline\n" + "\n".join(body_lines) + "\n"
                "\\hline\n"
                f"\\end{{{environment}}}"
            )

        return (
            f"\\begin{{{environment}}}{{{col_spec}}}\n"
            f"{header_cells} \\\\\n" + "\n".join(body_lines) + "\n"
            f"\\end{{{environment}}}"
        )

    # --- Inline content ----------------------------------------

    def visit_text(self, node: Text) -> str:
        """Write literal text, escaped and then normalized.

        Text that the source escapes, such as ``\\_``, is escaped with every special character
        of LaTeX; other text only with ``inline.text_escape_map``.
        """
        escape_map = (
            DEFAULT_LITERAL_ESCAPE_MAP if node.literal else self._config.inline.text_escape_map
        )
        escaped = "".join(escape_map.get(char, char) for char in node.text)
        return self._normalize_characters(escaped)

    def visit_raw_inline(self, node: RawInline) -> str:
        """Write raw TeX as is, apart from its typographic characters; drop other formats."""
        if node.format != "tex":
            return ""
        return self._normalize_characters(node.text)

    def visit_code(self, node: Code) -> str:
        """Write inline code with the configured command, escaped with the code map."""
        command = self._ensure_command(self._config.inline.code_command)
        escape_map = self._config.inline.texttt_escape_map
        escaped = "".join(escape_map.get(char, char) for char in node.text)
        return f"{command}{{{escaped}}}"

    def visit_math(self, node: Math) -> str:
        """Write an inline equation in the template, or a display equation as a display block.

        An inline template without a placeholder precedes the equation.
        """
        if node.display:
            return self._config.math.format_block(node.content)
        template = self._config.inline.inline_math_template
        if "{content}" in template:
            return template.format(content=node.content)
        if "{text}" in template:
            return template.format(text=node.content)
        return f"{template}{node.content}"

    def visit_line_break(self, node: LineBreak) -> str:
        """Write a line break with the configured command, followed by a space."""
        return f"{self._ensure_command(self._config.inline.line_break_command)} "

    def visit_strong(self, node: Strong) -> str:
        """Write strong emphasis with the configured command."""
        command = self._ensure_command(self._config.inline.bold_command)
        return f"{command}{{{self.render_inlines(node.children)}}}"

    def visit_emphasis(self, node: Emphasis) -> str:
        """Write emphasis with the configured command."""
        command = self._ensure_command(self._config.inline.italic_command)
        return f"{command}{{{self.render_inlines(node.children)}}}"

    def visit_marked_span(self, node: MarkedSpan) -> str:
        """Write a marked span in the template of its marker, or as a command argument."""
        text = self.render_inlines(node.children)
        template = self._config.inline.marked_spans.get(node.name)
        if template is None:
            return text
        if "{text}" in template or "{content}" in template:
            return template.format(text=text, content=text)
        return f"{self._ensure_command(template)}{{{text}}}"

    def visit_link(self, node: Link) -> str:
        """Write a link; a URL that starts with ``#`` refers to a heading of the document.

        An embed keeps the ``!`` that the source writes before the link, as before the reader
        recognized embeds.
        """
        prefix = "!" if node.embed else ""
        return prefix + self._link_body(node)

    def _link_body(self, node: Link) -> str:
        """Write a link without its embed sign."""
        links = self._config.links
        if node.identifier is not None:
            return links.format_internal(self._config.labels.label(node.identifier))
        if node.form == "auto":
            return links.format_autolink(node.url)
        if node.form == "url":
            return links.format_url_only(node.url)
        return links.format_external(node.url, self.render_inlines(node.children))

    def visit_citation(self, node: Citation) -> str:
        """Write a citation group.

        A group without any locator is written as one command. Otherwise each key has its own
        command, and the commands are joined by the configured separator.
        """
        citations = self._config.citations
        if all(entry.locator is None for entry in node.entries):
            return citations.format_citation([entry.key for entry in node.entries])
        rendered = [
            (
                citations.format_citation_with_locator([entry.key], entry.locator)
                if entry.locator
                else citations.format_citation([entry.key])
            )
            for entry in node.entries
        ]
        return citations.multi_cite_separator.join(rendered)

    def visit_cross_reference(self, node: CrossReference) -> str:
        """Write a cross-reference to a full label."""
        return self._config.cross_references.format(node.label)

    def visit_footnote(self, node: Footnote) -> str:
        """Write a footnote at its reference."""
        return self._config.footnotes.format_footnote(self.render_inlines(node.children))

    def visit_wiki_link(self, node: WikiLink) -> str:
        """Write a wiki link to the label derived from its target."""
        wiki_links = self._config.wiki_links
        prefix = "!" if node.embed else ""
        if node.alias is not None:
            return prefix + wiki_links.format_alias(node.identifier, node.alias)
        return prefix + wiki_links.format_link(node.identifier)

    def visit_quoted(self, node: Quoted) -> str:
        """Write a quotation with the configured template."""
        text = self.render_inlines(node.children)
        return self._config.inline.quotation_template.format(text=text)

    def visit_lead_in(self, node: LeadIn) -> str:
        """Write the lead-in of a paragraph with its template, qualified or not."""
        label = self.render_inlines(node.children)
        paragraphs = self._config.paragraphs
        if node.qualifier is not None:
            return paragraphs.qualified_lead_in_template.format(
                label=label, qualifier=node.qualifier
            )
        return paragraphs.lead_in_template.format(label=label)

    # --- Helpers -----------------------------------------------

    def _normalize_characters(self, text: str) -> str:
        """Replace the typographic characters of a text with their configured LaTeX forms."""
        for source, target in self._config.inline.character_normalization:
            text = text.replace(source, target)
        return text

    @staticmethod
    def _ensure_command(command: str) -> str:
        """Return a LaTeX command with its leading backslash."""
        command = command.strip()
        if command.startswith("\\"):
            return command
        return f"\\{command}"
