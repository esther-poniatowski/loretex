"""Settings of the Markdown reader: the block ``read`` of a specification.

Each group of :class:`ReadConfig` changes how the reader builds the document model from the
source, whatever the writer that receives the model. The settings that fix the output of the
LaTeX writer live in :mod:`loretex.conversion.latex_config`.
"""

from __future__ import annotations

from dataclasses import dataclass, field, fields
from typing import Any, Mapping

from ._settings import build_group, ensure_known_keys, ensure_mapping, group_to_dict


@dataclass(frozen=True)
class ParsingConfig:
    """Treatment of the source before the blocks are read."""

    strip_yaml_front_matter: bool = False


@dataclass(frozen=True)
class ReadHeadingConfig:
    """Projection of the headings of one source into the model of one chapter.

    Parameters
    ----------
    anchor_level : int
        Level of the source heading that becomes level 1 of the model; a heading above it
        also becomes level 1.
    drop_first_heading : bool
        Whether the first heading leaves the body. The first heading stays the title of the
        document in both cases.
    """

    anchor_level: int = 1
    drop_first_heading: bool = False

    def relative_level(self, source_level: int) -> int:
        """Return the level of a heading relative to the anchor, from 1."""
        return max(source_level - self.anchor_level + 1, 1)


@dataclass(frozen=True)
class ReadInlineConfig:
    """Markers of the marked spans, by the name under which a writer renders each span."""

    marked_spans: Mapping[str, str] = field(default_factory=lambda: {"highlight": "=="})


@dataclass(frozen=True)
class ReadCrossReferenceConfig:
    """Prefixes of the labels that a cross-reference ``@prefix:name`` may target."""

    prefixes: tuple[str, ...] = ()


@dataclass(frozen=True)
class ReadCodeBlockConfig:
    """Languages whose fenced code blocks hold raw TeX instead of code."""

    raw_tex_languages: tuple[str, ...] = ()

    def is_raw_tex(self, language: str | None) -> bool:
        """Return whether the code block of a language holds raw TeX, ignoring case."""
        if language is None:
            return False
        return language.casefold() in {value.casefold() for value in self.raw_tex_languages}


@dataclass(frozen=True)
class ReadLabelConfig:
    """Separator of the identifiers derived from heading texts and internal link targets."""

    label_separator: str = "-"


@dataclass(frozen=True)
class ReadWikiLinkConfig:
    """Separator of the identifiers derived from the targets of wiki links."""

    label_separator: str = "-"


@dataclass(frozen=True)
class ReadConfig:
    """Settings of the Markdown reader."""

    parsing: ParsingConfig = field(default_factory=ParsingConfig)
    headings: ReadHeadingConfig = field(default_factory=ReadHeadingConfig)
    inline: ReadInlineConfig = field(default_factory=ReadInlineConfig)
    cross_references: ReadCrossReferenceConfig = field(default_factory=ReadCrossReferenceConfig)
    code_blocks: ReadCodeBlockConfig = field(default_factory=ReadCodeBlockConfig)
    labels: ReadLabelConfig = field(default_factory=ReadLabelConfig)
    wiki_links: ReadWikiLinkConfig = field(default_factory=ReadWikiLinkConfig)

    @classmethod
    def from_dict(cls, data: Mapping[str, Any] | None, context: str = "read") -> ReadConfig:
        """Read the block ``read``, where an absent key keeps its default.

        Raises
        ------
        ValueError
            If the block holds an unknown key, or if two marked spans share a marker.
        TypeError
            If a value has the wrong type.
        """
        data = ensure_mapping(data, context)
        group_types = {item.name: item for item in fields(cls)}
        ensure_known_keys(data, allowed=set(group_types), context=context)
        groups: dict[str, Any] = {
            name: build_group(_GROUP_CLASSES[name], value, f"{context}.{name}")
            for name, value in data.items()
        }
        config = cls(**groups)
        markers = list(config.inline.marked_spans.values())
        if len(set(markers)) != len(markers) or "" in markers:
            raise ValueError(f"{context}.inline.marked_spans needs distinct, nonempty markers")
        return config

    def to_dict(self) -> dict[str, Any]:
        """Write the settings as the plain values of the block ``read``."""
        return group_to_dict(self)


_GROUP_CLASSES: dict[str, type] = {
    "parsing": ParsingConfig,
    "headings": ReadHeadingConfig,
    "inline": ReadInlineConfig,
    "cross_references": ReadCrossReferenceConfig,
    "code_blocks": ReadCodeBlockConfig,
    "labels": ReadLabelConfig,
    "wiki_links": ReadWikiLinkConfig,
}
