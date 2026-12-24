# Usage

Metaplasmos converts Markdown notes into LaTeX through two modes: single-file conversion and spec-based multi-chapter builds. The CLI and the Python API expose the same functionality.

For the full list of commands and options, see [CLI Reference](cli-reference.md). For conversion rules and formatting options, see [Configuration](configuration.md).

## Single-File Conversion

Convert one Markdown file to LaTeX (output to stdout by default):

```sh
metaplasmos convert-file notes.md
```

Write the result to a file:

```sh
metaplasmos convert-file notes.md --output notes.tex
```

Pass a YAML settings file and set the anchor level:

```sh
metaplasmos convert-file notes.md --config settings.yaml --anchor 2
```

## Spec-Based Conversion

A YAML spec defines the document structure, input/output paths, and conversion parameters for multi-chapter builds:

```yaml
output_dir: ./tex
read:
  headings:
    anchor_level: 1
chapters:
  - file: notes/intro.md
  - file: notes/chapter1.md
```

```sh
metaplasmos convert --spec spec.yml
```

The paths written in a spec are relative to the folder of the spec, not to the current folder.

### Spec-Level Keys

| Key | Type | Default | Description |
| --- | ---- | ------- | ----------- |
| `output_dir` | `str` | `"./tex"` | Directory for generated `.tex` files. |
| `chapters` | `list` | `[]` | List of chapter entries (see below). |
| `read` | `map` | `{}` | Reader settings of every chapter. See [Configuration](configuration.md). |
| `write` | `map` | `{}` | Writer settings of every chapter under `write.latex`, and the main file under `write.latex.assembly`. See [Configuration](configuration.md). |
| `title` | `str` | none | Document title, available in templates as `{{title}}`. |
| `author` | `str` | none | Document author, available in templates as `{{author}}`. |
| `date` | `str` | none | Document date, available in templates as `{{date}}`. |

### Chapter Entry Keys

Each entry in `chapters` accepts:

| Key | Type | Default | Description |
| --- | ---- | ------- | ----------- |
| `file` | `str` | Required | Path to the source Markdown file. |
| `output` | `str` | derived from `file` | Custom output path relative to `output_dir`. When omitted, the output filename mirrors the source path with a `.tex` extension. |
| `title` | `map` | none | Declares an auxiliary title file through required `output` and `template` fields. The template must contain `{title}`. |
| `read` | `map` | `{}` | Reader settings of this chapter. They override the spec-level `read` block key by key. |
| `write` | `map` | `{}` | Writer settings of this chapter. They override the spec-level `write` block key by key. |

```yaml
chapters:
  - file: notes/intro.md
    output: intro.tex
    title:
      output: intro-title.tex
      template: "\\title{{{title}}}\n"
    read:
      headings:
        anchor_level: 2
    write:
      latex:
        callouts:
          environment_map:
            note: notebox
```

Title files are auxiliary outputs. Template assembly adds only chapter outputs to the generated `\input{...}` sequence.

Metaplasmos converts every chapter and renders every declared output before changing a target file. Therefore, a conversion or template-rendering failure preserves the previous output files. Metaplasmos also rejects duplicate target paths before writing. Filesystem replacement remains one operation per target; the output set is not a multi-file filesystem transaction.

## Template Assembly

Adding `template` to the group `write.latex.assembly` generates a main file with `\input{...}` statements for each chapter. [Configuration](configuration.md) lists the keys of the group.

```yaml
output_dir: ./tex
title: "Lecture Notes"
author: "J. Doe"
date: "2025"
write:
  latex:
    assembly:
      template: ./templates/main.tex
      main_output: main.tex
      bibliography: "\\bibliography{refs}"
chapters:
  - file: notes/intro.md
```

The template must contain a `{{content}}` placeholder where `\input` statements are inserted. Additional built-in placeholders: `{{title}}`, `{{author}}`, `{{date}}`, `{{bibliography}}`, `{{document_font}}`, `{{callout_title_font}}`, `{{callout_body_font}}`. Custom placeholders defined in `write.latex.assembly.template_vars` are also replaced.

An example template ships at `config/template.tex`.

## Per-Chapter Overrides

Settings of the spec-level blocks `read` and `write` apply to every chapter. The blocks of a chapter override specific keys without replacing the entire configuration:

```yaml
read:
  headings:
    anchor_level: 1
write:
  latex:
    callouts:
      environment_map:
        note: notebox
chapters:
  - file: notes/intro.md
    read:
      headings:
        anchor_level: 2
```

## Custom AST Transforms

User-defined transforms register in the transform registry and apply during conversion:

```python
from metaplasmos.conversion import (
    Document,
    Paragraph,
    Text,
    register_transform,
    MarkdownToLaTeXConverter,
)

def add_notice(doc: Document) -> Document:
    return Document(children=[Paragraph([Text("NOTICE")])] + doc.children)

register_transform("notice", add_notice)
converter = MarkdownToLaTeXConverter(transform_names=["notice"])
latex = converter.convert_string("# Title")
```

A transform is any callable that accepts a `Document` and returns a new `Document`. The blocks of a document hold inline nodes, not Markdown, so a transform builds the content of a new block from nodes such as `Text`, `Strong` and `Link`. The `register_transform` function stores the callable by name in the global `TransformRegistry`. The converter resolves names to callables at construction time.

## Python API

The same conversion functionality is accessible programmatically:

```python
from metaplasmos import convert_string, convert_file, convert_spec

latex = convert_string("# Title\n\nSome **bold** text.")
markdown = convert_string("# Title\n\nSome **bold** text.", to="markdown")
```

With `to="markdown"`, the source is read and written again as Obsidian Markdown, under the settings `write.markdown`.

## Next Steps

- [CLI Reference](cli-reference.md) -- Full command list and options.
- [Configuration](configuration.md) -- Conversion rules, callouts, labels, citations.
