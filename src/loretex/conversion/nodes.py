"""Nodes of the document model, and the visitor that traverses them.

The model holds two kinds of nodes. Block nodes, such as :class:`Paragraph` and :class:`Table`,
structure the document. Inline nodes, such as :class:`Text` and :class:`Link`, structure the
content of a block. Readers build the model; writers traverse it with a :class:`NodeVisitor`,
whose type parameter is the type that each visit returns.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Generic, Literal, TypeVar, Union

T = TypeVar("T")

# === Base ======================================================


class Node(ABC):
    """Abstract base of all nodes, which a visitor traverses through :meth:`accept`."""

    @abstractmethod
    def accept(self, visitor: NodeVisitor[T]) -> T:
        """Dispatch the node to the visit method of its class.

        Parameters
        ----------
        visitor : NodeVisitor[T]
            Visitor that implements one method per node class.

        Returns
        -------
        T
            Value returned by the visit method, such as LaTeX for a LaTeX writer.
        """


# === Inline nodes ==============================================


@dataclass
class Text(Node):
    """Literal text, which a writer escapes for its output format.

    Parameters
    ----------
    text : str
        Characters of the text.
    literal : bool
        Whether the source escapes the characters, as ``\\_`` does, so that a writer escapes
        every special character of its format. Prose written for LaTeX may hold raw commands, so
        a writer escapes only a few characters of the other texts.
    """

    text: str
    literal: bool = False

    def accept(self, visitor: NodeVisitor[T]) -> T:
        return visitor.visit_text(self)


@dataclass
class RawInline(Node):
    """Content written directly in an output format, which a writer of that format keeps.

    Parameters
    ----------
    format : str
        Output format of the content, such as ``"tex"`` for a TeX command.
    text : str
        Content as written.
    """

    format: str
    text: str

    def accept(self, visitor: NodeVisitor[T]) -> T:
        return visitor.visit_raw_inline(self)


@dataclass
class Code(Node):
    """Inline code, whose text no rule reads."""

    text: str

    def accept(self, visitor: NodeVisitor[T]) -> T:
        return visitor.visit_code(self)


@dataclass
class Math(Node):
    """Equation inside a paragraph, whose content is TeX mathematics.

    Parameters
    ----------
    content : str
        TeX between the delimiters.
    display : bool
        Whether the source writes the equation with the display delimiter ``$$``.
    """

    content: str
    display: bool = False

    def accept(self, visitor: NodeVisitor[T]) -> T:
        return visitor.visit_math(self)


@dataclass
class LineBreak(Node):
    """Forced line break inside a block."""

    def accept(self, visitor: NodeVisitor[T]) -> T:
        return visitor.visit_line_break(self)


@dataclass
class Strong(Node):
    """Strong emphasis, written ``**text**``."""

    children: list[Inline] = field(default_factory=list)

    def accept(self, visitor: NodeVisitor[T]) -> T:
        return visitor.visit_strong(self)


@dataclass
class Emphasis(Node):
    """Emphasis, written ``*text*`` or ``_text_``."""

    children: list[Inline] = field(default_factory=list)

    def accept(self, visitor: NodeVisitor[T]) -> T:
        return visitor.visit_emphasis(self)


@dataclass
class MarkedSpan(Node):
    """Content enclosed by a pair of configured markers, such as ``==text==``.

    Parameters
    ----------
    name : str
        Name that the reader settings give to the marker, such as ``highlight``; a writer
        selects the rendering of the span by it.
    children : list[Inline]
        Content between the markers.
    """

    name: str
    children: list[Inline] = field(default_factory=list)

    def accept(self, visitor: NodeVisitor[T]) -> T:
        return visitor.visit_marked_span(self)


LinkForm = Literal["text", "url", "auto"]
"""Form of a link: a text that differs from the URL, a text equal to the URL, or ``<url>``."""


@dataclass
class Link(Node):
    """Link to a URL, or to a heading of the document when the URL starts with ``#``.

    Parameters
    ----------
    url : str
        Target of the link, as written.
    children : list[Inline]
        Link text; empty for the forms ``"url"`` and ``"auto"``, whose text is the URL.
    form : LinkForm
        Form in which the source writes the link.
    identifier : str | None
        Identifier of the heading that a link to ``#heading`` targets, derived by the reader;
        ``None`` for a link to a URL.
    embed : bool
        Whether the source embeds the target, as ``![text](url)`` does.
    """

    url: str
    children: list[Inline] = field(default_factory=list)
    form: LinkForm = "text"
    identifier: str | None = None
    embed: bool = False

    def accept(self, visitor: NodeVisitor[T]) -> T:
        return visitor.visit_link(self)


@dataclass
class Quoted(Node):
    """Quotation inside a paragraph, written between straight double quotes."""

    children: list[Inline] = field(default_factory=list)

    def accept(self, visitor: NodeVisitor[T]) -> T:
        return visitor.visit_quoted(self)


@dataclass
class LeadIn(Node):
    """Label that opens a paragraph, such as ``Method`` in ``**Method.** We measure``.

    Parameters
    ----------
    children : list[Inline]
        Content of the label, without its final period.
    qualifier : str | None
        Qualifier written in parentheses after the label, as its pattern selects it.
    qualifier_text : str | None
        Whole text between the parentheses, as written.
    """

    children: list[Inline] = field(default_factory=list)
    qualifier: str | None = None
    qualifier_text: str | None = None

    def accept(self, visitor: NodeVisitor[T]) -> T:
        return visitor.visit_lead_in(self)


@dataclass(frozen=True)
class CitationEntry:
    """One cited key, with its locator, such as ``p. 12``, if any."""

    key: str
    locator: str | None = None


@dataclass
class Citation(Node):
    """Group of citations written in one pair of brackets, such as ``[@doe2020; @roe2021]``.

    Parameters
    ----------
    entries : list[CitationEntry]
        Cited keys in order.
    bare : bool
        Whether the source writes the keys without ``@``, separated by commas, as
        ``[doe2020, roe2021]``.
    """

    entries: list[CitationEntry] = field(default_factory=list)
    bare: bool = False

    def accept(self, visitor: NodeVisitor[T]) -> T:
        return visitor.visit_citation(self)


@dataclass
class CrossReference(Node):
    """Reference to a label of the document, written ``@label`` with a configured prefix."""

    label: str

    def accept(self, visitor: NodeVisitor[T]) -> T:
        return visitor.visit_cross_reference(self)


@dataclass
class Footnote(Node):
    """Footnote placed at its reference, with the content of its definition.

    Parameters
    ----------
    children : list[Inline]
        Content of the definition.
    key : str
        Key of the footnote in the source, such as ``n`` in ``[^n]``; empty when no source names
        it.
    """

    children: list[Inline] = field(default_factory=list)
    key: str = ""

    def accept(self, visitor: NodeVisitor[T]) -> T:
        return visitor.visit_footnote(self)


@dataclass
class WikiLink(Node):
    """Wiki link, written ``[[target]]`` or ``[[target|alias]]``.

    Parameters
    ----------
    target : str
        Target as written.
    alias : str | None
        Text written after ``|``, if any.
    identifier : str
        Identifier derived from the target by the reader.
    embed : bool
        Whether the source embeds the target, as ``![[target]]`` does.
    """

    target: str
    alias: str | None = None
    identifier: str = ""
    embed: bool = False

    def accept(self, visitor: NodeVisitor[T]) -> T:
        return visitor.visit_wiki_link(self)


# === Block nodes ===============================================


@dataclass
class Document(Node):
    """Root node, which holds the blocks of the document in order.

    Parameters
    ----------
    children : list[Node]
        Blocks of the body.
    title : list[Inline] | None
        Content of the first heading of the source, which titles the document whether the
        heading stays in the body or not; ``None`` for a source without a heading.
    front_matter : str | None
        YAML that opens the source, when the reader sets it apart from the body.
    dropped_heading : Section | None
        First heading, when the reader removes it from the body; a writer of the source
        format writes it back before the body.
    """

    children: list[Node] = field(default_factory=list)
    title: list[Inline] | None = None
    front_matter: str | None = None
    dropped_heading: Section | None = None

    def accept(self, visitor: NodeVisitor[T]) -> T:
        return visitor.visit_document(self)


@dataclass
class Section(Node):
    """Heading of a section.

    Parameters
    ----------
    level : int
        Level of the heading relative to the anchor of the reader, from 1 for the top section.
    title : list[Inline]
        Content of the heading.
    text : str
        Heading as written in the source, by which a writer selects the environment that
        replaces the heading.
    identifier : str
        Identifier derived from the heading text by the reader, from which a writer derives
        the label of the heading.
    """

    level: int
    title: list[Inline] = field(default_factory=list)
    text: str = ""
    identifier: str = ""

    def accept(self, visitor: NodeVisitor[T]) -> T:
        return visitor.visit_section(self)


@dataclass
class Paragraph(Node):
    """Paragraph, which holds inline content."""

    children: list[Inline] = field(default_factory=list)

    def accept(self, visitor: NodeVisitor[T]) -> T:
        return visitor.visit_paragraph(self)


@dataclass
class List(Node):
    """Ordered or unordered list."""

    ordered: bool
    items: list[ListItem] = field(default_factory=list)

    def accept(self, visitor: NodeVisitor[T]) -> T:
        return visitor.visit_list(self)


@dataclass
class ListItem(Node):
    """Item of a list, which holds blocks."""

    content: list[Node] = field(default_factory=list)

    def accept(self, visitor: NodeVisitor[T]) -> T:
        return visitor.visit_list_item(self)


@dataclass
class CodeBlock(Node):
    """Fenced code block."""

    language: str | None
    content: str

    def accept(self, visitor: NodeVisitor[T]) -> T:
        return visitor.visit_code_block(self)


@dataclass
class BlockQuote(Node):
    """Quotation that is not a callout, which holds blocks."""

    children: list[Node] = field(default_factory=list)

    def accept(self, visitor: NodeVisitor[T]) -> T:
        return visitor.visit_block_quote(self)


@dataclass
class RawBlock(Node):
    """Block written directly in an output format, which a writer of that format keeps.

    Parameters
    ----------
    format : str
        Output format of the content, such as ``"tex"``.
    text : str
        Content as written.
    """

    format: str
    text: str

    def accept(self, visitor: NodeVisitor[T]) -> T:
        return visitor.visit_raw_block(self)


@dataclass
class HorizontalRule(Node):
    """Horizontal rule."""

    def accept(self, visitor: NodeVisitor[T]) -> T:
        return visitor.visit_horizontal_rule(self)


@dataclass
class MathBlock(Node):
    """Display equation, with its label and the paragraph boundaries around it."""

    content: str
    label: str | None = None
    paragraph_break_before: bool = True
    paragraph_break_after: bool = True

    def accept(self, visitor: NodeVisitor[T]) -> T:
        return visitor.visit_math_block(self)


@dataclass
class Callout(Node):
    """Callout block with an optional title."""

    callout_type: str
    title: list[Inline] | None
    children: list[Node] = field(default_factory=list)

    def accept(self, visitor: NodeVisitor[T]) -> T:
        return visitor.visit_callout(self)


@dataclass
class Image(Node):
    """Image written as an HTML tag, as a block or inside a paragraph."""

    source_path: str
    width_px: int

    def accept(self, visitor: NodeVisitor[T]) -> T:
        return visitor.visit_image(self)


@dataclass
class TableCell:
    """Cell of a table, with the numbers of columns and of rows that it spans."""

    children: list[Inline] = field(default_factory=list)
    col_span: int = 1
    row_span: int = 1


@dataclass
class Table(Node):
    """Table with a header row and body rows."""

    alignments: list[str]
    header: list[TableCell]
    rows: list[list[TableCell]]

    def accept(self, visitor: NodeVisitor[T]) -> T:
        return visitor.visit_table(self)


Inline = Union[
    Text,
    RawInline,
    Code,
    Math,
    LineBreak,
    Strong,
    Emphasis,
    MarkedSpan,
    Link,
    Citation,
    CrossReference,
    Footnote,
    WikiLink,
    Image,
    Quoted,
    LeadIn,
]
"""Node admitted in the content of a block."""


# === Visitor ===================================================


class NodeVisitor(ABC, Generic[T]):
    """Visitor with one method per node class, each returning a value of type ``T``."""

    @abstractmethod
    def visit_document(self, node: Document) -> T:
        """Visit a document."""

    @abstractmethod
    def visit_section(self, node: Section) -> T:
        """Visit a heading."""

    @abstractmethod
    def visit_paragraph(self, node: Paragraph) -> T:
        """Visit a paragraph."""

    @abstractmethod
    def visit_list(self, node: List) -> T:
        """Visit a list."""

    @abstractmethod
    def visit_list_item(self, node: ListItem) -> T:
        """Visit a list item."""

    @abstractmethod
    def visit_code_block(self, node: CodeBlock) -> T:
        """Visit a code block."""

    @abstractmethod
    def visit_block_quote(self, node: BlockQuote) -> T:
        """Visit a quotation."""

    @abstractmethod
    def visit_raw_block(self, node: RawBlock) -> T:
        """Visit a raw block."""

    @abstractmethod
    def visit_horizontal_rule(self, node: HorizontalRule) -> T:
        """Visit a horizontal rule."""

    @abstractmethod
    def visit_math_block(self, node: MathBlock) -> T:
        """Visit a display equation."""

    @abstractmethod
    def visit_callout(self, node: Callout) -> T:
        """Visit a callout."""

    @abstractmethod
    def visit_image(self, node: Image) -> T:
        """Visit an image."""

    @abstractmethod
    def visit_table(self, node: Table) -> T:
        """Visit a table."""

    @abstractmethod
    def visit_text(self, node: Text) -> T:
        """Visit literal text."""

    @abstractmethod
    def visit_raw_inline(self, node: RawInline) -> T:
        """Visit raw content of an output format."""

    @abstractmethod
    def visit_code(self, node: Code) -> T:
        """Visit inline code."""

    @abstractmethod
    def visit_math(self, node: Math) -> T:
        """Visit an inline equation."""

    @abstractmethod
    def visit_line_break(self, node: LineBreak) -> T:
        """Visit a line break."""

    @abstractmethod
    def visit_strong(self, node: Strong) -> T:
        """Visit strong emphasis."""

    @abstractmethod
    def visit_emphasis(self, node: Emphasis) -> T:
        """Visit emphasis."""

    @abstractmethod
    def visit_marked_span(self, node: MarkedSpan) -> T:
        """Visit a marked span."""

    @abstractmethod
    def visit_link(self, node: Link) -> T:
        """Visit a link."""

    @abstractmethod
    def visit_citation(self, node: Citation) -> T:
        """Visit a citation group."""

    @abstractmethod
    def visit_cross_reference(self, node: CrossReference) -> T:
        """Visit a cross-reference."""

    @abstractmethod
    def visit_footnote(self, node: Footnote) -> T:
        """Visit a footnote."""

    @abstractmethod
    def visit_wiki_link(self, node: WikiLink) -> T:
        """Visit a wiki link."""

    @abstractmethod
    def visit_quoted(self, node: Quoted) -> T:
        """Visit a quotation inside a paragraph."""

    @abstractmethod
    def visit_lead_in(self, node: LeadIn) -> T:
        """Visit the lead-in of a paragraph."""
