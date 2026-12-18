<a id="parsers"></a>

# Parsers

<a id="module-loretex.parsers.markdown_converter"></a>

<a id="markdown-converter"></a>

## Markdown Converter

Module: loretex.parsers.markdown_converter

Markdown-to-LaTeX transformation logic.

This module provides the legacy `convert_markdown_to_latex` helper. It delegates to the
canonical `api.convert_string` entry point so that all conversion paths share a single
implementation.

<a id="loretex.parsers.markdown_converter.convert_markdown_to_latex"></a>

### loretex.parsers.markdown_converter.convert_markdown_to_latex(markdown_text, anchor_level=1, options=None)

Convert a Markdown string to LaTeX.

* **Parameters:**
  * **markdown_text** ([*str*](https://docs.python.org/3/builtins/stdtypes.html#str)) – Raw Markdown source text.
  * **anchor_level** ([*int*](https://docs.python.org/3/builtins/functions.html#int)) – Heading level in Markdown to be mapped to section{}. Lower headings are mapped
    accordingly.
  * **options** ([*dict*](https://docs.python.org/3/builtins/stdtypes.html#dict) *,* *optional*) – Additional conversion options (e.g., callout environments, custom macros).
* **Returns:**
  LaTeX-formatted output string.
* **Return type:**
  [str](https://docs.python.org/3/builtins/stdtypes.html#str)
