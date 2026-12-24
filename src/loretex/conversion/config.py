"""Settings of one conversion: the blocks ``read`` and ``write`` of a specification.

A specification, a chapter of it and the configuration file of ``convert-file`` share one
schema::

    read:          # how the Markdown source is read into the document model
      headings: {anchor_level: 2}
    write:
      latex:       # how the LaTeX writer writes the model
        headings: {commands: {1: chapter}}

:class:`ConversionConfig` holds both blocks; the reader receives :attr:`ConversionConfig.read`
and the LaTeX writer :attr:`ConversionConfig.latex`.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Mapping

from ._settings import deep_merge, ensure_known_keys, ensure_mapping
from .latex_config import LaTeXConfig
from .markdown_config import MarkdownConfig
from .read_config import ReadConfig

WRITERS = ("latex", "markdown")
"""Output formats that the block ``write`` admits, each with the settings of its writer."""


@dataclass(frozen=True)
class ConversionConfig:
    """Settings of the reader and of each writer.

    Examples
    --------
    >>> config = ConversionConfig.from_dict({"read": {"headings": {"anchor_level": 2}}})
    >>> config.read.headings.anchor_level, config.latex.headings.fallback_command
    (2, 'paragraph')
    """

    read: ReadConfig = field(default_factory=ReadConfig)
    latex: LaTeXConfig = field(default_factory=LaTeXConfig)
    markdown: MarkdownConfig = field(default_factory=MarkdownConfig)

    @classmethod
    def from_dict(cls, data: Mapping[str, Any] | None) -> ConversionConfig:
        """Read the blocks ``read`` and ``write``, where an absent key keeps its default.

        Raises
        ------
        ValueError
            If a block holds an unknown key, such as the former block ``conversion``.
        TypeError
            If a value has the wrong type.
        """
        data = ensure_mapping(data, "settings")
        ensure_known_keys(data, allowed={"read", "write"}, context="settings")
        write = ensure_mapping(data.get("write"), "write")
        ensure_known_keys(write, allowed=set(WRITERS), context="write")
        return cls(
            read=ReadConfig.from_dict(data.get("read")),
            latex=LaTeXConfig.from_dict(write.get("latex")),
            markdown=MarkdownConfig.from_dict(write.get("markdown")),
        )

    def to_dict(self) -> dict[str, Any]:
        """Write the settings as the plain values of the blocks ``read`` and ``write``."""
        return {
            "read": self.read.to_dict(),
            "write": {"latex": self.latex.to_dict(), "markdown": self.markdown.to_dict()},
        }

    def with_overrides(self, overrides: Mapping[str, Any] | None) -> ConversionConfig:
        """Return the settings where the overrides replace the current values, key by key."""
        if not overrides:
            return self
        return ConversionConfig.from_dict(deep_merge(self.to_dict(), overrides))
