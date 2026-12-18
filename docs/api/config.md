<a id="config"></a>

# Config

<a id="module-loretex.config.exceptions"></a>

<a id="exceptions"></a>

## Exceptions

Configuration and spec exceptions.

<a id="loretex.config.exceptions.SpecValidationError"></a>

### *exception* loretex.config.exceptions.SpecValidationError

Bases: [`ValueError`](https://docs.python.org/3/builtins/exceptions.html#ValueError)

Raised when a spec file fails validation.

<a id="module-loretex.config.params"></a>

<a id="params"></a>

## Params

Module= loretex.config.params

Structured representations of specification parameters for the loretex package.

This module defines immutable data classes for storing and validating the parameters used in the
Markdown-to-LaTeX conversion pipeline.

### Notes

All classes are implemented using the attrs library for conciseness, immutability, and built-in
type validation. Construction from raw dictionaries is supported via class methods.

> **See also**
>
> `attrs.`
> : Library for creating classes with automatic attribute management and validation.

<a id="loretex.config.params.TitleOutput"></a>

### *class* loretex.config.params.TitleOutput(output, template)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Declared title fragment derived from a chapter’s first heading.

<a id="loretex.config.params.TitleOutput.output"></a>

#### output *: [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path)*

<a id="loretex.config.params.TitleOutput.template"></a>

#### template *: [str](https://docs.python.org/3/builtins/stdtypes.html#str)*

<a id="loretex.config.params.Chapter"></a>

### *class* loretex.config.params.Chapter(md_path, tex_output, local_anchor, options, title)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Structured representation of a single Markdown-to-LaTeX conversion unit.

* **Parameters:**
  * **md_path** (*Path*) – Path to the source Markdown file.
  * **tex_output** (*Path*) – Path to the output LaTeX file to be written.
  * **local_anchor** ([*int*](https://docs.python.org/3/builtins/functions.html#int)) – Heading level to be mapped to section{} in LaTeX.
  * **options** ([*dict*](https://docs.python.org/3/builtins/stdtypes.html#dict)) – Conversion rule overrides for this chapter.
  * **title** ([*TitleOutput*](#loretex.config.params.TitleOutput) *|* *None*) – Optional title fragment written apart from the chapter body.

<a id="loretex.config.params.Chapter.md_path"></a>

#### md_path *: [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path)*

<a id="loretex.config.params.Chapter.tex_output"></a>

#### tex_output *: [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path)*

<a id="loretex.config.params.Chapter.local_anchor"></a>

#### local_anchor *: [int](https://docs.python.org/3/builtins/functions.html#int)*

<a id="loretex.config.params.Chapter.options"></a>

#### options *: [dict](https://docs.python.org/3/builtins/stdtypes.html#dict)*

<a id="loretex.config.params.Chapter.title"></a>

#### title *: [TitleOutput](#loretex.config.params.TitleOutput) | [None](https://docs.python.org/3/builtins/constants.html#None)*

<a id="loretex.config.params.Chapter.from_dict"></a>

#### *classmethod* from_dict(chapter_dict, output_dir, default_anchor, \*, base_dir=None)

Create a Chapter object from a chapter dictionary.

* **Parameters:**
  * **chapter_dict** ([*dict*](https://docs.python.org/3/builtins/stdtypes.html#dict)) – Dictionary describing the chapter entry in the specification.
  * **output_dir** (*Path*) – Output directory for generated LaTeX files.
  * **default_anchor** ([*int*](https://docs.python.org/3/builtins/functions.html#int)) – Default anchor level to use if not specified in the entry.
* **Returns:**
  Fully initialized Chapter instance.
* **Return type:**
  [Chapter](#loretex.config.params.Chapter)

<a id="loretex.config.params.SpecParams"></a>

### *class* loretex.config.params.SpecParams(output_dir, anchor_level, chapters, conversion, template_path, main_output, template_vars, bibliography, title, author, date, callout_title_font, callout_body_font, document_font)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Structured representation of a YAML specification file.

* **Parameters:**
  * **output_dir** (*Path*) – Directory to write all LaTeX output files.
  * **anchor_level** ([*int*](https://docs.python.org/3/builtins/functions.html#int)) – Default anchor level for heading conversion.
  * **chapters** ([*List*](conversion.md#loretex.conversion.nodes.List) *[*[*Chapter*](#loretex.config.params.Chapter) *]*) – List of Chapter objects to be processed.
  * **conversion** ([*dict*](https://docs.python.org/3/builtins/stdtypes.html#dict)) – Global conversion rule overrides.
  * **template_path** (*Path* *|* *None*) – Path to a LaTeX template file containing the {{content}} placeholder.
  * **main_output** (*Path* *|* *None*) – Path to the assembled main .tex output file.
  * **template_vars** ([*dict*](https://docs.python.org/3/builtins/stdtypes.html#dict)) – Extra variables available to templates.
  * **bibliography** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *|* *None*) – Bibliography snippet inserted into templates.
  * **title** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *|* *None*) – Document title for templates.
  * **author** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *|* *None*) – Document author for templates.
  * **date** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *|* *None*) – Document date for templates.
  * **callout_title_font** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *|* *None*) – LaTeX font command for callout titles (e.g. “sffamilybfseries”).
  * **callout_body_font** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *|* *None*) – LaTeX font command for callout body text (e.g. “sffamily”).
  * **document_font** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str) *|* *None*) – LaTeX command to set the default document font
    (e.g. “renewcommand{familydefault}{sfdefault}”).

<a id="loretex.config.params.SpecParams.output_dir"></a>

#### output_dir *: [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path)*

<a id="loretex.config.params.SpecParams.anchor_level"></a>

#### anchor_level *: [int](https://docs.python.org/3/builtins/functions.html#int)*

<a id="loretex.config.params.SpecParams.chapters"></a>

#### chapters *: [List](https://docs.python.org/3/library/typing.html#typing.List)[[Chapter](#loretex.config.params.Chapter)]*

<a id="loretex.config.params.SpecParams.conversion"></a>

#### conversion *: [dict](https://docs.python.org/3/builtins/stdtypes.html#dict)*

<a id="loretex.config.params.SpecParams.template_path"></a>

#### template_path *: [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path) | [None](https://docs.python.org/3/builtins/constants.html#None)*

<a id="loretex.config.params.SpecParams.main_output"></a>

#### main_output *: [Path](https://docs.python.org/3/library/pathlib.html#pathlib.Path) | [None](https://docs.python.org/3/builtins/constants.html#None)*

<a id="loretex.config.params.SpecParams.template_vars"></a>

#### template_vars *: [dict](https://docs.python.org/3/builtins/stdtypes.html#dict)*

<a id="loretex.config.params.SpecParams.bibliography"></a>

#### bibliography *: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None)*

<a id="loretex.config.params.SpecParams.title"></a>

#### title *: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None)*

<a id="loretex.config.params.SpecParams.author"></a>

#### author *: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None)*

<a id="loretex.config.params.SpecParams.date"></a>

#### date *: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None)*

<a id="loretex.config.params.SpecParams.callout_title_font"></a>

#### callout_title_font *: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None)*

<a id="loretex.config.params.SpecParams.callout_body_font"></a>

#### callout_body_font *: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None)*

<a id="loretex.config.params.SpecParams.document_font"></a>

#### document_font *: [str](https://docs.python.org/3/builtins/stdtypes.html#str) | [None](https://docs.python.org/3/builtins/constants.html#None)*

<a id="loretex.config.params.SpecParams.from_spec"></a>

#### *classmethod* from_spec(spec, \*, base_dir=None)

Create a SpecParams object from a YAML specification.

* **Parameters:**
  **spec** ([*dict*](https://docs.python.org/3/builtins/stdtypes.html#dict)) – Dictionary loaded from the YAML specification file.
* **Returns:**
  Fully initialized specification object.
* **Return type:**
  [SpecParams](#loretex.config.params.SpecParams)

<a id="module-loretex.config.validate"></a>

<a id="validate"></a>

## Validate

Specification validation helpers.

<a id="loretex.config.validate.SpecValidationError"></a>

### *exception* loretex.config.validate.SpecValidationError

Bases: [`ValueError`](https://docs.python.org/3/builtins/exceptions.html#ValueError)

Raised when a spec file fails validation.

<a id="loretex.config.validate.validate_spec"></a>

### loretex.config.validate.validate_spec(spec, \*, base_dir=None)

Validate a spec by materializing the canonical typed model.
