# Configuration

## Overview

Metaplasmos reads its settings from two blocks of a YAML file:

- `read` changes how the Markdown source is read into the document model, whatever the output format;
- `write` holds the settings of each writer: `write.latex` for the LaTeX that the LaTeX writer produces, and `write.markdown` for the Obsidian Markdown that the Markdown writer produces.

The two blocks appear in three places with one schema:

- at the top level of a spec, for every chapter;
- in a chapter entry of a spec, where they override the top-level blocks key by key;
- in the settings file that `metaplasmos convert-file --config` reads.

Every group and every key is optional, and an omitted key keeps its default. The dataclasses `ReadConfig` (`src/metaplasmos/conversion/read_config.py`), `LaTeXConfig` (`src/metaplasmos/conversion/latex_config.py`) and `MarkdownConfig` (`src/metaplasmos/conversion/markdown_config.py`) define the defaults. An unknown block, group or key stops the conversion with an error that names it.

```yaml
read:
  headings:
    anchor_level: 2
  parsing:
    strip_yaml_front_matter: true
write:
  latex:
    math:
      block_style: brackets
chapters:
  - file: intro.md
    read:
      headings:
        drop_first_heading: true
```

When a group concerns both reading and writing, such as `headings`, the group has the same name in both blocks, with different keys in each.

> [!IMPORTANT]
> **Migration from the block conversion**
> A spec of the former format stops with an error. Such a spec holds the block `conversion`, a top-level key of the main file such as `template`, or one of the keys `anchor_level`, `options` and `rules`. The script `scripts/migrate_spec.py` rewrites such a spec into the blocks `read` and `write`, with the same output.

---

## Reader Settings: `read`

### `read.parsing`

Controls the treatment of the source before its blocks are read.

| Key | Type | Default | Description |
| --- | ---- | ------- | ----------- |
| `strip_yaml_front_matter` | `bool` | `false` | Set the YAML front matter apart from the body, in the field `front_matter` of the document. With `false`, its lines read as Markdown. |

As Obsidian reads it, the front matter opens only on the first line of the source, a line holding `---` alone. The front matter closes at the next such line.

### `read.headings`

Controls the projection of the source headings into the document model.

| Key | Type | Default | Description |
| --- | ---- | ------- | ----------- |
| `anchor_level` | `int` | `1` | Markdown heading level read as the top section. |
| `drop_first_heading` | `bool` | `false` | Whether the first heading leaves the body. |

A heading at `anchor_level` receives level 1 in the model, and each deeper level increments the level. A heading above the anchor also receives level 1. The writer then selects the command of each level, such as `write.latex.headings.commands[1]`.

The first heading titles the document whether it stays in the body or not, so a chapter `title` output receives it in both cases.

```yaml
read:
  headings:
    anchor_level: 2
    drop_first_heading: true
```

### `read.paragraphs`

Controls the lead-in of a paragraph: strong emphasis that opens the paragraph, such as `**Method.** We measure.`.

| Key | Type | Default | Description |
| --- | ---- | ------- | ----------- |
| `lead_ins` | `bool` | `false` | Read strong emphasis that opens a paragraph as its lead-in. A final period, inside or after the emphasis, belongs to the lead-in. |
| `lead_in_qualifiers` | `list[str]` | `[]` | Regular expressions of a qualifier written in parentheses after a lead-in, such as `draft` in `**Method** (draft).`. Each pattern matches the whole text between the parentheses, and its first group, if any, is the qualifier. |

The LaTeX writer writes a lead-in with the templates of `write.latex.paragraphs`. The reader leaves a text in parentheses as text when no pattern matches it.

```yaml
read:
  paragraphs:
    lead_ins: true
    lead_in_qualifiers: ["(draft|final)(?: version)?"]
```

### `read.inline`

Declares the marked spans, text between two occurrences of a marker such as `==text==`, and the reading of straight double quotes.

