"""
Module= `metaplasmos.config.params`

Structured representations of specification parameters for the metaplasmos package.

This module defines immutable data classes for storing and validating the parameters used in the
Markdown-to-LaTeX conversion pipeline.

Notes
-----
All classes are implemented using the `attrs` library for conciseness, immutability, and built-in
type validation. Construction from raw dictionaries is supported via class methods.

See Also
--------
attrs. https://www.attrs.org/en/stable/
    Library for creating classes with automatic attribute management and validation.
"""
from pathlib import Path
from typing import List

import attr
from metaplasmos.config.exceptions import SpecValidationError

# Presentation defaults for template assembly (Fix 6: centralised here, not in api.py)
DEFAULT_DOCUMENT_FONT: str = r"\renewcommand{\familydefault}{\sfdefault}"
DEFAULT_CALLOUT_TITLE_FONT: str = r"\sffamily\bfseries"
DEFAULT_CALLOUT_BODY_FONT: str = r"\sffamily"


@attr.s(auto_attribs=True, frozen=True)
class TitleOutput:
    """Declared title fragment derived from a chapter's first heading."""

    output: Path
    template: str


@attr.s(auto_attribs=True, frozen=True)
class Chapter:
    """
    Structured representation of a single Markdown-to-LaTeX conversion unit.

    Parameters
    ----------
    md_path : Path
        Path to the source Markdown file.
    tex_output : Path
        Path to the output LaTeX file to be written.
    settings : dict
        Overrides of the reader and writer settings for this chapter: its blocks ``read`` and
        ``write``.
    title : TitleOutput | None
        Optional title fragment written apart from the chapter body.
    """

    md_path: Path
    tex_output: Path
    settings: dict
    title: TitleOutput | None

    @classmethod
    def from_dict(
        cls,
        chapter_dict: dict,
        output_dir: Path,
        *,
        base_dir: Path | None = None,
    ):
        """
        Create a Chapter object from a chapter dictionary.

        Parameters
        ----------
        chapter_dict : dict
            Dictionary describing the chapter entry in the specification.
        output_dir : Path
            Output directory for generated LaTeX files.

        Returns
        -------
        Chapter
            Fully initialized Chapter instance.
        """
        if not isinstance(chapter_dict, dict):
            raise SpecValidationError("Chapter entries must be dictionaries.")
        if "file" not in chapter_dict or not isinstance(chapter_dict["file"], str):
            raise SpecValidationError("Each chapter requires a string 'file' path.")
        allowed_keys = {"file", "read", "write", "output", "title"}
        unknown = sorted(key for key in chapter_dict if key not in allowed_keys)
        if unknown:
            raise SpecValidationError(f"Unknown chapter key(s): {', '.join(unknown)}")

        source_ref = Path(chapter_dict["file"])
        md = _resolve_spec_path(source_ref, base_dir)
        settings = _settings_blocks(chapter_dict, "Chapter")
        output_ref = chapter_dict.get("output")
        if output_ref is not None and not isinstance(output_ref, str):
            raise SpecValidationError("Chapter output must be a string path.")
        tex_output = (
            _resolve_output_path(Path(output_ref), output_dir)
            if output_ref is not None
            else output_dir / _default_output_relpath(source_ref)
        )
        title_data = chapter_dict.get("title")
        title = None
        if title_data is not None:
            if not isinstance(title_data, dict):
                raise SpecValidationError("Chapter title must be a mapping.")
            unknown_title_keys = sorted(
                key for key in title_data if key not in {"output", "template"}
            )
            if unknown_title_keys:
                raise SpecValidationError(
                    f"Unknown chapter title key(s): {', '.join(unknown_title_keys)}"
                )
            title_output = title_data.get("output")
            title_template = title_data.get("template")
            if not isinstance(title_output, str) or not isinstance(title_template, str):
                raise SpecValidationError(
                    "Chapter title requires string output and template fields."
                )
            if "{title}" not in title_template:
                raise SpecValidationError(
                    "Chapter title template must contain the {title} placeholder."
                )
            title = TitleOutput(
                output=_resolve_output_path(Path(title_output), output_dir),
                template=title_template,
            )
        return cls(
            md_path=md,
            tex_output=tex_output,
            settings=settings,
            title=title,
        )


