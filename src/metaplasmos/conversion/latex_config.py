"""Settings of the LaTeX writer: the block ``write.latex`` of a specification.

Each group of :class:`LaTeXConfig` fixes the LaTeX that the writer produces for one kind of
node, such as the command of a heading level or the template of a citation. The settings that
change how the source is read live in :mod:`metaplasmos.conversion.read_config`.
"""

from __future__ import annotations

from dataclasses import dataclass, field, fields
from pathlib import Path
import re
from typing import Any, Mapping
import warnings

from ._settings import (
    as_str,
    build_group,
    ensure_known_keys,
    ensure_mapping,
    group_to_dict,
)
from .constants import (
    DEFAULT_CALLOUT_ENV_TEMPLATE,
    DEFAULT_CHARACTER_NORMALIZATION,
    DEFAULT_FIGURES_PDF_PATH,
    DEFAULT_IMAGE_BLOCK_TEMPLATE,
    DEFAULT_SECTION_COMMANDS,
    DEFAULT_TEXT_ESCAPE_MAP,
    DEFAULT_TEXTTT_ESCAPE_MAP,
)


def _normalize_link_template(template: str) -> str:
    """Brace the placeholders of a template that writes them with single braces.

    The rendered value then stands in a LaTeX group: `{url}` becomes `{{{url}}}`.
    """
    for name in ("url", "text", "label", "keys"):
        single, braced = f"{{{name}}}", f"{{{{{{{name}}}}}}}"
        if single in template and braced not in template:
            template = template.replace(single, braced)
    return template


@dataclass(frozen=True)
class HeadingEnvironment:
    """LaTeX environment that replaces one heading and encloses the content under it.

    Parameters
    ----------
    environment : str
        Name of the LaTeX environment.
    title_template : str | None
        Template of the argument that passes the heading text to the environment, such as
        ``"[{title}]"`` for an optional argument. ``{title}`` stands for the converted heading.
        ``None`` opens the environment without an argument.

    Examples
    --------
    >>> HeadingEnvironment("summarybox", "[{title}]").begin("Overview")
    '\\\\begin{summarybox}[Overview]'
    >>> HeadingEnvironment("abstract").begin("Abstract")
    '\\\\begin{abstract}'
    """

    environment: str
    title_template: str | None = None

    def begin(self, title: str) -> str:
        """Return the command that opens the environment for a converted heading text."""
        opening = f"\\begin{{{self.environment}}}"
        if self.title_template is None:
            return opening
        return opening + self.title_template.format(title=title)

    def end(self) -> str:
        """Return the command that closes the environment."""
        return f"\\end{{{self.environment}}}"

    def to_value(self) -> str | dict[str, str]:
        """Return the spec value of the environment: its name alone when it takes no title."""
        if self.title_template is None:
            return self.environment
        return {"environment": self.environment, "title_template": self.title_template}


@dataclass(frozen=True)
class HeadingConfig:
    """Sectioning commands of the heading levels, and the environments that replace headings.

    The level of a heading is relative to the anchor of the reader: level 1 is the top section.
    """

    commands: Mapping[int, str] = field(default_factory=lambda: dict(DEFAULT_SECTION_COMMANDS))
    fallback_command: str = "paragraph"
    environments: Mapping[str, HeadingEnvironment] = field(default_factory=dict)

    def resolve_command(self, level: int) -> str:
        """Return the sectioning command of a heading level."""
        return self.commands.get(level, self.fallback_command)

    def resolve_environment(self, title: str) -> HeadingEnvironment | None:
        """Return the environment mapped to a heading text, or ``None`` for a plain heading."""
        return self.environments.get(title)


