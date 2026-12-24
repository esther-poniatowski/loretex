# Design assessment

This page holds the evidence behind [the decision on the shared document model](../adr/0001-shared-document-model.md) and [the decision on the tool name](../adr/0002-tool-name.md): each measurement, its method and its result. The measurements ran on 2026-12-24 against the following versions:

- Loretex at commit `f4eb1b6`;
- Pandoc 3.9.0.2 and Pandoc 3.2;
- the Merismos package 0.1.0 installed in the measuring environment, with the conformance cases of the Merismos repository at commit `59228fd`, a commit that declares version 0.2.0;
- `markdown-it-py` 4.2.0.

> [!NOTE] Provenance of the consumer measurements
> The consumers are six specifications in a private repository, and the six together produce 20 LaTeX files; four of them belong to documents that stay pinned to an earlier commit. This page reports only counts and classes of difference from them; no name, path or text of a consumer appears here.

## Constructs used by the consumers

A census counted, with regular expressions over the Markdown sources of the six specifications, each construct that a reader must handle. The totals below cover the six sources together.

| Construct | Occurrences |
| --- | --- |
| single `$` delimiters of inline mathematics | 370 |
| LaTeX commands written in the source, mathematics included | 249 |
| list items | 133 |
| bold spans | 81 |
| headings | 56 |
| em dashes | 26 |
| citations by bracketed key, matched by a consumer substitution | 21 |
| non-breaking spaces | 19 |
| `$$` delimiters of display mathematics | 16 |
| Markdown links | 16 |
| Pandoc-style citations `[@key]` | 10 |
| prefixed cross-references such as `@eq:label` | 10 |
| fenced code delimiters | 4 |
| marks `==text==` | 3 |
| horizontal rules | 2 |
| `%` or `&` in prose | 0 |
| `\[` delimiters of display mathematics | 0 |
| wikilinks | 0 |
| callouts | 0 |
| quotations | 0 |
| tables | 0 |
| HTML images | 0 |
| footnotes | 0 |

