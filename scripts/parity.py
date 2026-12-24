"""
Compare the LaTeX written for specifications by a pinned commit and by the working tree.

The harness extracts the package source of the baseline commit with ``git archive``, converts
each specification once with that source and once with the working tree, each time into a
temporary folder, and counts the lines that differ between the two outputs. It stores no
output, so a specification of a private document leaves no copy behind.

Usage, from the repository root and in the environment of the package::

    python scripts/parity.py --baseline f4eb1b6 path/to/spec.yml
    python scripts/parity.py --specs-file .agent-work/parity-specs.yml
    python scripts/parity.py --specs-file .agent-work/parity-specs.yml --plant
    python scripts/parity.py --specs-file .agent-work/parity-specs.yml --migrate

A specs file holds the list ``specs`` of specification paths, relative to the specs file, and
may hold the commit ``baseline``; the option ``--baseline`` takes precedence over it. The option
``--migrate`` rewrites each specification with ``scripts/migrate_spec.py`` before the run of the
working tree, for a baseline that predates the blocks ``read`` and ``write``.

Exit status: 0 when every output agrees, 1 when a line differs, 2 when the harness cannot run
or when the difference planted by ``--plant`` goes unreported.
"""

from __future__ import annotations

import argparse
import difflib
import importlib
import io
import os
import subprocess
import sys
import tarfile
import tempfile
from dataclasses import dataclass, field
from pathlib import Path

import yaml

REPO_ROOT = Path(__file__).resolve().parents[1]
WORKING_SOURCE = REPO_ROOT / "src"
PLANTED_LINE = "% parity harness: planted difference"
PACKAGE_NAMES = ("metaplasmos", "loretex")
"""Name of the package, then its name before the rename, which older baseline commits hold."""


class HarnessError(Exception):
    """A specification or a baseline that the harness cannot convert."""


@dataclass
class Comparison:
    """Differences between the baseline output and the candidate output of one specification."""

    label: str
    files: int = 0
    identical: int = 0
    differing_lines: list[str] = field(default_factory=list)
    missing: list[str] = field(default_factory=list)

    @property
    def agrees(self) -> bool:
        """Whether both outputs hold the same files with the same lines."""
        return not self.differing_lines and not self.missing


def differing_lines(baseline: str, candidate: str) -> list[str]:
    """
    List the lines that differ between two texts, each prefixed by ``-`` or ``+``.

    Examples
    --------
    >>> differing_lines("a\\nb\\n", "a\\nc\\n")
    ['-b', '+c']
    """
    diff = difflib.unified_diff(baseline.splitlines(), candidate.splitlines(), lineterm="", n=0)
    return [line for line in diff if line[:1] in "+-" and line[:3] not in ("+++", "---")]


def check_output_paths(spec: dict) -> None:
    """
    Refuse a specification whose outputs could leave the output folder of the harness.

    Raises
    ------
    HarnessError
        If ``main_output``, a chapter output or a chapter title output is absolute or climbs
        out of the output folder with ``..``.
    """
    paths = [("main_output", spec.get("main_output"))]
    for index, chapter in enumerate(spec.get("chapters") or []):
        paths.append((f"chapters[{index}].output", chapter.get("output")))
        title = chapter.get("title")
        if isinstance(title, dict):
            paths.append((f"chapters[{index}].title.output", title.get("output")))
    for key, value in paths:
        if value is None:
            continue
        path = Path(str(value))
        if path.is_absolute() or ".." in path.parts:
            raise HarnessError(f"{key} must stay inside the output folder: {value}")


def run_one(spec_path: Path, output_dir: Path, package_root: Path, migrate: bool = False) -> None:
    """
    Convert one specification into ``output_dir`` with the package found under ``package_root``.

    The conversion reads the specification as a dictionary, with its working folder set to the
    folder of the specification, so that its relative inputs resolve as in a normal run.

    Raises
    ------
    HarnessError
        If the imported package lies outside ``package_root``, or if an output path of the
        specification leaves the output folder.
    """
    # A baseline commit from before the rename holds the package under its former name.
    package_name = next(
        name for name in PACKAGE_NAMES if (package_root / name / "__init__.py").exists()
    )
    package = importlib.import_module(package_name)
    convert_spec = importlib.import_module(f"{package_name}.api").convert_spec

    imported = Path(package.__file__).resolve()
    if package_root.resolve() not in imported.parents:
        raise HarnessError(f"imported {imported}, expected a package under {package_root}")
    spec = yaml.safe_load(spec_path.read_text(encoding="utf-8")) or {}
    check_output_paths(spec)
    if migrate:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        from migrate_spec import migrate_spec

        spec = migrate_spec(spec)
    spec["output_dir"] = str(output_dir)
    os.chdir(spec_path.parent)
    convert_spec(spec)


def convert_in_child(
    spec_path: Path, output_dir: Path, package_root: Path, migrate: bool = False
) -> None:
    """
    Run :func:`run_one` in a child interpreter whose import path starts at ``package_root``.

    Raises
    ------
    HarnessError
        If the child fails; the message carries the last lines of its error output.
    """
    # The package root goes first, so that it shadows any other copy of the package; a path
    # already set stays after it, for a dependency supplied by path.
    path = os.pathsep.join(filter(None, [str(package_root), os.environ.get("PYTHONPATH")]))
    env = dict(os.environ, PYTHONPATH=path)
    command = [
        sys.executable,
        str(Path(__file__).resolve()),
        "--run-one",
        str(spec_path),
        str(output_dir),
        str(package_root),
        *(["--migrate"] if migrate else []),
    ]
    result = subprocess.run(command, capture_output=True, text=True, env=env, check=False)
    if result.returncode != 0:
        tail = "\n".join(result.stderr.strip().splitlines()[-5:])
        raise HarnessError(f"conversion of {spec_path} failed:\n{tail}")