@dataclass(frozen=True)
class InlineConfig:
    """Commands and templates of inline content, and the escaping of literal text."""

    bold_command: str = "textbf"
    italic_command: str = "textit"
    code_command: str = "texttt"
    line_break_command: str = "newline"
    inline_math_template: str = "${content}$"
    marked_spans: Mapping[str, str] = field(
        default_factory=lambda: {"highlight": r"\textbf{{{text}}}"}
    )
    texttt_escape_map: Mapping[str, str] = field(
        default_factory=lambda: dict(DEFAULT_TEXTTT_ESCAPE_MAP)
    )
    text_escape_map: Mapping[str, str] = field(
        default_factory=lambda: dict(DEFAULT_TEXT_ESCAPE_MAP)
    )
    character_normalization: tuple[tuple[str, str], ...] = DEFAULT_CHARACTER_NORMALIZATION
    quotation_template: str = "``{text}''"


@dataclass(frozen=True)
class ParagraphConfig:
    """Templates of the lead-in that opens a paragraph.

    ``{label}`` stands for the label and ``{qualifier}`` for its qualifier. The defaults keep the
    strong label with its period, so that reading the lead-ins changes no output by itself.
    """

    lead_in_template: str = "\\textbf{{{label}.}} "
    qualified_lead_in_template: str = "\\textbf{{{label}.}} ({qualifier}) "


@dataclass(frozen=True)
class LinkConfig:
    """Templates of Markdown links."""

    external_link_template: str = r"\href{{{url}}}{{{text}}}"
    url_only_template: str = r"\url{{{url}}}"
    autolink_template: str = r"\url{{{url}}}"
    internal_ref_template: str = r"\ref{{{label}}}"

    def format_external(self, url: str, text: str) -> str:
        """Render a link to a URL under a link text."""
        template = _normalize_link_template(self.external_link_template)
        return template.format(url=url, text=text)

    def format_url_only(self, url: str) -> str:
        """Render a link whose text is its URL."""
        template = _normalize_link_template(self.url_only_template)
        return template.format(url=url)

    def format_autolink(self, url: str) -> str:
        """Render a URL written between angle brackets."""
        template = _normalize_link_template(self.autolink_template)
        return template.format(url=url)

    def format_internal(self, label: str) -> str:
        """Render a reference to a label of the document."""
        template = _normalize_link_template(self.internal_ref_template)
        return template.format(label=label)


@dataclass(frozen=True)
class CrossReferenceConfig:
    """Template of a cross-reference to a full label."""

    template: str = r"\ref{{{label}}}"

    def format(self, label: str) -> str:
        """Render one full target label, including its prefix."""
        template = _normalize_link_template(self.template)
        return template.format(label=label)


@dataclass(frozen=True)
class CitationConfig:
    """Templates of citations."""

    cite_template: str = r"\cite{{{keys}}}"
    cite_with_locator_template: str = r"\cite[{locator}]{{{keys}}}"
    separator: str = ","
    multi_cite_separator: str = " "

    def format_citation(self, keys: list[str]) -> str:
        """Render one citation of several keys, joined by the separator."""
        template = _normalize_link_template(self.cite_template)
        return template.format(keys=self.separator.join(keys))

    def format_citation_with_locator(self, keys: list[str], locator: str) -> str:
        """Render one citation of several keys with a locator, such as a page."""
        template = _normalize_link_template(self.cite_with_locator_template)
        return template.format(keys=self.separator.join(keys), locator=locator)


@dataclass(frozen=True)
class FootnoteConfig:
    """Template of a footnote."""

    footnote_template: str = r"\footnote{{{text}}}"

    def format_footnote(self, text: str) -> str:
        """Render the text of a footnote at the place of its reference."""
        template = _normalize_link_template(self.footnote_template)
        return template.format(text=text)


