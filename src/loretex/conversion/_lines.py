"""Line views of a Markdown source: the part of a line inside its containers, with its offset.

The block reader removes the prefix of each container, such as the marker of a quotation or the
indentation of a list item, by narrowing the view of a line. Each view keeps the source offset of
its first character, so that the regions that Merismos returns for the whole source, whose
offsets count from the start of the source, locate themselves in every view.
"""

from __future__ import annotations

from dataclasses import dataclass
import re


@dataclass(frozen=True)
class LineView:
    """Part of one source line, without its line ending.

    Parameters
    ----------
    start : int
        Offset in the source of the first character of the view.
    text : str
        Characters of the view.

    Examples
    --------
    >>> LineView(4, "> quote").narrow(2)
    LineView(start=6, text='quote')
    """

    start: int
    text: str

    @property
    def end(self) -> int:
        """Offset in the source just after the last character of the view."""
        return self.start + len(self.text)

    def narrow(self, count: int) -> LineView:
        """Return the view without its first ``count`` characters."""
        return LineView(self.start + count, self.text[count:])

    def strip(self) -> LineView:
        """Return the view without its leading and trailing spaces and tabs."""
        lead = len(self.text) - len(self.text.lstrip(" \t"))
        return LineView(self.start + lead, self.text.strip(" \t"))

    @property
    def indent(self) -> int:
        """Number of leading spaces and tabs."""
        return len(self.text) - len(self.text.lstrip(" \t"))

    def is_blank(self) -> bool:
        """Whether the view holds only spaces and tabs."""
        return self.text.strip() == ""


def split_lines(source: str) -> list[LineView]:
    """Split a source into the views of its lines; ``\\n``, ``\\r\\n`` and ``\\r`` end a line.

    Examples
    --------
    >>> split_lines("a\\r\\nbc\\n")
    [LineView(start=0, text='a'), LineView(start=3, text='bc')]
    """
    return [
        LineView(match.start(), match.group(1)) for match in _LINE.finditer(source) if match.group(0)
    ]


# A line ends only at \n, \r\n or \r, as Merismos reads a Markdown source; other separators
# that str.splitlines honours, such as U+2028, stay inside the line.
_LINE = re.compile(r"([^\r\n]*)(?:\r\n|\r|\n|$)")