| Key | Type | Default | Description |
| --- | ---- | ------- | ----------- |
| `marked_spans` | `map[str, str]` | `{highlight: "=="}` | Name of each marked span mapped to its marker. Markers must be distinct. |
| `straight_quotes` | `bool` | `false` | Read a text between straight double quotes, `"text"`, as a quotation, which `write.latex.inline.quotation_template` writes. |

The reader records the name of each span. Each writer renders the span by its name, as `write.latex.inline.marked_spans` does. Longer markers are read before shorter ones. An empty map reads no marked span.

```yaml
read:
  inline:
    marked_spans:
      highlight: "=="
      underline: "++"
```

### `read.citations`

Controls the citation keys written in brackets without `@`, such as `[doe2020, roe2021]`.

| Key | Type | Default | Description |
| --- | ---- | ------- | ----------- |
| `bare_key_pattern` | `str \| null` | `null` | Regular expression of one key. When brackets hold keys that match it, separated by commas and not followed by `(`, the reader reads them as a citation group. |

The reader reads the citations of `[@key]` in every case, and the LaTeX writer writes both forms with `write.latex.citations`.

### `read.cross_references`

Declares the prefixes of direct target tokens, such as `@fig:results`.

| Key | Type | Default | Description |
| --- | ---- | ------- | ----------- |
| `prefixes` | `list[str]` | `[]` | Accepted target prefixes, without the leading `@` or trailing `:`. |

A token whose prefix is declared becomes a cross-reference to its full target, including the prefix. The writer renders it with `write.latex.cross_references.template`.

```yaml
read:
  cross_references:
    prefixes: [eq, fig, sec, tab]
```

### `read.code_blocks`

Declares the fence languages whose blocks hold raw TeX instead of code.

| Key | Type | Default | Description |
| --- | ---- | ------- | ----------- |
| `raw_tex_languages` | `list[str]` | `[]` | Fence languages, compared without case, whose contents the LaTeX writer emits as is. |

A raw TeX block also closes the environment of the heading before it.

```yaml
read:
  code_blocks:
    raw_tex_languages: [latex]
```

### `read.labels`

Controls the identifiers that the reader derives from heading texts and from the targets of internal links.

| Key | Type | Default | Description |
| --- | ---- | ------- | ----------- |
| `label_separator` | `str` | `"-"` | Character that replaces each run of non-alphanumeric characters in an identifier. |

An identifier is the text in lower case, with the separator in place of each run of other characters. The heading `## Some Section` and the link `[see](#Some Section)` both receive the identifier `some-section`.

### `read.wiki_links`

Controls the identifiers that the reader derives from the targets of wiki links.

| Key | Type | Default | Description |
| --- | ---- | ------- | ----------- |
| `label_separator` | `str` | `"-"` | Separator of the identifier of a wiki link target. |

```markdown
See [[My Note]] or [[My Note|alias]].
```

---

## LaTeX Writer Settings: `write.latex`

### `write.latex.headings`

Controls the sectioning commands of the heading levels and the environments that replace headings.

| Key | Type | Default | Description |
| --- | ---- | ------- | ----------- |
| `commands` | `map[int, str]` | `{1: section, 2: subsection, 3: subsubsection, 4: paragraph}` | Mapping from heading level, relative to `read.headings.anchor_level`, to LaTeX command name. |
| `fallback_command` | `str` | `"paragraph"` | LaTeX command for heading levels beyond the `commands` map. |
| `environments` | `map[str, str \| map]` | `{}` | Heading text mapped to a LaTeX environment: its name, or a mapping with `environment` and `title_template`. |

```yaml
write:
  latex:
    headings:
      commands:
        1: chapter
        2: section
        3: subsection
      fallback_command: subsubsection
      environments:
        Abstract: abstract
```

A mapped heading opens its environment without emitting a section command. The environment closes before the next heading, before a raw TeX block, or at the end of the document.

A heading environment takes one of two forms:

| Form | Opening command |
| --- | --- |
| a name, such as `Abstract: abstract` | `\begin{abstract}`, without an argument |
| a mapping with `environment` and `title_template` | the environment followed by the template, in which `{title}` stands for the converted heading text |

