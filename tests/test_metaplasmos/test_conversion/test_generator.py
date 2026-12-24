"""Unit tests for LaTeX generator."""

from __future__ import annotations

from metaplasmos.conversion import ConversionConfig, InlineParser, LaTeXGenerator
from metaplasmos.conversion import (
    Callout,
    CodeBlock,
    Document,
    Image,
    Inline,
    List,
    ListItem,
    Paragraph,
    Section,
    Table,
    TableCell,
    Text,
)


def md(text: str) -> list[Inline]:
    """Read inline Markdown with the default settings."""
    return InlineParser().parse(text)


def row(cells: list[str]) -> list[TableCell]:
    """Read the texts of a table row as cells that span one column and one row."""
    return [TableCell(children=md(cell)) for cell in cells]


def convert_inline(text: str) -> str:
    """Read inline Markdown and write it as LaTeX, with the default settings."""
    config = ConversionConfig()
    return LaTeXGenerator(config.latex).render_inlines(InlineParser(config.read).parse(text))


class TestInlineRendering:
    """Tests for the reading and the writing of inline Markdown."""

    def test_bold_conversion(self) -> None:
        """Convert **bold** to \\textbf."""
        # Arrange

        # Act
        result = convert_inline("This is **bold** text")

        # Assert
        assert r"\textbf{bold}" in result

    def test_italic_star_conversion(self) -> None:
        """Convert *italic* to \\textit."""
        # Arrange

        # Act
        result = convert_inline("This is *italic* text")

        # Assert
        assert r"\textit{italic}" in result

    def test_italic_underscore_conversion(self) -> None:
        """Convert _italic_ to \\textit."""
        # Arrange

        # Act
        result = convert_inline("This is _italic_ text")

        # Assert
        assert r"\textit{italic}" in result

    def test_inline_code_conversion(self) -> None:
        """Convert `code` to \\texttt."""
        # Arrange

        # Act
        result = convert_inline("Use `print()` function")

        # Assert
        assert r"\texttt{print()}" in result

    def test_inline_code_escapes_backslash(self) -> None:
        """Escape backslash in inline code."""
        # Arrange

        # Act
        result = convert_inline(r"`\n`")

        # Assert
        assert r"\texttt{\textbackslash{}n}" in result

    def test_inline_code_escapes_braces(self) -> None:
        """Escape braces in inline code."""
        # Arrange

        # Act
        result = convert_inline("`{}`")

        # Assert
        assert r"\texttt{\{\}}" in result

    def test_inline_code_escapes_percent(self) -> None:
        """Escape percent in inline code."""
        # Arrange

        # Act
        result = convert_inline("`100%`")

        # Assert
        assert r"\texttt{100\%}" in result

    def test_inline_code_escapes_hash(self) -> None:
        """Escape hash in inline code."""
        # Arrange

        # Act
        result = convert_inline("`#comment`")

        # Assert
        assert r"\texttt{\#comment}" in result

    def test_inline_code_escapes_dollar(self) -> None:
        """Escape dollar in inline code."""
        # Arrange

        # Act
        result = convert_inline("`$var`")

        # Assert
        assert r"\texttt{\$var}" in result

    def test_inline_code_escapes_ampersand(self) -> None:
        """Escape ampersand in inline code."""
        # Arrange

        # Act
        result = convert_inline("`a & b`")

        # Assert
        assert r"\texttt{a \& b}" in result

    def test_inline_code_escapes_underscore(self) -> None:
        """Escape underscore in inline code."""
        # Arrange

        # Act
        result = convert_inline("`var_name`")

        # Assert
        assert r"\texttt{var\_name}" in result

    def test_inline_code_escapes_tilde(self) -> None:
        """Escape tilde in inline code."""
        # Arrange

        # Act
        result = convert_inline("`~home`")

        # Assert
        assert r"\texttt{\textasciitilde{}home}" in result

    def test_inline_code_escapes_caret(self) -> None:
        """Escape caret in inline code."""
        # Arrange

        # Act
        result = convert_inline("`a^b`")

        # Assert
        assert r"\texttt{a\textasciicircum{}b}" in result

    def test_formatting_preserved_in_inline_code(self) -> None:
        """Bold markers inside inline code are not converted."""
        # Arrange

        # Act
        result = convert_inline("`**not bold**`")

        # Assert
        assert r"\texttt{**not bold**}" in result
        assert r"\textbf" not in result

    def test_character_normalization_curly_quote(self) -> None:
        """Normalize curly quote to straight apostrophe."""
        # Arrange

        # Act
        result = convert_inline("it\u2019s fine")

        # Assert
        assert "it's fine" in result

    def test_character_normalization_leq(self) -> None:
        """Normalize ≤ to \\leq."""
        # Arrange

        # Act
        result = convert_inline("x ≤ 5")

        # Assert
        assert r"x \leq 5" in result

    def test_character_normalization_geq(self) -> None:
        """Normalize ≥ to \\geq."""
        # Arrange

        # Act
        result = convert_inline("x ≥ 5")

        # Assert
        assert r"x \geq 5" in result

    def test_character_normalization_oe(self) -> None:
        """Normalize œ to oe."""
        # Arrange

        # Act
        result = convert_inline("cœur")

        # Assert
        assert "coeur" in result

    def test_character_normalization_endash(self) -> None:
        """Normalize en-dash to hyphen."""
        # Arrange

        # Act
        result = convert_inline("2020–2021")

        # Assert
        assert "2020-2021" in result


