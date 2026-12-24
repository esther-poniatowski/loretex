"""
Label normalization helpers.
"""

from __future__ import annotations


def slugify(text: str, separator: str = "-") -> str:
    """Normalize a text into a label.

    Parameters
    ----------
    text : str
        Text to normalize, such as the title of a heading.
    separator : str
        Character that replaces each run of non-alphanumeric characters.

    Returns
    -------
    str
        Text in lower case, without a separator at either end.
    """
    normalized = text.strip().lower()
    normalized = "".join(char if char.isalnum() else separator for char in normalized)
    while separator * 2 in normalized:
        normalized = normalized.replace(separator * 2, separator)
    return normalized.strip(separator)