The mapping form lets one environment print the text of each heading that opens it. In the example below, the heading `Overview` opens `\begin{summarybox}[Overview]`. Without `title_template`, the mapping form opens the environment without an argument, as the name form does.

```yaml
write:
  latex:
    headings:
      environments:
        Abstract: abstract
        Overview:
          environment: summarybox
          title_template: "[{title}]"
```

### `write.latex.inline`

Controls inline formatting: bold, italic, code, line breaks, math, marked spans, and character handling.

| Key | Type | Default | Description |
| --- | ---- | ------- | ----------- |
| `bold_command` | `str` | `"textbf"` | LaTeX command for bold text. |
| `italic_command` | `str` | `"textit"` | LaTeX command for italic text. |
| `code_command` | `str` | `"texttt"` | LaTeX command for inline code. |
| `line_break_command` | `str` | `"newline"` | LaTeX command for hard line breaks. |
| `inline_math_template` | `str` | `"${content}$"` | Template wrapping inline math. |
| `marked_spans` | `map[str, str]` | `{highlight: "\\textbf{{{text}}}"}` | Name of each marked span, as `read.inline.marked_spans` declares it, mapped to its LaTeX template. `{text}` stands for the marked content. |
| `texttt_escape_map` | `map[str, str]` | *(see below)* | Character escape sequences inside `\texttt{}`. |
| `text_escape_map` | `map[str, str]` | *(see below)* | Character escape sequences of literal text. An empty map leaves literal text unescaped. |
| `character_normalization` | `list[list[str, str]]` | *(see below)* | Pairs `[source_char, replacement]` applied to literal text and to raw TeX. |
| `quotation_template` | `str` | ``"``{text}''"`` | Template of a quotation read by `read.inline.straight_quotes`. `{text}` stands for its content. |

When the writer settings give no template to the name of a marked span, the writer writes the content of the span alone.

Default `texttt_escape_map` entries:

| Character | Replacement |
| --------- | ----------- |
| `\` | `\textbackslash{}` |
| `{` | `\{` |
| `}` | `\}` |
| `#` | `\#` |
| `$` | `\$` |
| `%` | `\%` |
| `&` | `\&` |
| `_` | `\_` |
| `~` | `\textasciitilde{}` |
| `^` | `\textasciicircum{}` |

Default `text_escape_map` entries:

| Character | Replacement |
| --------- | ----------- |
| `#` | `\#` |
| `%` | `\%` |
| `&` | `\&` |

The generator escapes literal text: prose, headings, link texts, table cells and footnotes. The generator leaves raw TeX unchanged. Raw TeX is a command such as `\url{...}` together with its bracket and brace arguments, or one of the escapes `\(`, `\)`, `\[`, `\]`, `\,`, `\;`, `\:` and `\\`. Any other backslash before a punctuation character, such as `\%`, makes the character literal, and the generator escapes every special character of LaTeX in it. The other special characters of LaTeX stay unescaped by default, because prose written for LaTeX uses them in raw commands.

Default `character_normalization` entries normalize typographic Unicode characters (right single quotation mark, en-dash, ligatures) into LaTeX-safe equivalents.

```yaml
write:
  latex:
    inline:
      bold_command: textbf
      marked_spans:
        highlight: "\\hl{{{text}}}"
      inline_math_template: "${content}$"
```

### `write.latex.paragraphs`

Controls the lead-ins read by `read.paragraphs.lead_ins`. `{label}` stands for the label, without its final period, and `{qualifier}` for its qualifier.

| Key | Type | Default | Description |
| --- | ---- | ------- | ----------- |
| `lead_in_template` | `str` | `"\\textbf{{{label}.}} "` | Template of a lead-in without a qualifier. |
| `qualified_lead_in_template` | `str` | `"\\textbf{{{label}.}} ({qualifier}) "` | Template of a lead-in with a qualifier. |

The defaults keep the strong label with one final period, so that reading the lead-ins changes no output by itself.

```yaml
write:
  latex:
    paragraphs:
      lead_in_template: "\\lead{{{label}}} "
      qualified_lead_in_template: "\\lead[{qualifier}]{{{label}}} "
```

### `write.latex.links`