@attr.s(auto_attribs=True, frozen=True)
class SpecParams:
    """
    Structured representation of a YAML specification file.

    Parameters
    ----------
    output_dir : Path
        Directory to write all LaTeX output files.
    chapters : List[Chapter]
        List of Chapter objects to be processed.
    settings : dict
        Reader and writer settings of every chapter: the blocks ``read`` and ``write``.
    template_path : Path | None
        Path to a LaTeX template file containing the {{content}} placeholder.
    main_output : Path | None
        Path to the assembled main .tex output file.
    template_vars : dict
        Extra variables available to templates.
    bibliography : str | None
        Bibliography snippet inserted into templates.
    title : str | None
        Document title for templates.
    author : str | None
        Document author for templates.
    date : str | None
        Document date for templates.
    callout_title_font : str | None
        LaTeX font command for callout titles (e.g. "\\sffamily\\bfseries").
    callout_body_font : str | None
        LaTeX font command for callout body text (e.g. "\\sffamily").
    document_font : str | None
        LaTeX command to set the default document font
        (e.g. "\\renewcommand{\\familydefault}{\\sfdefault}").
    """

    output_dir: Path
    chapters: List[Chapter]
    settings: dict
    template_path: Path | None
    main_output: Path | None
    template_vars: dict
    bibliography: str | None
    title: str | None
    author: str | None
    date: str | None
    callout_title_font: str | None
    callout_body_font: str | None
    document_font: str | None

    @classmethod
    def from_spec(cls, spec: dict, *, base_dir: Path | None = None):
        """
        Create a SpecParams object from a YAML specification.

        Parameters
        ----------
        spec : dict
            Dictionary loaded from the YAML specification file.

        Returns
        -------
        SpecParams
            Fully initialized specification object.
        """
        if not isinstance(spec, dict):
            raise SpecValidationError("Spec must be a dictionary.")

        allowed_keys = {
            "output_dir",
            "chapters",
            "read",
            "write",
            "title",
            "author",
            "date",
        }
        unknown_keys = sorted(key for key in spec if key not in allowed_keys)
        if unknown_keys:
            raise SpecValidationError(f"Unknown spec key(s): {', '.join(unknown_keys)}")

        output_dir_raw = spec.get("output_dir", "./tex")
        if not isinstance(output_dir_raw, str):
            raise SpecValidationError("output_dir must be a string.")
        output_dir = _resolve_spec_path(Path(output_dir_raw), base_dir)
        settings = _settings_blocks(spec, "Spec")
        assembly = _pop_assembly(settings)
        template_path = assembly.get("template")
        if template_path is not None:
            if not isinstance(template_path, str):
                raise SpecValidationError("template must be a string path.")
            template_path = _resolve_spec_path(Path(template_path), base_dir)
            if not template_path.exists():
                raise SpecValidationError(f"template not found: {template_path}")
        main_output = assembly.get("main_output")
        if main_output is not None:
            if not isinstance(main_output, str):
                raise SpecValidationError("main_output must be a string path.")
            main_output = _resolve_output_path(Path(main_output), output_dir)
        template_vars = assembly.get("template_vars") or {}
        if not isinstance(template_vars, dict):
            raise SpecValidationError("template_vars must be a dictionary.")
        bibliography = assembly.get("bibliography")
        if isinstance(bibliography, list):
            bibliography = "\n".join(str(item) for item in bibliography)
        if bibliography is not None and not isinstance(bibliography, str):
            raise SpecValidationError("bibliography must be a string or list of strings.")
        title = spec.get("title")
        author = spec.get("author")
        date = spec.get("date")
        callout_title_font = assembly.get("callout_title_font")
        callout_body_font = assembly.get("callout_body_font")
        document_font = assembly.get("document_font")
        for label, value in (
            ("title", title),
            ("author", author),
            ("date", date),
            ("callout_title_font", callout_title_font),
            ("callout_body_font", callout_body_font),
            ("document_font", document_font),
        ):
            if value is not None and not isinstance(value, str):
                raise SpecValidationError(f"{label} must be a string.")
        chapters_raw = spec.get("chapters", [])
        if not isinstance(chapters_raw, list):
            raise SpecValidationError("chapters must be a list.")
        chapters = [
            Chapter.from_dict(ch, output_dir, base_dir=base_dir)
            for ch in chapters_raw
        ]
        return cls(
            output_dir=output_dir,
            chapters=chapters,
            settings=settings,
            template_path=template_path,
            main_output=main_output,
            template_vars=template_vars,
            bibliography=bibliography,
            title=title,
            author=author,
            date=date,
            callout_title_font=callout_title_font,
            callout_body_font=callout_body_font,
            document_font=document_font,
        )


ASSEMBLY_KEYS = frozenset(
    {
        "template",
        "main_output",
        "template_vars",
        "bibliography",
        "document_font",
        "callout_title_font",
        "callout_body_font",
    }
)
"""Keys of the group ``write.latex.assembly``, which only the main LaTeX file uses."""


def _pop_assembly(settings: dict) -> dict:
    """Remove the group ``write.latex.assembly`` from the spec settings and return it.

    The group belongs to the spec alone: the settings of a chapter, which convert one source,
    reject it as an unknown group.

    Raises
    ------
    SpecValidationError
        If the group is not a mapping or holds an unknown key.
    """
    write = settings.get("write")
    if not isinstance(write, dict):
        return {}
    latex = write.get("latex")
    if not isinstance(latex, dict) or "assembly" not in latex:
        return {}
    latex = dict(latex)
    assembly = latex.pop("assembly") or {}
    settings["write"] = {**write, "latex": latex}
    if not isinstance(assembly, dict):
        raise SpecValidationError("write.latex.assembly must be a dictionary.")
    unknown = sorted(key for key in assembly if key not in ASSEMBLY_KEYS)
    if unknown:
        raise SpecValidationError(
            f"Unknown write.latex.assembly key(s): {', '.join(unknown)}"
        )
    return assembly


def _settings_blocks(data: dict, owner: str) -> dict:
    """Return the blocks ``read`` and ``write`` of a spec or of a chapter, when present.

    Raises
    ------
    SpecValidationError
        If a block is not a mapping.
    """
    settings = {}
    for block in ("read", "write"):
        value = data.get(block)
        if value is None:
            continue
        if not isinstance(value, dict):
            raise SpecValidationError(f"{owner} block '{block}' must be a dictionary.")
        settings[block] = value
    return settings


def _resolve_spec_path(path: Path, base_dir: Path | None) -> Path:
    """Resolve a relative path of a spec against the folder of the spec, if it is known."""
    if path.is_absolute() or base_dir is None:
        return path
    return (base_dir / path).resolve()


def _resolve_output_path(path: Path, output_dir: Path) -> Path:
    """Place a relative path in the output folder, and keep an absolute path."""
    if path.is_absolute():
        return path
    return output_dir / path


def _default_output_relpath(source_ref: Path) -> Path:
    """Derive the output path of a chapter without a declared output.

    A relative source keeps its folders. An absolute source keeps its file name only.
    """
    if source_ref.is_absolute():
        return Path(source_ref.name).with_suffix(".tex")
    return source_ref.with_suffix(".tex")
