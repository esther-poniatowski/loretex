"""
Module: `metaplasmos.parsers.markdown_converter`

Markdown-to-LaTeX transformation logic.

This module provides the legacy ``convert_markdown_to_latex`` helper. It delegates to the
canonical ``api.convert_string`` entry point so that all conversion paths share a single
implementation.
"""

from __future__ import annotations

from typing import Any, Dict

from metaplasmos.api import convert_string
from metaplasmos.conversion._settings import deep_merge


def convert_markdown_to_latex(
    markdown_text: str,
    anchor_level: int = 1,
    options: Dict[str, Any] | None = None,
) -> str:
    """
    Convert a Markdown string to LaTeX.

    Parameters
    ----------
    markdown_text : str
        Raw Markdown source text.
    anchor_level : int
        Heading level in Markdown to be mapped to \\section{}. Lower headings are mapped
        accordingly.
    options : dict, optional
        Reader and writer settings: the blocks ``read`` and ``write`` of a spec. Their
        ``read.headings.anchor_level`` takes precedence over ``anchor_level``.

    Returns
    -------
    str
        LaTeX-formatted output string.
    """

    settings = deep_merge({"read": {"headings": {"anchor_level": anchor_level}}}, options or {})
    return convert_string(markdown_text, config=settings)