@dataclass(frozen=True)
class ImageConfig:
    """Graphics block of an image, and the check that the included file exists."""

    path_prefix: str = DEFAULT_FIGURES_PDF_PATH
    path_suffix: str = ".pdf"
    width_unit: str = r"\htmlpx"
    include_command: str = r"\includegraphics"
    block_template: str = DEFAULT_IMAGE_BLOCK_TEMPLATE
    base_dir: str | None = None
    validate_paths: bool = False

    def format_block(self, source_path: str, width_px: int) -> str:
        """Render an image, and warn if the paths are validated and the file does not exist.

        Parameters
        ----------
        source_path : str
            Path of the image, without the prefix and the suffix of the configuration.
        width_px : int
            Width of the image, in pixels.

        Returns
        -------
        str
            LaTeX block that includes the image.
        """
        include_command = self.include_command
        if not include_command.startswith("\\"):
            include_command = f"\\{include_command}"
        if self.validate_paths:
            target = Path(self.path_prefix.rstrip("/")) / f"{source_path}{self.path_suffix}"
            if self.base_dir:
                target = Path(self.base_dir) / target
            if not target.exists():
                warnings.warn(f"Image not found: {target}", stacklevel=2)
        return self.block_template.format(
            include_command=include_command,
            width=width_px,
            unit=self.width_unit,
            path_prefix=self.path_prefix.rstrip("/"),
            source=source_path,
            path_suffix=self.path_suffix,
        )


@dataclass(frozen=True)
class ListConfig:
    """Environments of lists."""

    unordered_environment: str = "itemize"
    ordered_environment: str = "enumerate"


@dataclass(frozen=True)
class CodeBlockConfig:
    """Environment of code blocks."""

    environment: str = "lstlisting"
    options_template: str | None = None

    def begin(self, language: str | None) -> str:
        """Open the environment of a code block, with the options that the language fills."""
        if not self.options_template:
            return f"\\begin{{{self.environment}}}"
        options = self.options_template.format(language=language or "")
        if options.strip() == "":
            return f"\\begin{{{self.environment}}}"
        return f"\\begin{{{self.environment}}}[{options}]"

    def end(self) -> str:
        """Close the environment of a code block."""
        return f"\\end{{{self.environment}}}"


@dataclass(frozen=True)
class HorizontalRuleConfig:
    """Command of a horizontal rule."""

    template: str = r"\hrule"

    def render(self) -> str:
        """Return the LaTeX command of a horizontal rule."""
        return self.template


@dataclass(frozen=True)
class CalloutConfig:
    """Environments of callouts, selected by the type of each callout."""

    environment_map: Mapping[str, str] = field(default_factory=dict)
    default_environment_template: str = DEFAULT_CALLOUT_ENV_TEMPLATE
    title_template: str | None = "[{title}]"
    type_normalization: str = "lower"

    def normalize_type(self, callout_type: str) -> str:
        """Change the case of a callout type as the configuration requires."""
        if self.type_normalization == "lower":
            return callout_type.lower()
        if self.type_normalization == "upper":
            return callout_type.upper()
        return callout_type

    def resolve_environment(self, callout_type: str) -> str:
        """Resolve a callout type to its LaTeX environment.

        The map is read with the normalized type, then with the type as written. A type absent
        from the map takes the default template.
        """
        normalized = self.normalize_type(callout_type)
        if normalized in self.environment_map:
            return self.environment_map[normalized]
        if callout_type in self.environment_map:
            return self.environment_map[callout_type]
        return self.default_environment_template.format(type=normalized)


@dataclass(frozen=True)
class QuotationConfig:
    """Environment of a quotation that is not a callout."""

    environment: str = "quote"


@dataclass(frozen=True)
class TableConfig:
    """Environment and spanning commands of tables."""

    environment: str = "tabular"
    include_hlines: bool = True
    multicolumn_align: str = "c"
    multirow_command: str = "multirow"


@dataclass(frozen=True)
class MathConfig:
    """Writing of display equations."""

    block_style: str = "dollars"
    label_template: str = r"\label{{{label}}}"

    def format_block(self, content: str, label: str | None = None) -> str:
        """Render a display equation, in a numbered environment if it has a label."""
        if label is not None:
            rendered_label = self.label_template.format(label=label)
            return f"\\begin{{equation}}{rendered_label}\n{content}\n\\end{{equation}}"
        if self.block_style == "brackets":
            return f"\\[{content}\\]"
        return f"$${content}$$"