Controls how Markdown links map to LaTeX commands.

| Key | Type | Default | Description |
| --- | ---- | ------- | ----------- |
| `external_link_template` | `str` | `"\\href{url}{text}"` | Template for `[text](url)` links. |
| `url_only_template` | `str` | `"\\url{url}"` | Template for bare-URL links `[url](url)`. |
| `autolink_template` | `str` | `"\\url{url}"` | Template for autolinks `<url>`. |
| `internal_ref_template` | `str` | `"\\ref{{{label}}}"` | Template for `[text](#heading)` links, whose label is built as `write.latex.labels` states. |

All templates use `{url}`, `{text}`, or `{label}` as placeholders.

```yaml
write:
  latex:
    links:
      external_link_template: "\\href{url}{text}"
      internal_ref_template: "\\ref{{{label}}}"
```

### `write.latex.cross_references`

| Key | Type | Default | Description |
| --- | ---- | ------- | ----------- |
| `template` | `str` | `"\\ref{{{label}}}"` | LaTeX template for one target, whose full label, including its prefix, fills `{label}`. |

### `write.latex.citations`

Controls BibTeX citation rendering.

| Key | Type | Default | Description |
| --- | ---- | ------- | ----------- |
| `cite_template` | `str` | `"\\cite{{{keys}}}"` | Template for `[@key]` citations. `{keys}` expands to comma-separated cite keys. |
| `cite_with_locator_template` | `str` | `"\\cite[{locator}]{{{keys}}}"` | Template for `[@key, p. 12]` citations. `{locator}` expands to the page/locator string. |
| `separator` | `str` | `","` | Delimiter joining multiple keys inside one `\cite`. |
| `multi_cite_separator` | `str` | `" "` | Separator between independently grouped citations. |

```yaml
write:
  latex:
    citations:
      cite_template: "\\cite{{{keys}}}"
      cite_with_locator_template: "\\cite[{locator}]{{{keys}}}"
```

### `write.latex.footnotes`

Controls footnote rendering.

| Key | Type | Default | Description |
| --- | ---- | ------- | ----------- |
| `footnote_template` | `str` | `"\\footnote{{{text}}}"` | Template for `[^id]` footnotes. `{text}` expands to the footnote body. |

Footnote definitions follow standard Markdown syntax:

```markdown
Text with footnote.[^1]
[^1]: Footnote body text.
```

### `write.latex.images`

Controls image conversion to LaTeX figure environments.

| Key | Type | Default | Description |
| --- | ---- | ------- | ----------- |
| `path_prefix` | `str` | `"../figures-pdfs"` | Directory prefix prepended to image filenames. |
| `path_suffix` | `str` | `".pdf"` | Extension appended to image filenames. |
| `width_unit` | `str` | `"\\htmlpx"` | LaTeX unit for width values. |
| `include_command` | `str` | `"\\includegraphics"` | LaTeX command for including images. |
| `block_template` | `str` | *(center environment)* | Full LaTeX block template. Placeholders: `{include_command}`, `{width}`, `{unit}`, `{path_prefix}`, `{source}`, `{path_suffix}`. |
| `base_dir` | `str \| null` | `null` | Base directory for resolving the included files when `validate_paths` is enabled. |
| `validate_paths` | `bool` | `false` | Emit a warning when an included file, `path_prefix/source` followed by `path_suffix`, does not exist on disk. |

```yaml
write:
  latex:
    images:
      path_prefix: ./figures
      path_suffix: .pdf
      validate_paths: true
      base_dir: .
```

### `write.latex.lists`

Controls list environment names.

| Key | Type | Default | Description |
| --- | ---- | ------- | ----------- |
| `unordered_environment` | `str` | `"itemize"` | LaTeX environment for unordered lists. |
| `ordered_environment` | `str` | `"enumerate"` | LaTeX environment for ordered lists. |

### `write.latex.code_blocks`

Controls fenced code block rendering.

| Key | Type | Default | Description |
| --- | ---- | ------- | ----------- |
| `environment` | `str` | `"lstlisting"` | LaTeX environment wrapping code blocks. |
| `options_template` | `str \| null` | `null` | Optional template for environment options. `{language}` is replaced with the fence language tag. |