Therefore, the sources exercise 12 of the 17 settings groups of the [configuration](../guide/configuration.md). The five groups marked absent in the [settings table](#^settings-table) appear in no source, so the consumer outputs cannot test them, and public fixtures must cover them.

## Pandoc on the current settings

**Prototype.** The Pandoc route that came closest to the consumer outputs combines three parts:

- Pandoc, reading with the `markdown` reader and the extensions `+mark+tex_math_single_backslash+wikilinks_title_after_pipe-smart-auto_identifiers-implicit_figures`, and writing LaTeX with `--wrap=preserve`;
- a Lua filter of 380 lines, applying the `conversion` block of each chapter;
- a Python host, reusing the specification code of Loretex and applying the consumer substitutions after Pandoc, since Lua patterns cannot express Python regular expressions.

The Pandoc 3.9.0.2 executable measures 273,136,768 bytes.

Each row of the settings table covers one group of the configuration: ^settings-table

| Settings group | Exercised | Realized by | Cost |
| --- | --- | --- | --- |
| `headings` | yes | filter | the filter writes every heading, its environment and the first-heading file itself; `--shift-heading-level-by` covers only the standard section levels |
| `inline` | yes | filter | the `mark` extension reads `==`, and no reader extension reads another marker string; character normalization needs its own pass over runs of text |
| `links` | yes | native writer | the native form coincides with the default template; another template needs a filter rule |
| `cross_references` | yes | filter | Pandoc reads `@eq:label` as a citation, and the filter turns the citation back into a reference |
| `citations` | yes | filter | without a bibliography, Pandoc keeps a citation literal or, under `--natbib`, writes `\citet` |
| `footnotes` | absent | native writer | untested |
| `images` | absent | a filter rule, unwritten | HTML `<img>` needs a filter |
| `lists` | yes | filter | the native writer emits `\tightlist` |
| `code_blocks` | yes | filter | the native writer highlights a fenced `latex` block instead of passing it through |
| `horizontal_rule` | yes | filter | the template replaces the native rule |
| `callouts` | absent | a filter rule, unwritten | a titled Obsidian callout stays a quotation; the `alerts` extension reads only the untitled GitHub form |
| `tables` | absent | a filter rule, unwritten | cell spans need a filter |
| `parsing` | yes | native reader | none |
| `math` | yes | filter | the native writer emits `\[...\]` without labels, and loses `\[` unless `tex_math_single_backslash` is on |
| `labels` | yes | filter | Pandoc identifiers follow their own slug rule, so the filter disables them and slugs itself |
| `wiki_links` | absent | reader extension | untested |
| `substitutions` | yes | Python host | runs on the LaTeX string, as in Loretex |

**Comparison method.** A script compares each pair of output files line by line. The script reports 22 differing lines on a pair known to differ and 0 on a file compared with itself, so a zero count is a result and not a silent failure.

**Result.** The final prototype reproduces the 20 output files except 16 lines, and each of the 16 differs only by trailing spaces. Loretex keeps the trailing spaces of the source, whereas the Pandoc reader drops them, so no filter can restore them. LaTeX ignores a trailing space at the end of a line. The assessment built no PDF from either output, so the agreement of the rendered pages rests on that property of LaTeX alone. A second run with Pandoc 3.2 and the same filter gives the same 16 lines. A consumer source changed during the session, so each run was compared with a Loretex baseline converted from the same sources.

**Behaviors reversed by the filter.** Building the prototype exposed four classes of difference between the Pandoc output and the Loretex output:

- **bracket escaping**: the writer escapes `[` as `{[}`, and 19 citations stayed plain text because a consumer substitution matches bracketed keys;
- **apostrophe escaping**: without the `smart` extension, the writer emits `\textquotesingle{}`;
- **smart typography**: with the `smart` extension, the reader inserts `~` after abbreviations;
- **equation labels**: a label `{#eq:label}` after `$$` was lost.

The filter writes brackets and apostrophes raw, keeps `smart` off and accepts a space before an equation label. The first two rules undo the escaping of the writer, an escaping absent from Loretex. Therefore, a Pandoc route preserves the coupling of the consumer substitutions to unescaped LaTeX, instead of removing it.

## Agreement with Obsidian

**Method.** Merismos records 55 Markdown conformance cases, each with the regions shown by Obsidian 1.15.0 for its text. Each reader turns its own result into the multiset of pairs (kind, content) for the following kinds:

- frontmatter;
- code blocks, fenced and indented merged;
- inline code;
- inline mathematics and display mathematics;
- headings, by level;
- quotations;
- link destinations.

A case agrees when the two multisets are equal. Read through the same normalization, Merismos agrees on 55 of 55 cases, and this result validates the normalization.

| Reader | Cases agreeing with Obsidian |
| --- | --- |
| Merismos 0.1.0 | 55 of 55 |
| Pandoc `markdown` with the prototype extensions | 42 of 55 |
| `markdown-it-py` 4.2.0 with the plugins `front_matter`, `dollarmath` and `footnote` | 39 of 55 |
| Pandoc `commonmark_x` with wikilinks | 38 of 55 |
| Loretex parser and inline rules | 31 of 55 |

The failures of Loretex and of Pandoc `markdown` fall into four classes:

| Failure class | Loretex | Pandoc `markdown` |
| --- | --- | --- |
| mathematics delimiters, such as a space next to `$` or an unclosed `$$` | 6 | 5 |
| code spans: backtick runs and precedence over links | 6 | 2 |
| links and wikilinks: titles, escapes and brackets | 7 | 2 |
| block structure, such as an unclosed fence or a lazy continuation line | 5 | 4 |
| total | 24 | 13 |

The check of `markdown-it-py` loads no wikilink plugin, and 7 of its 16 failing cases contain a wikilink.

## Overlap with Merismos

Merismos segments a Markdown source into regions of 11 kinds: ^merismos-kinds

- frontmatter;
- fenced code and indented code;
- inline code;
- display mathematics and inline mathematics;
- headings;
- quotations, callouts included;
- links, embeds included, with their link text and link destinations.

With regular expressions of their own, the parser and the inline rules of Loretex recognize all of these kinds except indented code. The files `parser.py` and `inline.py` hold 784 lines together. This duplicate reading is a row of the [coupling map](#^coupling-map), and the 24 failures of Loretex above are the cases in which that reading departs from Obsidian.

Merismos serves the tools that check texts. None of these tools needs the constructs read only by a converter, such as emphasis and citations, so these constructs stay with the reader of the converter.

Lists and paragraphs are a boundary case. Merismos already tracks them in its block scanner, and Hermeneia parses them with its own block parser, so two readers of these kinds exist. Whether Merismos exposes them as kinds of a new contract version is a question for the owner of Merismos.

The code of Merismos that extracts prose strings from YAML files does not serve the converter. The owner of a record hands Markdown to the converter, so offsets into the YAML serve only the checkers.

## Coupling map

Each row is a coupling in the sense of a change in one unit that forces a change in another without a declared interface. ^coupling-map

| Coupling | Form | Status | Structure that removes it |
| --- | --- | --- | --- |
| **raw inline content**: a paragraph holds a Markdown string, rewritten into LaTeX by `InlineTransformer` | algorithm: every new writer parses inline Markdown again | accidental | inline nodes in the model |
| **string visitors**: every visitor method returns `str` | type: the model serves text-producing writers only | accidental | generic visitors |
| **mixed settings**: one configuration holds the reading settings and the LaTeX templates | meaning: a Markdown writer would read LaTeX templates | accidental | separate reader and writer settings |
| **output substitutions**: consumer regular expressions match the exact LaTeX that the writer emits | value, across repositories | partly forced, since the consumer sources are frozen | consumer conventions read into typed nodes |
| **duplicate reading**: Loretex, Merismos and any third reader each read the same Markdown syntax | algorithm: 31 of 55 cases for Loretex | accidental | a reader on Merismos |
| **unescaped prose**: `%`, `&`, `#` and `_` in prose reach LaTeX raw | latent defect: a `%` or `&` in prose breaks the build; no consumer source holds one | accidental | escaped text nodes and raw-TeX nodes |
| **global registry**: a module-level registry holds the transforms | shared mutable state | accidental | a registry passed as an instance |

## Criteria and scores

The source column names the origin of each criterion: a design principle, the quality stated in the brief, or a class of findings. The rows run in weight order, and the comparison of the candidates scores migration cost last. ^criteria

| Criterion | Measure | Source | Driver in the decision record |
| --- | --- | --- | --- |
| removed couplings | rows of the coupling map that disappear | separation of concerns, modularity | decoupling and extensibility |
| one reading of Markdown | cases agreeing with Obsidian | the duplicate reading | reading correctness |
| one reader or writer per format | units added by a new format | modularity, flexibility | decoupling and extensibility |
| consumer agnosticism | no schema of a consumer in the converter, pass or fail | reusability | a constraint of every option |
| robustness | escaped prose, recoverable errors | robustness | reading correctness |
| flexibility | formats and transforms admitted by the structure | flexibility | decoupling and extensibility |
| configurability | vocabularies of settings | configurability | none; scored here only |
| testability | in-process tests on public fixtures | testability | testability |
| user-friendliness | installation with the Python environment | user-friendliness | dependency cost |
| dependency cost | size, pinning and release cycle of each new dependency | the external executable | dependency cost |
| migration cost | work, and risk to the consumer outputs | the output substitutions | migration cost |

The candidates are those of the [considered options](../adr/0001-shared-document-model.md), numbered as there. Scores run from `--` (worst) to `++` (best). ^criterion-scores

| Criterion | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| removed couplings | `--` | `-` | `+` | `+` | `+` | `+` | `+`, output substitutions worse | `+` |
| one reading of Markdown | `--` (31) | `--` (31) | `-` | `++` (55) | `++` | `-` (39) | `-` (42) | as its reader |
| one reader or writer per format | `--` | `-` | `++` | `++` | `++` | `++` | `+`, LaTeX and Obsidian Markdown need custom code | `++` |
| consumer agnosticism | pass | pass | pass | pass | pass | pass | pass | pass |
| robustness | `-` | `+` | `+` | `++` | `++` | `+` | `+`, escaping reversed | `+` |
| flexibility | `-` | `-` | `+` | `+` | `+` | `+` | `++`, formats and Lua transforms | `++` |
| configurability | `+` | `+` | `+` | `+` | `+` | `+` | `0`, two vocabularies of options | `+` |
| testability | `0` | `+` | `+` | `++`, inherited cases | `++` | `+` | `-`, Lua through a subprocess | `+` |
| user-friendliness | `+` | `+` | `+` | `+` | `+` | `+` | `-`, an executable of 273 megabytes | `+` |
| dependency cost | `++` | `++` | `++` | `+`, same ecosystem | `0`, contract change for three consumers of Merismos | `+` | `--`, external executable pinned apart from the Python environment | `+` |
| migration cost | `++` | `+` | `-` | `-` | `--` | `-` | `-` | `--` |

Each candidate other than option 4 wins under a condition that no consumer meets today:

- **Pandoc end to end** wins when formats beyond LaTeX and Markdown, such as HTML or Word documents, are needed and the consumers accept the Pandoc dialect and its LaTeX forms.
- **Pandoc AST as model** wins when another tool needs Pandoc interchange now.
- **Merismos full reader** wins when Hermeneia replaces its own block parser with Merismos, so that the new kinds serve a checker.
- **Markdown interchange** wins while LaTeX stays the only rendered format; even then, escaping prose requires inline nodes.
- **A separate model package** combines with any candidate as an axis, and it wins when a tool appears that produces the model instead of Markdown.

## Name scan and rename sites

**Name scan.** ^name-scan

A case-insensitive search for the stem of each candidate name ran over the folder of the ecosystem repositories, with the folders `.git` excluded. Outside the pages written for this decision, no file holds any candidate stem. The same search finds the control stems `anagraph` in 719 files and `ekphras` in 424 files, so a zero count is a result.

| Candidate | Greek source and meaning | Hits of the stem |
| --- | --- | --- |
| Metaplasmos | μεταπλασμός, a change of form while the substance stays | 0 |
| Metaphrasis | μετάφρασις, rendering into another form of expression | 0; shares `-phrasis` with Ekphrasis |
| Metagraphe | μεταγραφή, transcription | 0; shares `-graphe` with Anagraphe |
| Antigraphon | ἀντίγραφον, a copy | 0; names the copy, not the conversion |
| Diaskeue | διασκευή, adaptation of a text | 0; implies editing the content |
| Metagoge | μεταγωγή, transfer | 0; names a transfer, not a change of form |

**Rename sites.** ^rename-sites

The consumers call the command `loretex` from 6 build configurations and name 6 specification files `loretex.yml`. Three consumer environments with their lock files and one development environment pin the package, and four workspace registries name it. One toolchain rule names it in three passages, and three guide or rule pages name it. The toolchain rule already lets a consumer with an earlier pin keep the old name until the consumer raises its pin. No consumer imports the Python package `loretex` or loads the packaged style `loretex-callouts.sty`.
