# ADR 0001: Shared document model

**Status**: Accepted, 2026-12-24; amended 2026-12-24 (steps S2 and S6)

---

## Problem Statement

Loretex converts Markdown into LaTeX through one parser and one generator. A planned consumer composes reports from structured records and needs Markdown and LaTeX output of the same content. If each pair of formats receives its own module, the number of modules grows with the product of the input and output formats. Then, a module from records to LaTeX repeats the code that maps records to Markdown and the code that writes LaTeX from Markdown. A shared document model removes the pairs: a *reader* builds the model from one input format, a *writer* produces one output format from the model, and a *transform* maps a model to a model.

The current model cannot serve a second writer. A paragraph holds its content as a raw Markdown string, `InlineTransformer` rewrites that string into LaTeX with regular expressions, and every visitor method returns a string. Pandoc already models the content of paragraphs and ships many writers, so it is the reference alternative.

One constraint binds every option: the converter stays agnostic of its consumers. The owner of a record projects the record into a document: the owner selects, groups and numbers the parts of the document, and hands Markdown or the model to the converter. No code of the converter depends on the schema of a consumer.

**Questions to be addressed**:

1. Which structure carries the shared model: a typed model owned by Loretex, Pandoc, or another reader?
2. Which component reads Obsidian Markdown into that model?
3. In which order can the structure change while the output of the consumer specifications stays unchanged?

---

## Decision Drivers

