"""Settings of the Markdown writer: the block ``write.markdown`` of a specification.

The Markdown writer produces Obsidian Markdown, the dialect that the reader reads, so that a
document written and read again yields the same regions. Each group fixes one choice that the
document model leaves open, such as the marker of a marked span.
"""

from __future__ import annotations

from dataclasses import dataclass, field, fields
from typing import Any, Mapping

from ._settings import build_group, ensure_known_keys, ensure_mapping, group_to_dict


@dataclass(frozen=True)
class MarkdownHeadingConfig:
    """Level of the Markdown heading written for level 1 of the model."""

    anchor_level: int = 1

    def source_level(self, level: int) -> int:
        """Return the number of ``#`` of a heading of a model level."""
        return level + self.anchor_level - 1


@dataclass(frozen=True)
class MarkdownInlineConfig:
    """Marker written around each marked span, by the name of the span."""

    marked_spans: Mapping[str, str] = field(default_factory=lambda: {"highlight": "=="})


@dataclass(frozen=True)
class MarkdownCodeBlockConfig:
    """Fence language of a raw TeX block, which the reader reads back as raw TeX."""

    raw_tex_language: str = "latex"


@dataclass(frozen=True)
class MarkdownConfig:
    """Settings of the Markdown writer."""

    headings: MarkdownHeadingConfig = field(default_factory=MarkdownHeadingConfig)
    inline: MarkdownInlineConfig = field(default_factory=MarkdownInlineConfig)
    code_blocks: MarkdownCodeBlockConfig = field(default_factory=MarkdownCodeBlockConfig)

    @classmethod
    def from_dict(
        cls, data: Mapping[str, Any] | None, context: str = "write.markdown"
    ) -> MarkdownConfig:
        """Read the block ``write.markdown``, where an absent key keeps its default.

        Raises
        ------
        ValueError
            If the block holds an unknown key.
        TypeError
            If a value has the wrong type.
        """
        data = ensure_mapping(data, context)
        ensure_known_keys(data, allowed={item.name for item in fields(cls)}, context=context)
        groups: dict[str, Any] = {
            name: build_group(_GROUP_CLASSES[name], value, f"{context}.{name}")
            for name, value in data.items()
        }
        return cls(**groups)

    def to_dict(self) -> dict[str, Any]:
        """Write the settings as the plain values of the block ``write.markdown``."""
        return group_to_dict(self)


_GROUP_CLASSES: dict[str, type] = {
    "headings": MarkdownHeadingConfig,
    "inline": MarkdownInlineConfig,
    "code_blocks": MarkdownCodeBlockConfig,
}