A block in a language of `read.code_blocks.raw_tex_languages` is raw TeX, which no environment wraps.

```yaml
write:
  latex:
    code_blocks:
      environment: lstlisting
      options_template: "language={language}"
```

### `write.latex.horizontal_rule`

Controls thematic-break rendering.

| Key | Type | Default | Description |
| --- | ---- | ------- | ----------- |
| `template` | `str` | `"\\hrule"` | LaTeX command emitted for `---` rules. |

```yaml
write:
  latex:
    horizontal_rule:
      template: "\\hrule"
```

### `write.latex.callouts`

Controls conversion of Markdown blockquote callouts (`> [!type]`) to LaTeX environments.

| Key | Type | Default | Description |
| --- | ---- | ------- | ----------- |
| `environment_map` | `map[str, str]` | `{}` | Explicit mapping from callout type to LaTeX environment name, looked up with the normalized type, then with the type as written. |
| `default_environment_template` | `str` | `"{type}box"` | Fallback template for unmapped types. `{type}` expands to the normalized callout type. |
| `title_template` | `str \| null` | `"[{title}]"` | Template for the optional argument passed to the environment. Set to `null` to suppress titles. |
| `type_normalization` | `str` | `"lower"` | Case normalization for callout types: `"lower"`, `"upper"`, or `"none"`. |

```yaml
write:
  latex:
    callouts:
      environment_map:
        note: notebox
        warning: warningbox
      default_environment_template: "{type}box"
      title_template: "[{title}]"
```

### `write.latex.quotations`

Controls the quotations that are not callouts, such as `> A quoted line.`.

| Key | Type | Default | Description |
| --- | ---- | ------- | ----------- |
| `environment` | `str` | `"quote"` | LaTeX environment enclosing the blocks of a quotation. |

### `write.latex.tables`

Controls table rendering.

| Key | Type | Default | Description |
| --- | ---- | ------- | ----------- |
| `environment` | `str` | `"tabular"` | LaTeX environment for tables. |
| `include_hlines` | `bool` | `true` | Insert `\hline` between rows. |
| `multicolumn_align` | `str` | `"c"` | Alignment for `\multicolumn{}` cells. |
| `multirow_command` | `str` | `"multirow"` | LaTeX command for row-spanning cells. |

Column and row spans use inline markers:

```markdown
| A | B | C |
|---|---|---|
| Span{col=2} | X |
```

### `write.latex.math`

Controls math block rendering.

| Key | Type | Default | Description |
| --- | ---- | ------- | ----------- |
| `block_style` | `str` | `"dollars"` | Display-math delimiter style: `"dollars"` (`$$...$$`) or `"brackets"` (`\[...\]`). |
| `label_template` | `str` | `"\\label{{{label}}}"` | LaTeX template used when a closing display delimiter carries `{#label}`. |

```yaml
write:
  latex:
    math:
      block_style: brackets
```

### `write.latex.labels`

Controls the labels written after headings and the labels of internal links.

| Key | Type | Default | Description |
| --- | ---- | ------- | ----------- |
| `auto_label_headings` | `bool` | `false` | Emit a `\label{}` after each heading. |
| `label_template` | `str` | `"\\label{{{label}}}"` | LaTeX template for labels. |
| `label_prefix` | `str` | `""` | Text prepended as is to each identifier, separator included, such as `sec-`. |

The reader derives an identifier from each heading, and the writer prepends `label_prefix` to the identifier to form the label. With the settings below, `## Some Section` receives `\label{sec-some-section}`, and `[see](#Some Section)` becomes `\ref{sec-some-section}`.

```yaml
write:
  latex:
    labels:
      auto_label_headings: true
      label_prefix: sec-
```

### `write.latex.wiki_links`

Controls the templates of wiki links, which receive the identifier of the target.