def extract_baseline(ref: str, destination: Path) -> Path:
    """
    Extract the package source of commit ``ref`` into ``destination``.

    Returns
    -------
    Path
        The folder that holds the package of the baseline, ``metaplasmos`` or, before the
        rename, ``loretex``.

    Raises
    ------
    HarnessError
        If ``git archive`` fails, for instance on an unknown commit.
    """
    result = subprocess.run(
        ["git", "-C", str(REPO_ROOT), "archive", "--format=tar", ref, "src"],
        capture_output=True,
        check=False,
    )
    if result.returncode != 0:
        raise HarnessError(f"git archive {ref} failed: {result.stderr.decode().strip()}")
    with tarfile.open(fileobj=io.BytesIO(result.stdout)) as archive:
        archive.extractall(destination, filter="data")
    return destination / "src"


def compare_trees(label: str, baseline: Path, candidate: Path) -> Comparison:
    """Compare every file written under ``baseline`` with its counterpart under ``candidate``."""
    comparison = Comparison(label)
    baseline_files = {p.relative_to(baseline) for p in baseline.rglob("*") if p.is_file()}
    candidate_files = {p.relative_to(candidate) for p in candidate.rglob("*") if p.is_file()}
    comparison.missing = sorted(str(p) for p in baseline_files ^ candidate_files)
    for relative in sorted(baseline_files & candidate_files):
        comparison.files += 1
        lines = differing_lines(
            (baseline / relative).read_text(encoding="utf-8"),
            (candidate / relative).read_text(encoding="utf-8"),
        )
        if lines:
            comparison.differing_lines.extend(f"{relative}: {line}" for line in lines)
        else:
            comparison.identical += 1
    return comparison


def plant_difference(candidate: Path) -> None:
    """Append a line to the first file of the candidate output, so a comparison must fail."""
    first = min((p for p in candidate.rglob("*") if p.is_file()), default=None)
    if first is None:
        raise HarnessError("no candidate output to plant a difference in")
    with first.open("a", encoding="utf-8") as handle:
        handle.write(f"\n{PLANTED_LINE}\n")


def load_specs_file(path: Path) -> tuple[list[Path], str | None]:
    """Read the specification paths and the optional baseline commit of a specs file."""
    data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    specs = [(path.parent / entry).resolve() for entry in data.get("specs") or []]
    baseline = data.get("baseline")
    return specs, str(baseline) if baseline is not None else None


def main(argv: list[str] | None = None) -> int:
    """Run the comparison and return the exit status."""
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0].strip())
    parser.add_argument("specs", nargs="*", type=Path, help="specification files to compare")
    parser.add_argument("--specs-file", type=Path, help="YAML file listing specs and a baseline")
    parser.add_argument("--baseline", help="commit whose package source gives the baseline")
    parser.add_argument("--show-diff", action="store_true", help="print each differing line")
    parser.add_argument("--plant", action="store_true", help="check that a planted line is reported")
    parser.add_argument(
        "--migrate", action="store_true", help="rewrite each spec before the working-tree run"
    )
    args = parser.parse_args(argv)

    specs = [path.resolve() for path in args.specs]
    baseline_ref = args.baseline
    if args.specs_file is not None:
        listed, listed_baseline = load_specs_file(args.specs_file)
        specs.extend(listed)
        baseline_ref = baseline_ref or listed_baseline
    if not specs or baseline_ref is None:
        parser.error("give at least one specification and a baseline commit")

    comparisons: list[Comparison] = []
    try:
        with tempfile.TemporaryDirectory(prefix="metaplasmos-parity-") as temporary:
            root = Path(temporary)
            baseline_source = extract_baseline(baseline_ref, root / "baseline-source")
            for index, spec in enumerate(specs):
                baseline_out = root / f"{index}" / "baseline"
                candidate_out = root / f"{index}" / "candidate"
                convert_in_child(spec, baseline_out, baseline_source)
                convert_in_child(spec, candidate_out, WORKING_SOURCE, migrate=args.migrate)
                if args.plant and index == 0:
                    plant_difference(candidate_out)
                comparisons.append(compare_trees(str(spec), baseline_out, candidate_out))
    except HarnessError as error:
        print(f"[ERROR] {error}", file=sys.stderr)
        return 2

    for comparison in comparisons:
        status = "agrees" if comparison.agrees else "DIFFERS"
        print(
            f"{status}: {comparison.label}: files={comparison.files} "
            f"identical={comparison.identical} differing-lines={len(comparison.differing_lines)} "
            f"missing={len(comparison.missing)}"
        )
        if args.show_diff:
            for line in comparison.missing:
                print(f"  missing on one side: {line}")
            for line in comparison.differing_lines:
                print(f"  {line}")

    differs = any(not comparison.agrees for comparison in comparisons)
    if args.plant:
        planted_found = any(PLANTED_LINE in line for line in comparisons[0].differing_lines)
        print("planted difference reported" if planted_found else "[ERROR] planted difference missed")
        return 0 if planted_found else 2
    return 1 if differs else 0


if __name__ == "__main__":
    if sys.argv[1:2] == ["--run-one"]:
        try:
            run_one(
                Path(sys.argv[2]),
                Path(sys.argv[3]),
                Path(sys.argv[4]),
                migrate="--migrate" in sys.argv[5:],
            )
        except HarnessError as error:
            print(f"[ERROR] {error}", file=sys.stderr)
            sys.exit(2)
        sys.exit(0)
    sys.exit(main())
