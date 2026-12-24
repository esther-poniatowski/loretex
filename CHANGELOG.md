# Changelog

All notable changes to this project will be documented in this file.

The format is based on Keep a Changelog, and this project adheres to Semantic Versioning.

## [Unreleased]

The command line follows the workspace [command-line conventions](https://github.com/esther-poniatowski/keystone/blob/main/docs/internals/cli-conventions.md).

### Added
- A heading mapped in `headings.environments` can pass its text to its environment. The mapping form `{environment: <name>, title_template: <template>}` opens the environment followed by the template, in which `{title}` stands for the converted heading. The name form keeps opening the environment without an argument.
- `metaplasmos convert --force` and `metaplasmos convert-file --force` allow an output to overwrite an input of the conversion. Without `--force`, an output that names the Markdown source, the spec, the template or the `--config` file stops the command with status 2 and an error naming the file, before any file is written.
- Inline nodes in the document model: `Text`, `RawInline`, `Code`, `Math`, `LineBreak`, `Strong`, `Emphasis`, `MarkedSpan`, `Link`, `Citation`, `CrossReference`, `Footnote` and `WikiLink`, read by `InlineParser`. `NodeVisitor` is generic in the return type of its visit methods.
- `inline.text_escape_map` escapes the special characters of literal text; its default escapes `#`, `%` and `&`.
- The blocks `read` and `write.latex` of a spec, of a chapter and of the settings file of `convert-file -c`. `read` holds the reader settings: `parsing`, `headings.anchor_level`, `headings.drop_first_heading`, `inline.marked_spans`, `cross_references.prefixes`, `code_blocks.raw_tex_languages` and the label separators. `write.latex` holds the settings of the LaTeX writer. `ReadConfig` and `LaTeXConfig` model the two blocks, and `ConversionConfig` holds both.
- The group `write.latex.assembly` of a spec holds the keys of the main LaTeX file: `template`, `main_output`, `bibliography`, `template_vars` and the three font keys. `title`, `author` and `date` stay at the top level.
- The Markdown reader takes the front matter, headings, code blocks, code spans, formulas, quotations, links and wikilinks from the regions of Merismos, under the contract `merismos:span-kinds@1`, and agrees with Obsidian on its 55 conformance cases. The dependency `merismos>=0.2,<1` installs from its repository.
- `BlockQuote` and the group `write.latex.quotations` for the quotations that are not callouts; `Document.front_matter`; `Math.display`; the `embed` flag of `Link` and `WikiLink`; `Text.literal` for escaped characters.
- `MarkdownWriter` writes the document model as Obsidian Markdown. The reader reads the written Markdown back into the same regions, and each link keeps its syntax. `convert_string`, `convert_file` and `metaplasmos convert-file --to markdown` produce it, under the block `write.markdown`. `Footnote.key` and `Document.dropped_heading` let the writer write footnote definitions and a dropped first heading back.
- Three conventions read into typed nodes, each off by default: the lead-in of a paragraph (`read.paragraphs`, written with `write.latex.paragraphs`), straight double quotes (`read.inline.straight_quotes`, written with `write.latex.inline.quotation_template`), and citation keys without `@` (`read.citations.bare_key_pattern`). They replace the regular-expression substitutions that write these conventions, with the same output.
- The script `scripts/migrate_spec.py` rewrites a spec of the former format into the blocks `read` and `write`, with the same output.
- Tests of output parity: one fixture per settings group, and the script `scripts/parity.py`. The script compares the output for real specifications with the output of a pinned commit.

### Changed
- The tool takes the name Metaplasmos, which names a change of form while the substance stays, since LaTeX is now one writer among others: the Python package `metaplasmos`, the command `metaplasmos`, the environment `metaplasmos`, the style file `metaplasmos-callouts.sty` with its macros and colors, and the repository. No alias keeps the former name `loretex`.
- The characters `#`, `%` and `&` of prose, headings, link texts, table cells and footnotes reach LaTeX escaped. Raw TeX, such as `\%` or `\url{...}`, stays unchanged.
- `Paragraph`, `Section`, `Callout` and `Table` hold inline nodes instead of Markdown strings. `Section.text` keeps the heading as written, and `TableCell` carries the column and row spans. The parser reads the spans in place of the generator.
- `LaTeXGenerator.render_inline(text)` is replaced by `render_inlines(nodes)`, and `MarkdownParser.parse` accepts the `InlineParser` that reads the text of the blocks.
- The reader derives the identifiers of headings, internal links and wiki links, and records the first heading as the document title. Heading levels in the model are relative to the anchor.
- `write.latex.labels.label_prefix` is prepended as is: a former prefix `sec` with separator `-` is now written `sec-`.
- A marked span is declared by name: `read.inline.marked_spans` maps each name to its marker, and `write.latex.inline.marked_spans` maps each name to its template.
- `metaplasmos convert-file --anchor` overrides the anchor of the settings file, and the option has no default of its own.
- The reading follows Obsidian in each case where the former reading differed from it:
  - quotations write a `quote` environment instead of losing their markers;
  - fences open with backticks or tildes and any info string, an unclosed fence or display formula runs to the end of its container instead of stopping the conversion, and a line indented by four spaces after a blank line is code;
  - headings drop their closing run of `#`, and up to three spaces may precede the marker;
  - code spans take runs of backticks; links drop their title, accept a destination in angle brackets and read no destination with spaces; a pipe inside a code span, a formula or a link splits no table cell;
  - callouts accept a fold sign and lazy continuation lines; `* * *` is a horizontal rule;
  - a backslash before a punctuation character makes it literal, as `\*` does, except the TeX commands `\(`, `\)`, `\[`, `\]`, `\,`, `\;`, `\:` and `\\`, which stay raw TeX;
  - emphasis may surround a formula, marked spans may hold code spans, and footnotes read code spans, formulas and links;
  - a link to `#My%20Title` decodes its target before the identifier is derived.
- `metaplasmos --help` states the purpose of the command.
- `metaplasmos convert-file` names its output file `--output` (short form `-o`), the name that the conventions reserve for one output file. The former name `--out` is no longer accepted.
- An absent `--spec`, `--config` or input file, an invalid spec and an invalid conversion config stop the command with status 2 and a message, instead of a traceback.

### Removed
- The block `conversion` and its aliases `rules` and `options`, the top-level and chapter key `anchor_level`, the group aliases `list` and `code-blocks`, the string form of `horizontal_rule`, and `has_anchor_override`. A spec that holds them stops with an error naming the key.
- The top-level keys `template`, `main_output`, `bibliography`, `template_vars`, `document_font`, `callout_title_font` and `callout_body_font`, replaced by the group `write.latex.assembly`.
- `headings.emit_first`, replaced by `read.headings.drop_first_heading` with the opposite value, and `code_blocks.passthrough_languages`, replaced by `read.code_blocks.raw_tex_languages`.
- `InvalidCodeFenceError` and `InvalidMathBlockError` are no longer raised by the reader, since an unclosed fence or formula runs to the end of its container.
- `InlineTransformer`, and the `inline_transformer` argument of `LaTeXGenerator`. The inline parser and the generator replace them.

## [0.1.0] - 2026-02-03

### Added
- Full Markdown → LaTeX conversion engine with AST, inline rules, and generator.
- Configurable rules for headings, callouts, lists, tables, images, links, citations, footnotes, wiki links, and math.
- YAML spec pipeline for batch conversion.
- Template-based `main.tex` assembly with placeholders.
- Transform registry/pipeline for extensibility.
- Docs with usage examples and architecture overview.
- Spec validation with friendly errors.

