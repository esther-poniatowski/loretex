<a id="top-level"></a>

# Top-level

Package entry point and modules outside any subpackage.

<a id="loretex"></a>

## loretex

<a id="loretex.info"></a>

### loretex.info()

Format diagnostic information on package and platform.

<a id="module-loretex.api"></a>

<a id="api"></a>

## Api

Public API helpers for the loretex package.

This module exposes simple, stable entry points for common conversion workflows.

<a id="loretex.api.convert_string"></a>

### loretex.api.convert_string(source, config=None, overrides=None, transforms=None)

Convert a Markdown string to LaTeX.

This is the canonical public entry point. All other helpers ultimately
delegate to `MarkdownToLaTeXConverter.convert_string()`.

<a id="loretex.api.check_overwrites"></a>

### loretex.api.check_overwrites(outputs, inputs, force=False)

Refuse an output that would overwrite an input of the conversion, unless `force` is set.

A generated `.tex` file is derived and may be overwritten freely. An input, such as the
Markdown source, the spec, the template or a conversion config, cannot be regenerated.

* **Raises:**
  [**OverwriteError**](conversion.md#loretex.conversion.exceptions.OverwriteError) – If an output resolves to an input and `force` is `False`; the message names the file.

<a id="loretex.api.convert_file"></a>

### loretex.api.convert_file(input_path, output_path=None, config=None, overrides=None, transforms=None, \*, force=False)

Convert a Markdown file to LaTeX. Returns the LaTeX string.

* **Raises:**
  [**OverwriteError**](conversion.md#loretex.conversion.exceptions.OverwriteError) – If `output_path` is `input_path` and `force` is `False`.

<a id="loretex.api.SpecResult"></a>

### *class* loretex.api.SpecResult(chapter_outputs, auxiliary_outputs, main_output)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Result of a spec-based batch conversion.

<a id="loretex.api.SpecResult.chapter_outputs"></a>

#### chapter_outputs *: [list](https://docs.python.org/3/builtins/stdtypes.html#list)[[Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path)]*

<a id="loretex.api.SpecResult.auxiliary_outputs"></a>

#### auxiliary_outputs *: [list](https://docs.python.org/3/builtins/stdtypes.html#list)[[Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path)]*

<a id="loretex.api.SpecResult.main_output"></a>

#### main_output *: [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path) | [None](https://docs.python.org/3/builtins/constants.html#None)*

<a id="loretex.api.PlannedOutput"></a>

### *class* loretex.api.PlannedOutput(path, text)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

One fully rendered file awaiting its filesystem write.

<a id="loretex.api.PlannedOutput.path"></a>

#### path *: [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path)*

<a id="loretex.api.PlannedOutput.text"></a>

#### text *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

<a id="loretex.api.convert_spec"></a>

### loretex.api.convert_spec(spec_input, \*, force=False)

Convert chapters from a YAML specification file (or pre-loaded dict).

The spec is a job file: the paths written in it are relative to its own folder.

* **Parameters:**
  * **spec_input** (*Path* *|* [*dict*](https://docs.python.org/3/builtins/stdtypes.html#dict)) – Either the path to a YAML spec file, or an already-loaded spec dict.
  * **force** ([*bool*](https://docs.python.org/3/builtins/functions.html#bool)) – Allow an output to overwrite an input of the run: a chapter source, the template or the
    spec itself.
* **Returns:**
  Paths of generated chapter files and, optionally, the assembled main file.
* **Return type:**
  [SpecResult](#loretex.api.SpecResult)
* **Raises:**
  [**OverwriteError**](conversion.md#loretex.conversion.exceptions.OverwriteError) – If an output resolves to an input of the run and `force` is `False`; nothing is
      written.

<a id="module-loretex.cli"></a>

<a id="command-line"></a>

## Command Line

Module: loretex.cli

Defines the command-line interface for the loretex package.

This module declares command-line commands and associated logic using the typer library. The main
entry point is the convert subcommand, which transforms Markdown notes into LaTeX files according
to a YAML specification.

Every path given on the command line is read from the current folder. The spec of `convert` is a
job file, not a configuration file: the paths written in it are relative to its own folder, so that
a document keeps its spec beside its Markdown. Loretex searches for no configuration file, hence has
no root: the conversion rules of `convert-file` come from `--config` only. An output never
overwrites an input of the conversion without `--force`. The exit status is 2 on a usage or spec
error, and 1 when the conversion of the Markdown fails.

> **See also**
>
> `typer.`
> : Library for building command-line interfaces with Python.

### Notes

In the Typer constructor, add_completion=False disables automatic installation of shell
completion support (e.g., Bash, Zsh) to keep the CLI interface minimal.

<a id="loretex.cli.USAGE_ERROR"></a>

### loretex.cli.USAGE_ERROR *= 2*

Exit status of a usage or spec error.

<a id="loretex.cli.main_callback"></a>

### loretex.cli.main_callback(version=<typer.models.OptionInfo object>)

Convert Markdown documents to LaTeX.

<a id="loretex.cli.cli_info"></a>

### loretex.cli.cli_info()

Display package version and platform information.

<a id="loretex.cli.convert"></a>

### loretex.cli.convert(spec_path=<typer.models.OptionInfo object>, force=<typer.models.OptionInfo object>)

Convert Markdown notes to LaTeX files according to the specification and write LaTeX files to
the specified output directory.

* **Parameters:**
  **spec_path** (*Path*) – Path to the YAML specification file defining global conversion parameters and chapter
  definitions.

> **See also**
>
> `loretex.params.SpecParams`
> : Class representing the global parameters and chapter definitions extracted from the spec.
>
> [`loretex.utils.io.load_yaml_spec`](utils.md#loretex.utils.io.load_yaml_spec)
> : Function to load and parse the YAML specification file.
>
> [`loretex.utils.io.ensure_output_dir`](utils.md#loretex.utils.io.ensure_output_dir)
> : Function to ensure the output directory exists before writing files.
>
> `loretex.conversion.MarkdownToLaTeXConverter`
> : Conversion engine used to convert Markdown text to LaTeX format.

<a id="loretex.cli.convert_file"></a>

### loretex.cli.convert_file(input_path=<typer.models.ArgumentInfo object>, output_path=<typer.models.OptionInfo object>, config_path=<typer.models.OptionInfo object>, anchor_level=<typer.models.OptionInfo object>, force=<typer.models.OptionInfo object>)

Convert a single Markdown file to LaTeX and write to stdout or a file.
