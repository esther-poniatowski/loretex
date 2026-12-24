# Architecture

This document describes how Metaplasmos is structured and how its components interact.

## Overview

Metaplasmos is organized into a small set of modules, each with a single responsibility:

- `metaplasmos.conversion`: Markdown → LaTeX engine (block parser, inline parser, document model, generator).
- `metaplasmos.pipeline`: Template rendering and `main.tex` assembly.
- `metaplasmos.api`: Public API (simple entry points).
- `metaplasmos.config`: Spec parsing and validation.
- `metaplasmos.cli`: Command-line interface.
- `metaplasmos.latex`: Packaged LaTeX assets (callouts style and icons).

The system is designed for:

- **Ease of use**: simple API + CLI.
- **Separation of concerns**: parsing, transformation, generation, assembly isolated.
- **Modularity and extensibility**: transform registry and config-driven rules.
- **Robustness**: validation and warnings for missing assets.

## Component Roles

### 1. Conversion Engine (`metaplasmos.conversion`)

**Modules:**

- `parser.py`:
  - Reads Markdown blocks into the document model (`nodes.py`), over views of the source lines that keep their offsets (`_lines.py`).
  - Takes the front matter, the headings, the code blocks, the display formulas and the quotations from the regions of [Merismos](https://github.com/esther-poniatowski/merismos), under the contract `merismos:span-kinds@1`; reads the lists, the tables, the horizontal rules, the image lines and the paragraphs itself.

- `inline_parser.py`:
  - Takes the code spans, the formulas, the links and the wikilinks of each block from the regions of Merismos, then reads the escapes, emphasis, marked spans, citations, cross-references, footnotes, line breaks, images and raw TeX itself.

- `nodes.py`:
  - Block and inline node definitions, and the generic visitor interface `NodeVisitor[T]`.

- `generator.py`:
  - LaTeX writer: a visitor that turns the document model into LaTeX.
  - Escapes literal text, adds heading labels, formats tables, emits callout environments, etc.

- `markdown_writer.py`:
  - Markdown writer: a visitor that writes the document model as Obsidian Markdown. The reader reads the written Markdown back into the same model.

- `engine.py`:
  - Orchestrates parsing → transforms → generation.
  - Applies optional preprocessing (front matter stripping, math normalization).

- `config.py`, `read_config.py`, `latex_config.py`:
  - Settings of one conversion: the blocks `read` (reader settings) and `write.latex` (LaTeX writer settings) of a spec, with their defaults.
  - `_settings.py` reads and writes the settings groups for both blocks.

- `registry.py` / `transforms.py`:
  - Optional AST transform registry and pipeline.

### 2. Pipeline (`metaplasmos.pipeline`)

- `templates.py`:
  - Simple placeholder replacement (`{{content}}`, `{{title}}`, etc.).

- `assembly.py`:
  - Generates `main.tex` from a template and `\input{...}` lines for chapter files.
  - Template placeholders include `{{content}}`, `{{title}}`, `{{author}}`, `{{date}}`, `{{bibliography}}`, plus `{{document_font}}`, `{{callout_title_font}}`, and `{{callout_body_font}}`.

### 3. Public API (`metaplasmos.api`)

- `convert_string`, `convert_file`, `convert_spec` provide stable high-level entry points.
- Also responsible for spec validation and triggering optional assembly.

### 4. Config and Validation (`metaplasmos.config`)

- `params.py`: structured representation of spec configuration.
- `validate.py`: schema validation with friendly errors.

### 5. CLI (`metaplasmos.cli`)

- Thin wrapper around API for user-facing commands.

## Data Flow

1. **Input Markdown**
   - From file or in-memory string.

2. **Preprocessing** (optional)
   - YAML front matter stripping.
   - Footnote extraction.

3. **Parsing**
   - Markdown → document model (`parser.py` + `inline_parser.py`).

4. **Transform Pipeline** (optional)
   - User-registered transforms apply to AST.

5. **Generation**
   - Document model → LaTeX (`generator.py`).

6. **Output**
   - Write `*.tex` chapter files.
   - Optionally assemble `main.tex` using a template.

## Extensibility Points

- **Transforms**:
  - Register custom AST transforms via `register_transform` and `transform_names`.

- **Config Rules**:
  - Customize conversion behavior in YAML (`config/default.yaml`).

- **Templates**:
  - Customize layout of `main.tex` with placeholders.

- **LaTeX Assets**:
  - Packaged callout style file and icons under `metaplasmos/latex/`.

## Design Principles Applied

- **Single Responsibility**: each module has a dedicated task.
- **Modularity**: conversion engine and pipeline are independent.
- **Flexibility**: config-driven rules, template variables, transform registry.
- **Robustness**: spec validation and optional missing-asset warnings.
- **Ease of use**: minimal API surface + CLI.
