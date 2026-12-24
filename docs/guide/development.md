# Development Notes

This document captures developer-facing notes about tests, fixtures, and workflows.

## Integration Test Fixtures

The complex integration test lives under `tests/fixtures/complex/`.

Notes:
- `spec.yml` intentionally omits `output_dir`, `template`, and `main_output`. The test fills these dynamically so the fixture remains portable.
- Assets are expected at `tests/fixtures/complex/assets/figs/diagram.pdf`.
- The test writes outputs to a temporary working directory unless the conversion runs manually.

## Running the Complex Integration Test

```bash
conda run -n metaplasmos pytest tests/test_metaplasmos/test_integration_complex.py
```

To render a PDF into the fixture folder for visual inspection:

```bash
conda run -n metaplasmos python /tmp/metaplasmos_complex_build.py
cd tests/fixtures/complex/out
latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex
```

## Conformance with Obsidian

Merismos ships no file of conformance cases with its package. Therefore `tests/fixtures/merismos/markdown.yml` copies the cases of the contract `merismos:span-kinds@1` from the pinned release. Each case fixes the regions that Obsidian reads in a text. For each case, the test compares the document model with those regions:

```bash
conda run -n metaplasmos python -m pytest tests/test_metaplasmos/test_conversion/test_conformance.py
```

A change that raises the pin also copies the case file of the new release.

## Checking Output Parity

A refactoring of the converter must leave its LaTeX output unchanged. Two checks compare the output of the working tree with a pinned baseline.

### Fixtures per Settings Group

The folder `tests/fixtures/parity/` holds one folder per group of conversion settings. Each folder holds an input, a settings file and the expected LaTeX. The test converts each input and compares the result with the expected file:

```bash
conda run -n metaplasmos python -m pytest tests/test_metaplasmos/test_parity.py
```

An accepted change of output requires new expected files. Set `METAPLASMOS_WRITE_PARITY=1` for one run of the test, then review the diff of the expected files before committing them.

### Specifications of Real Documents

The script `scripts/parity.py` compares the output for the specifications of real documents. These documents stay outside the repository. The script converts each specification twice into temporary folders: once with the package source of a baseline commit, once with the working tree. Then the script prints one line of counts per specification and stores no output:

```bash
conda run -n metaplasmos python scripts/parity.py --baseline <commit> path/to/metaplasmos.yml
conda run -n metaplasmos python scripts/parity.py --specs-file .agent-work/parity-specs.yml
```

A specs file lists the specification paths under `specs` and may name the commit under `baseline`. A specs file that names private documents belongs in the ignored folder `.agent-work/`. The option `--show-diff` prints each differing line. The option `--plant` adds a line to one output and checks that the script reports the planted line. The option `--migrate` rewrites each specification with `scripts/migrate_spec.py` before the run of the working tree, for a baseline commit that predates the blocks `read` and `write`. The script exits with status 1 when a line differs. The script exits with status 2 when the package fails to convert a specification.
