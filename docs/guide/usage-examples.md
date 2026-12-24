# Usage Examples

This document provides practical examples for all major features.

## 1. Quick Start (Single File)

```bash
metaplasmos convert-file notes.md
```

```bash
metaplasmos convert-file notes.md --output notes.tex
```

```python
from metaplasmos import convert_string

latex = convert_string("# Title\n\nSome **bold** text.")
```

## 2. Spec-Based Conversion (Multiple Files)

```yaml
# spec.yml
output_dir: ./tex
read:
  headings:
    anchor_level: 1
chapters:
  - file: notes/intro.md
  - file: notes/chapter1.md
```

```bash
metaplasmos convert --spec spec.yml
```

## 3. Template Assembly (main.tex)

Template file (`templates/main.tex`):

```tex
\documentclass{article}
\usepackage{hyperref}
\begin{document}
{{content}}
\end{document}
```

Spec file:

```yaml
output_dir: ./tex
write:
  latex:
    assembly:
      template: ./templates/main.tex
      main_output: main.tex
chapters:
  - file: notes/intro.md
```

Result: `main.tex` contains `\input{intro.tex}`.

## 4. Template Variables

Template:

```tex
\title{{title}}
\author{{author}}
\date{{date}}
\begin{document}
\maketitle
{{bibliography}}
{{content}}
\end{document}
```

Spec:

```yaml
output_dir: ./tex

title: My Document
author: Me
date: 2026-02-03

write:
  latex:
    assembly:
      template: ./templates/main.tex
      main_output: main.tex
      bibliography: "\\bibliography{refs}"

chapters:
  - file: notes/intro.md
```

## 5. Reader and Writer Settings (Global + Per Chapter)

```yaml
output_dir: ./tex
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

## 6. Callouts + Fonts

Spec:

```yaml
write:
  latex:
    assembly:
      document_font: "\\renewcommand{\\familydefault}{\\sfdefault}"
      callout_title_font: "\\sffamily\\bfseries"
      callout_body_font: "\\sffamily"
    callouts:
      environment_map:
        note: notebox
        warning: warningbox
```

Ensure `metaplasmos-callouts.sty` and its `icons/` folder are available to LaTeX at compile time (e.g., in the same directory as `main.tex` or on the LaTeX path).

## 7. Headings & Labels

```yaml
write:
  latex:
    labels:
      auto_label_headings: true
      label_prefix: sec-
```

```markdown
# Introduction
```

Produces:

```tex
\section{Introduction}
\label{sec-introduction}
```

## 8. Internal Links

```markdown
See [Introduction](#introduction).
```

Produces:

```tex
See \ref{introduction}.
```

## 9. External Links

```markdown
Read [the docs](https://example.com).
<https://example.com>
```

Produces:

```tex
\href{https://example.com}{the docs}
\url{https://example.com}
```

## 10. Citations (With Locators)

```markdown
See [@doe2020].
See [@doe2020, p. 12; @smith2021].
```

Produces:

```tex
\cite{doe2020}
\cite[p. 12]{doe2020} \cite{smith2021}
```

Config:

```yaml
write:
  latex:
    citations:
      cite_template: "\\cite{{{keys}}}"
      cite_with_locator_template: "\\cite[{locator}]{{{keys}}}"
```

## 11. Footnotes

```markdown
Text with footnote.[^1]

[^1]: Footnote text.
```

Produces:

```tex
Text with footnote.\footnote{Footnote text.}
```

## 12. Wiki Links (Obsidian)

```markdown
See [[My Note]] and [[My Note|alias]].
```

Produces:

```tex
\ref{my-note}
```

## 13. Math Blocks

```markdown
$$
E = mc^2
$$
```

With config:

```yaml
write:
  latex:
    math:
      block_style: brackets
```

Produces:

```tex
\[E = mc^2\]
```

## 14. Inline Math & Marked Spans

Inline math is preserved and not altered by inline formatting:

```markdown
Inline math $a_b + c$ stays as-is.
```

Marked spans are declared by name in the reader settings, and each name receives a template in the writer settings (the default declares `==...==` as `highlight`):

```yaml
read:
  inline:
    marked_spans:
      highlight: "=="
write:
  latex:
    inline:
      marked_spans:
        highlight: "\\textbf{{{text}}}"
```

Markdown:

```markdown
This is ==important==.
```

Produces:

```tex
This is \textbf{important}.
```

## 15. Horizontal Rules

```markdown
---
```

Config:

```yaml
write:
  latex:
    horizontal_rule:
      template: "\\hrule"
```

Produces:

```tex
\hrule
```

## 16. Images

```markdown
<img src="figs/diagram.svg" width="300">
```

Produces:

```tex
\begin{center}
\includegraphics[width=300\htmlpx]{../figures-pdfs/figs/diagram.pdf}
\end{center}
```

## 17. Tables with Colspan/Rowspan

```markdown
| A | B | C |
|---|---|---|
| Span{col=2} | X |
```

Produces:

```tex
\multicolumn{2}{c}{Span}
```

## 18. Transforms (Plugin Hook)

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

## 19. Image Validation Warnings

```yaml
write:
  latex:
    images:
      validate_paths: true
      base_dir: .
```

If an image is missing, a warning is emitted at conversion time.

## 20. Spec Validation Errors

Missing required fields cause a `SpecValidationError` with details.