| Key | Type | Default | Description |
| --- | ---- | ------- | ----------- |
| `link_template` | `str` | `"\\ref{{{label}}}"` | LaTeX template for `[[Target]]` links. |
| `alias_template` | `str` | `"\\ref{{{label}}}"` | LaTeX template for `[[Target\|alias]]` links. |

### `write.latex.substitutions`

Lists regular-expression substitutions applied, in order, to the converted LaTeX of each document. Each substitution reads the output of the previous one, so a later pattern can rely on an earlier rewrite. The substitutions cover a convention of the source that no other rule expresses, such as a run-in label or a citation syntax.

| Key | Type | Default | Description |
| --- | ---- | ------- | ----------- |
| `pattern` | `str` | Required | Python regular expression, compiled when the configuration is read. Inline flags such as `(?m)` set its mode. |
| `replacement` | `str` | Required | Replacement string, in which `\1` or `\g<name>` refers to a group of the pattern. |

```yaml
write:
  latex:
    substitutions:
      - pattern: '(?m)^\\textbf\{(.+?)\.\}\s*'
        replacement: '\\lead{\1} '
```

A chapter that declares `substitutions` replaces the global list, since lists are not merged. An invalid pattern stops the conversion before any file is written.

---

### `write.latex.assembly`

Controls the main LaTeX file, which inputs the chapter files into a template. This group belongs to the spec alone. When a chapter or a settings file of `convert-file` sets it, the conversion stops with an error.

| Key | Type | Default | Description |
| --- | ---- | ------- | ----------- |
| `template` | `str` | none | Path, relative to the spec folder, of a LaTeX template that contains the `{{content}}` placeholder. |
| `main_output` | `str` | `<output_dir>/main.tex` when `template` is set | Path of the main file, relative to `output_dir`. |
| `bibliography` | `str \| list` | none | Bibliography snippet inserted as `{{bibliography}}`. A list of strings is joined by newlines. |
| `template_vars` | `map` | `{}` | Extra key-value pairs available as `{{key}}` placeholders. |
| `document_font` | `str` | `"\\renewcommand{\\familydefault}{\\sfdefault}"` | LaTeX command setting the default document font, inserted as `{{document_font}}`. |
| `callout_title_font` | `str` | `"\\sffamily\\bfseries"` | LaTeX font command for callout title text, inserted as `{{callout_title_font}}`. |
| `callout_body_font` | `str` | `"\\sffamily"` | LaTeX font command for callout body text, inserted as `{{callout_body_font}}`. |

The spec-level keys `title`, `author` and `date` describe the document, not its LaTeX form, so they stay outside `write`. The template receives them as `{{title}}`, `{{author}}` and `{{date}}`.

```yaml
title: Lecture Notes
write:
  latex:
    assembly:
      template: ./templates/main.tex
      main_output: main.tex
      bibliography: "\\bibliography{refs}"
      document_font: "\\renewcommand{\\familydefault}{\\sfdefault}"
```

Metaplasmos ships a default callouts style file and icons under `metaplasmos/latex/`. The `metaplasmos-callouts.sty` file and the `icons/` folder must be available to LaTeX at compile time (e.g., alongside `main.tex` or on the LaTeX search path).

---

## Markdown Writer Settings: `write.markdown`

The Markdown writer produces Obsidian Markdown, the dialect of the reader. A document read, written and read again therefore yields the same regions. Each link keeps its syntax: a Markdown link stays a Markdown link, and a wikilink stays a wikilink. Spec builds write LaTeX; the Markdown writer serves `convert-file --to markdown` and the Python API.

| Key | Type | Default | Description |
| --- | ---- | ------- | ----------- |
| `headings.anchor_level` | `int` | `1` | Number of `#` written for level 1 of the model; set it to `read.headings.anchor_level` to write the source levels back. |
| `inline.marked_spans` | `map[str, str]` | `{highlight: "=="}` | Marker written around each marked span, by the name that `read.inline.marked_spans` gives it. |
| `code_blocks.raw_tex_language` | `str` | `"latex"` | Fence language of a raw TeX block, one of `read.code_blocks.raw_tex_languages`. |

```yaml
write:
  markdown:
    headings:
      anchor_level: 2
```