@dataclass(frozen=True)
class LabelConfig:
    """Labels written after headings.

    The label of a heading is ``label_prefix`` followed by the identifier that the reader
    derives from the heading; the prefix carries its own separator, such as ``sec-``.
    """

    auto_label_headings: bool = False
    label_template: str = r"\label{{{label}}}"
    label_prefix: str = ""

    def label(self, identifier: str) -> str:
        """Return the label of an identifier."""
        return f"{self.label_prefix}{identifier}"


@dataclass(frozen=True)
class WikiLinkConfig:
    """Templates of wiki links, which receive the identifier of the target."""

    link_template: str = r"\ref{{{label}}}"
    alias_template: str = r"\ref{{{label}}}"

    def format_link(self, label: str) -> str:
        """Render a wiki link without an alias."""
        return _normalize_link_template(self.link_template).format(label=label)

    def format_alias(self, label: str, _alias: str) -> str:
        """Render a wiki link with an alias, which the template does not receive."""
        return _normalize_link_template(self.alias_template).format(label=label)


@dataclass(frozen=True)
class Substitution:
    """Regular-expression substitution applied to the LaTeX of a document."""

    pattern: str
    replacement: str


@dataclass(frozen=True)
class LaTeXConfig:
    """Settings of the LaTeX writer, one group per kind of node, and the final substitutions."""

    headings: HeadingConfig = field(default_factory=HeadingConfig)
    inline: InlineConfig = field(default_factory=InlineConfig)
    paragraphs: ParagraphConfig = field(default_factory=ParagraphConfig)
    links: LinkConfig = field(default_factory=LinkConfig)
    cross_references: CrossReferenceConfig = field(default_factory=CrossReferenceConfig)
    citations: CitationConfig = field(default_factory=CitationConfig)
    footnotes: FootnoteConfig = field(default_factory=FootnoteConfig)
    images: ImageConfig = field(default_factory=ImageConfig)
    lists: ListConfig = field(default_factory=ListConfig)
    code_blocks: CodeBlockConfig = field(default_factory=CodeBlockConfig)
    horizontal_rule: HorizontalRuleConfig = field(default_factory=HorizontalRuleConfig)
    callouts: CalloutConfig = field(default_factory=CalloutConfig)
    quotations: QuotationConfig = field(default_factory=QuotationConfig)
    tables: TableConfig = field(default_factory=TableConfig)
    math: MathConfig = field(default_factory=MathConfig)
    labels: LabelConfig = field(default_factory=LabelConfig)
    wiki_links: WikiLinkConfig = field(default_factory=WikiLinkConfig)
    substitutions: tuple[Substitution, ...] = ()

    @classmethod
    def from_dict(cls, data: Mapping[str, Any] | None, context: str = "write.latex") -> LaTeXConfig:
        """Read the block ``write.latex``, where an absent key keeps its default.

        Raises
        ------
        ValueError
            If the block holds an unknown key or an invalid substitution pattern.
        TypeError
            If a value has the wrong type.
        """
        data = ensure_mapping(data, context)
        group_types = {item.name: item for item in fields(cls)}
        ensure_known_keys(data, allowed=set(group_types), context=context)
        coercers: dict[str, dict[str, Any]] = {
            "headings": {"commands": _as_commands, "environments": _as_environments},
            "inline": {"character_normalization": _as_pairs},
        }
        groups: dict[str, Any] = {}
        for name, value in data.items():
            if name == "substitutions":
                groups[name] = _as_substitutions(value, f"{context}.substitutions")
                continue
            group_cls = _GROUP_CLASSES[name]
            groups[name] = build_group(group_cls, value, f"{context}.{name}", coercers.get(name))
        return cls(**groups)

    def to_dict(self) -> dict[str, Any]:
        """Write the settings as the plain values of the block ``write.latex``."""
        return group_to_dict(self)