Each driver groups criteria of the design assessment, and the [criteria table](../internals/design-assessment.md#^criteria) names the driver of each criterion.

- **Decoupling and extensibility**: a new output format adds one writer and changes no reader, and each coupling of the [coupling map](../internals/design-assessment.md#^coupling-map) disappears or receives a declared interface.
- **Reading correctness**: the reader agrees with Obsidian on the 55 conformance cases of Merismos, and prose text reaches LaTeX escaped.
- **Testability**: public fixtures test each reader, writer and transform in process, without a subprocess.
- **Dependency cost**: each new dependency installs and pins with the Python environment of the package.
- **Migration cost**: each step leaves zero differing lines in the output of the consumer specifications, or lists each change of output for the maintainers to approve.

---

## Considered Options

The options differ in the owner of the model, the reader of Markdown and the writers.

1. **Current structure**: the parser builds 11 block node classes, paragraphs keep raw Markdown, and `LaTeXGenerator` is the only writer.
2. **Markdown interchange**: Markdown is the only exchange format between tools; the model stays private to the LaTeX path.
3. **Own model, own reader**: a typed model with inline nodes and generic visitors, read by a Markdown reader written in Loretex.
4. **Own model, Merismos reader**: the typed model of option 3, read by a Markdown reader built on the regions returned by Merismos for the 11 kinds defined by Merismos.
5. **Merismos full reader**: Merismos grows kinds for every construct of the model, including the constructs that only a converter reads.
6. **markdown-it-py reader**: the typed model of option 3, read from the token stream of `markdown-it-py` with its plugins.
7. **Pandoc end to end**: Pandoc reads and writes the documents, and a Lua filter applies the settings between the two steps. A Python host handles the specifications and chapters.
8. **Pandoc AST as model**: the model adopts the JSON format of the abstract syntax tree (AST) of Pandoc, with readers and writers in Python.

Further design axes combine with any option instead of competing with it:

- a separate package for the model;
- a Markdown writer placed with the owner of the records;
- consumer conventions read into typed nodes.

Merismos as the host of the model is excluded, because its audience is the tools that check texts.

---

## Analysis of Options

### Individual Assessment

1. **Current structure**
   - Pros:
     - migration cost: the structure stays;
     - dependency cost: the package gains no dependency.
   - Cons:
     - decoupling and extensibility: every coupling of the coupling map stays, and each new pair of formats needs its own module;
     - reading correctness: the parser agrees with Obsidian on 31 of 55 cases.

2. **Markdown interchange**
   - Pros:
     - migration cost: the smallest change for a consumer that needs only LaTeX.
   - Cons:
     - reading correctness: escaping prose text requires inline nodes, so this option converges on option 4 without its Markdown writer.

3. **Own model, own reader**
   - Pros:
     - decoupling and extensibility: one reader and one writer per format.
   - Cons:
     - reading correctness: the converter writes its reading of the syntax again, while Merismos already reads its edge cases in agreement with Obsidian, so two readings remain.

4. **Own model, Merismos reader**
   - Pros:
     - decoupling and extensibility: removes every accidental coupling of the coupling map;
     - testability: inherits the 55 conformance cases as tests;
     - dependency cost: Merismos is a Python package of the same ecosystem.
   - Cons:
     - reading correctness: the reader still recognizes the constructs outside the Merismos kinds, such as lists and tables, with a reading of its own.

5. **Merismos full reader**
   - Pros:
     - reading correctness: one reading of every construct.
   - Cons:
     - dependency cost: the contract of Merismos changes for its three consumers, and the new kinds serve no tool that checks texts.

6. **markdown-it-py reader**
   - Pros:
     - dependency cost: a maintained standard reader.
   - Cons:
     - reading correctness: agrees with Obsidian on 39 of 55 cases; 7 of its 16 failures concern wikilinks, and no plugin reads wikilinks.

7. **Pandoc end to end**
   - Pros:
     - decoupling and extensibility: many output formats, and Lua transforms.
   - Cons:
     - reading correctness: agrees with Obsidian on 42 of 55 cases;
     - decoupling and extensibility: matching the consumer outputs required a filter that renders most block types itself and reverses the escaping of the writer;
     - dependency cost: an external executable of 273 megabytes, pinned apart from the Python environment;
     - additional disadvantage: two vocabularies of options, those of Pandoc and those of the settings.

8. **Pandoc AST as model**
   - Pros:
     - decoupling and extensibility: direct interchange with Pandoc.
   - Cons:
     - decoupling and extensibility: binds the model to the release cycle of an external format;
     - reading correctness: as correct as the reader chosen for it.

### Summary: Comparison by Criteria

Scores run from `--` (worst) through `0` (neutral) to `++` (best). Each driver score is the mean of the scores of its criteria in the [criterion table](../internals/design-assessment.md#^criterion-scores). The mean reads `--` to `++` as -2 to 2 and rounds toward the lower score. "As its reader" stands for the score of the reader chosen for option 8.

| Driver | 1 Current | 2 Interchange | 3 Own reader | 4 Merismos reader | 5 Merismos full | 6 markdown-it-py | 7 Pandoc | 8 Pandoc AST |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Decoupling and extensibility | `--` (pairwise modules) | `-` (raw inline) | `+` (inline nodes) | `+` (inline nodes) | `+` | `+` | `+` (output substitutions worse) | `+` |
| Reading correctness | `--` (31 of 55, unescaped prose) | `-` (31 of 55) | `0` (new reading) | `++` (55 of 55) | `++` (Merismos cases) | `0` (39 of 55) | `0` (42 of 55, escaping reversed) | as its reader |
| Testability | `0` | `+` | `+` | `++` (inherited cases) | `++` | `+` | `-` (Lua through a subprocess) | `+` |
| Dependency cost | `+` (current dependencies) | `+` (current dependencies) | `+` (current dependencies) | `+` (same ecosystem) | `0` (contract change) | `+` | `--` (external executable) | `+` |
| Migration cost | `++` | `+` | `-` | `-` | `--` | `-` | `-` | `--` |

---

## Conclusions

### Decision

**Chosen option**: Own model, Merismos reader.

**Justification**: options 3 to 6 remove every accidental coupling of the coupling map without an external executable. Among them, only the chosen option inherits agreement with Obsidian on all 55 cases and leaves the contract of Merismos unchanged. The chosen option amends the direction first ratified, option 3, by building the reader on Merismos. Pandoc's advantage, a ready model of paragraph content, does not hold for the consumer specifications. To match their outputs, the filter had to render most blocks itself and reverse the escaping of the Pandoc writer.

**Discarded options**:

- **Pandoc end to end**: adds a third reading of the syntax and an external executable; its reading agrees with Obsidian on 42 of 55 cases.
- **Pandoc AST as model**: wins only when another tool needs Pandoc interchange now, and no tool does; a writer of the Pandoc JSON format stays available as step S7.
- **Merismos full reader**: changes the contract of Merismos for kinds that only a converter needs.
- **markdown-it-py reader**: agrees with Obsidian on 39 of 55 cases.

### Final Answers

1. **Structure of the shared model.** A typed model owned by Loretex carries the shared model: block and inline nodes, generic visitors, and writers of its own.
2. **Reader of Obsidian Markdown.** A Markdown reader built on Merismos reads the [11 kinds defined by Merismos](../internals/design-assessment.md#^merismos-kinds). The reader recognizes the remaining constructs itself, such as paragraphs, lists and tables.
3. **Order of the change.** The eight steps of the [migration](#^migration) change the structure in dependency order. Each step has a gate, and each step that must keep the output compares the outputs of the consumer specifications with a pinned baseline.

---

## Implications

**Dependency graph.** The graph is acyclic, and Merismos does not depend on Loretex. The membership rule of each unit follows:

- `model` holds the types that describe a document independently of any format, and depends on no other unit;
- `readers.markdown` depends on `model` and on Merismos, through its Markdown segmenter, its span kinds and its syntax file, pinned to the contract `merismos:span-kinds@1`;
- `writers.latex` and `writers.markdown` each hold one format with its settings, and depend on `model`; template assembly with `\input` belongs to `writers.latex`, since only LaTeX uses it;
- `transforms` holds functions from model to model, and depends on `model`;
- `spec` handles chapters, paths and outputs, and depends on the readers and writers;
- `cli` depends on `spec`.

No node name carries the vocabulary of a consumer. The consumer builds keep calling the command line.

**Migration.** The steps run in dependency order. Consumers pinned to an earlier commit are unaffected by every step, and documents that are no longer maintained stay pinned. ^migration

| Step | Depends on | State after the step | Gate |
| --- | --- | --- | --- |
| S0 parity harness | none | public fixtures for each of the 17 settings groups; a generic harness script with a local, untracked list of the consumer specifications | zero differing lines against the pinned baseline; the harness reports a planted difference |
| S1 inline nodes, generic visitors, escaped text with raw-TeX nodes | S0 | `InlineTransformer` removed | parity on the consumer specifications; new fixtures for `%` and `&` in prose |
| S2 separate reader and writer settings | S1 | the blocks `read` and `write.latex` replace the block `conversion` and the keys `anchor_level`, without an alias; the maintained specifications rewritten by `scripts/migrate_spec.py` | parity of the rewritten specifications against the pinned baseline |
| S3 Markdown reader on Merismos | S1, S2 | the detection code of the parser and of the inline rules replaced | the 55 cases read from the pinned Merismos package pass; each change of reading listed for approval |
| S4 Markdown writer | S3 and a chosen Markdown dialect | a writer of Markdown | reading, writing and reading again yields the same regions |
| S5 consumer conventions read into typed nodes | S1 | substitutions optional for maintained consumers | parity of each consumer when its pin is raised |
| S6 rename to Metaplasmos | the choice of the [name](0002-tool-name.md) | the specification files of the maintained consumers renamed, without an alias | each consumer build passes after its pin is raised |
| S7 Pandoc JSON writer | a request for a format outside the existing writers | optional | a round trip through Pandoc |

**Dialect of S4.** The Markdown writer produces Obsidian Markdown, the dialect of the reader. The writer keeps the syntax of each link: a Markdown link stays a Markdown link, and a wikilink stays a wikilink. Most consumers write Markdown links.

**Amendment of S2 and S6.** The steps first kept the former interface as an alias: the keys of the block `conversion` at S2, and the file name `loretex.yml` at S6. Every consumer of the tool belongs to its owner, who rewrites the specifications in the same step. Then an alias adds a second accepted format, with no consumer that needs it. Therefore both steps replace the former interface and migrate the maintained specifications.

**Open questions.**

- Whether Merismos exposes list items and paragraphs as kinds of a new contract version; the question belongs to the owner of Merismos.
- Whether the model needs a package of its own; the need arises when a producer of the model, not of Markdown, appears.

---

## See Also

### Related Decisions

- [Tool name](0002-tool-name.md): relates to step S6 of this record, since that step applies the chosen name.

### References and Resources

- [Design assessment](../internals/design-assessment.md): holds the measurements, the coupling map and the criterion scores behind this record.
- [Merismos span kinds](https://github.com/esther-poniatowski/merismos/blob/main/docs/span-kinds.md): define the regions consumed by the Markdown reader.
- [Pandoc Lua filters](https://pandoc.org/lua-filters.html): document the filter interface of the Pandoc prototype.
