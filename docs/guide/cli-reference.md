# CLI Reference

## Global Options

```
metaplasmos [OPTIONS] COMMAND [ARGS]
```

| Option | Description |
| ------ | ----------- |
| `--version`, `-v` | Display the version and exit. |
| `--help` | Display the help message and exit. |

A path given on the command line is relative to the current folder. Metaplasmos searches for no configuration file, hence has no root: the conversion rules come from `--config` or from the spec. An output never overwrites an input of the conversion, such as the Markdown source, the spec, the template or the `--config` file, unless `--force` is given; a generated `.tex` file is overwritten freely. The exit status is 2 on a usage, spec or configuration error, such as an absent `--spec` or `--config` file, and 1 when the conversion of the Markdown fails.

## Commands

### `metaplasmos convert-file <path>`

Convert a single Markdown file to LaTeX.

```sh
metaplasmos convert-file notes.md
metaplasmos convert-file notes.md --output notes.tex
metaplasmos convert-file notes.md --config settings.yaml --anchor 2
```

| Option | Short | Description | Default |
| ------ | ----- | ----------- | ------- |
| `--output PATH` | `-o` | Write output to a file instead of stdout. | stdout |
| `--config PATH` | `-c` | YAML settings file with the blocks `read` and `write`, as in a spec. | none |
| `--anchor INT` | `-a` | Markdown heading level read as the top section. Overrides `read.headings.anchor_level` of the settings file. | the settings file, else `1` |
| `--force` | | Overwrite an input of the conversion if `--output` names it. | off |
| `--to FORMAT` | | Output format: `latex`, or `markdown` for Obsidian Markdown. | `latex` |

### `metaplasmos convert`

Convert multiple chapters from a YAML spec. The spec defines document structure, conversion rules, and optional template assembly. The spec is a job file for one document, not a configuration file: the paths written in it are relative to the folder of the spec, so that a document keeps its spec beside its Markdown.

```sh
metaplasmos convert --spec spec.yml
metaplasmos convert -s spec.yml
```

| Option | Short | Description | Default |
| ------ | ----- | ----------- | ------- |
| `--spec PATH` | `-s` | Path to the YAML spec file. | Required |
| `--force` | | Overwrite an input of the run, such as a chapter source, if an output of the spec names it. | off |

### `metaplasmos info`

Display version and platform diagnostics.

```sh
metaplasmos info
```