_GROUP_CLASSES: dict[str, type] = {
    "headings": HeadingConfig,
    "inline": InlineConfig,
    "paragraphs": ParagraphConfig,
    "links": LinkConfig,
    "cross_references": CrossReferenceConfig,
    "citations": CitationConfig,
    "footnotes": FootnoteConfig,
    "images": ImageConfig,
    "lists": ListConfig,
    "code_blocks": CodeBlockConfig,
    "horizontal_rule": HorizontalRuleConfig,
    "callouts": CalloutConfig,
    "quotations": QuotationConfig,
    "tables": TableConfig,
    "math": MathConfig,
    "labels": LabelConfig,
    "wiki_links": WikiLinkConfig,
}


def _as_commands(value: Any, context: str) -> dict[int, str]:
    """Read the sectioning commands by heading level."""
    mapping = ensure_mapping(value, context)
    return {int(level): as_str(command, f"{context}.{level}") for level, command in mapping.items()}


def _as_environments(value: Any, context: str) -> dict[str, HeadingEnvironment]:
    """Read the environments mapped to heading texts.

    Each value is either the name of an environment, which opens without an argument, or a
    mapping with the key ``environment`` and the optional key ``title_template``.
    """
    environments: dict[str, HeadingEnvironment] = {}
    for title, entry in ensure_mapping(value, context).items():
        entry_context = f"{context}[{title!r}]"
        if isinstance(entry, str):
            environments[str(title)] = HeadingEnvironment(entry)
            continue
        if not isinstance(entry, Mapping):
            raise TypeError(f"Expected a string or a mapping for {entry_context}")
        ensure_known_keys(
            entry, allowed={item.name for item in fields(HeadingEnvironment)}, context=entry_context
        )
        if not isinstance(entry.get("environment"), str) or not entry["environment"]:
            raise ValueError(f"{entry_context} requires a nonempty 'environment'")
        template = entry.get("title_template")
        if template is not None and not isinstance(template, str):
            raise TypeError(f"Expected a string or null for {entry_context}.title_template")
        environments[str(title)] = HeadingEnvironment(entry["environment"], template)
    return environments


def _as_pairs(value: Any, context: str) -> tuple[tuple[str, str], ...]:
    """Read the pairs ``[source, replacement]`` of the character normalization."""
    if not isinstance(value, (list, tuple)):
        raise TypeError(f"{context} must be a list of pairs")
    pairs = []
    for index, pair in enumerate(value):
        if not isinstance(pair, (list, tuple)) or len(pair) != 2:
            raise TypeError(f"{context}[{index}] must be a pair of strings")
        pairs.append((as_str(pair[0], context), as_str(pair[1], context)))
    return tuple(pairs)


def _as_substitutions(value: Any, context: str) -> tuple[Substitution, ...]:
    """Read the ordered substitutions, and reject a malformed entry or an invalid pattern."""
    if not value:
        return ()
    if not isinstance(value, (list, tuple)):
        raise ValueError(f"{context} must be a list.")
    substitutions = []
    for index, entry in enumerate(value, start=1):
        if not isinstance(entry, Mapping):
            raise ValueError(f"{context} entry {index} must be a mapping.")
        ensure_known_keys(
            entry, allowed={"pattern", "replacement"}, context=f"{context} entry {index}"
        )
        pattern, replacement = entry.get("pattern"), entry.get("replacement")
        if not isinstance(pattern, str) or not isinstance(replacement, str):
            raise ValueError(f"{context} entry {index} needs string pattern and replacement.")
        try:
            re.compile(pattern)
        except re.error as error:
            raise ValueError(f"{context} entry {index} has an invalid pattern: {error}") from error
        substitutions.append(Substitution(pattern=pattern, replacement=replacement))
    return tuple(substitutions)