class TestLaTeXGenerator:
    """Tests for LaTeXGenerator class."""

    def test_visit_document_empty(self) -> None:
        """Empty document produces empty output."""
        # Arrange
        generator = LaTeXGenerator()
        doc = Document(children=[])

        # Act
        result = generator.visit_document(doc)

        # Assert
        assert result == ""

    def test_visit_document_with_children(self) -> None:
        """Document with children joins with double newlines."""
        # Arrange
        generator = LaTeXGenerator()
        doc = Document(
            children=[
                Section(level=1, title=md("Title"), text="Title"),
                Paragraph(md("Hello")),
            ]
        )

        # Act
        result = generator.visit_document(doc)

        # Assert
        assert r"\section{Title}" in result
        assert "Hello" in result
        assert "\n\n" in result

    def test_visit_section_level_1(self) -> None:
        """Level 1 heading produces section command."""
        # Arrange
        generator = LaTeXGenerator()
        section = Section(level=1, title=md("Introduction"), text="Introduction")

        # Act
        result = generator.visit_section(section)

        # Assert
        assert result == r"\section{Introduction}"

    def test_visit_section_level_2(self) -> None:
        """Level 2 heading produces subsection command."""
        # Arrange
        generator = LaTeXGenerator()
        section = Section(level=2, title=md("Details"), text="Details")

        # Act
        result = generator.visit_section(section)

        # Assert
        assert result == r"\subsection{Details}"

    def test_visit_section_level_3(self) -> None:
        """Level 3 heading produces subsubsection command."""
        # Arrange
        generator = LaTeXGenerator()
        section = Section(level=3, title=md("Minor"), text="Minor")

        # Act
        result = generator.visit_section(section)

        # Assert
        assert result == r"\subsubsection{Minor}"

    def test_visit_section_level_4(self) -> None:
        """Level 4 heading produces paragraph command."""
        # Arrange
        generator = LaTeXGenerator()
        section = Section(level=4, title=md("Point"), text="Point")

        # Act
        result = generator.visit_section(section)

        # Assert
        assert result == r"\paragraph{Point}"

    def test_visit_section_level_5_fallback(self) -> None:
        """Level 5+ heading falls back to paragraph command."""
        # Arrange
        generator = LaTeXGenerator()
        section = Section(level=5, title=md("Deep"), text="Deep")

        # Act
        result = generator.visit_section(section)

        # Assert
        assert result == r"\paragraph{Deep}"

    def test_visit_paragraph(self) -> None:
        """Paragraph content is processed for inline formatting."""
        # Arrange
        generator = LaTeXGenerator()
        para = Paragraph(md("Text with **bold**"))

        # Act
        result = generator.visit_paragraph(para)

        # Assert
        assert r"\textbf{bold}" in result

    def test_visit_list_unordered(self) -> None:
        """Unordered list produces itemize environment."""
        # Arrange
        generator = LaTeXGenerator()
        lst = List(
            ordered=False,
            items=[
                ListItem(content=[Paragraph(md("Item 1"))]),
                ListItem(content=[Paragraph(md("Item 2"))]),
            ],
        )

        # Act
        result = generator.visit_list(lst)

        # Assert
        assert r"\begin{itemize}" in result
        assert r"\item Item 1" in result
        assert r"\item Item 2" in result
        assert r"\end{itemize}" in result

    def test_visit_list_ordered(self) -> None:
        """Ordered list produces enumerate environment."""
        # Arrange
        generator = LaTeXGenerator()
        lst = List(
            ordered=True,
            items=[
                ListItem(content=[Paragraph(md("Step 1"))]),
            ],
        )

        # Act
        result = generator.visit_list(lst)

        # Assert
        assert r"\begin{enumerate}" in result
        assert r"\item Step 1" in result
        assert r"\end{enumerate}" in result

    def test_visit_list_item_empty(self) -> None:
        """Empty list item produces just \\item."""
        # Arrange
        generator = LaTeXGenerator()
        item = ListItem(content=[])

        # Act
        result = generator.visit_list_item(item)

        # Assert
        assert result == r"\item"

    def test_visit_list_item_with_text(self) -> None:
        """List item with text paragraph."""
        # Arrange
        generator = LaTeXGenerator()
        item = ListItem(content=[Paragraph(md("Content"))])

        # Act
        result = generator.visit_list_item(item)

        # Assert
        assert result == r"\item Content"

    def test_visit_list_item_with_nested_list(self) -> None:
        """List item with nested list."""
        # Arrange
        generator = LaTeXGenerator()
        nested = List(ordered=False, items=[ListItem(content=[Paragraph(md("Nested"))])])
        item = ListItem(content=[nested])

        # Act
        result = generator.visit_list_item(item)

        # Assert
        assert r"\item" in result
        assert r"\begin{itemize}" in result
        assert r"\item Nested" in result

    def test_visit_code_block(self) -> None:
        """Code block produces lstlisting environment."""
        # Arrange
        generator = LaTeXGenerator()
        code = CodeBlock(language="python", content="print('hi')")

        # Act
        result = generator.visit_code_block(code)

        # Assert
        assert r"\begin{lstlisting}" in result
        assert "print('hi')" in result
        assert r"\end{lstlisting}" in result

    def test_visit_callout_with_title(self) -> None:
        """Callout with title includes title in environment."""
        # Arrange
        generator = LaTeXGenerator()
        callout = Callout(
            callout_type="note",
            title=md("Important"),
            children=[Paragraph(md("Content"))],
        )

        # Act
        result = generator.visit_callout(callout)

        # Assert
        assert r"\begin{notebox}[Important]" in result
        assert "Content" in result
        assert r"\end{notebox}" in result

    def test_visit_callout_without_title(self) -> None:
        """Callout without title uses plain environment."""
        # Arrange
        generator = LaTeXGenerator()
        callout = Callout(
            callout_type="warning",
            title=None,
            children=[Paragraph(md("Warning text"))],
        )

        # Act
        result = generator.visit_callout(callout)

        # Assert
        assert r"\begin{warningbox}" in result
        assert "Warning text" in result
        assert r"\end{warningbox}" in result

    def test_visit_image(self) -> None:
        """Image produces centered includegraphics."""
        # Arrange
        generator = LaTeXGenerator()
        image = Image(source_path="figures/test", width_px=300)

        # Act
        result = generator.visit_image(image)

        # Assert
        assert r"\begin{center}" in result
        assert r"\includegraphics[width=300\htmlpx]{../figures-pdfs/figures/test.pdf}" in result
        assert r"\end{center}" in result

    def test_custom_text_rendering(self) -> None:
        """A subclass of the generator can change the writing of literal text."""

        # Arrange
        class UpperGenerator(LaTeXGenerator):
            def visit_text(self, node: Text) -> str:
                return node.text.upper()

        generator = UpperGenerator()
        para = Paragraph(md("hello"))

        # Act
        result = generator.visit_paragraph(para)

        # Assert
        assert result == "HELLO"

    def test_visit_table_basic(self) -> None:
        """Table produces tabular environment with header and rows."""
        # Arrange
        generator = LaTeXGenerator()
        table = Table(
            alignments=["l", "c", "r"],
            header=row(["Name", "Age", "City"]),
            rows=[row(["Alice", "30", "Paris"]), row(["Bob", "25", "Lyon"])],
        )

        # Act
        result = generator.visit_table(table)

        # Assert
        assert r"\begin{tabular}{lcr}" in result
        assert r"\hline" in result
        assert "Name & Age & City" in result
        assert "Alice & 30 & Paris" in result
        assert "Bob & 25 & Lyon" in result
        assert r"\end{tabular}" in result

    def test_visit_table_inline_formatting(self) -> None:
        """Table cells support inline formatting."""
        # Arrange
        generator = LaTeXGenerator()
        table = Table(
            alignments=["l"],
            header=row(["Text"]),
            rows=[row(["**bold**"])],
        )

        # Act
        result = generator.visit_table(table)

        # Assert
        assert r"\textbf{bold}" in result
