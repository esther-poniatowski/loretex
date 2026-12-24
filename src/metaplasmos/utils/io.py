"""
Module: `metaplasmos.utils.io`

Utility functions for file and I/O operations.
"""

from pathlib import Path
from typing import Any

import yaml


def load_yaml_spec(path: str | Path) -> dict[str, Any]:
    """
    Load and formats YAML specification file as a dictionary.

    Arguments
    ---------
    path : str
        Path to the YAML file.
    Returns
    -------
    dict
        Contents of the YAML file as a dictionary.
    """
    with open(Path(path), "r", encoding="utf-8") as f:
        spec: dict[str, Any] = yaml.safe_load(f)
    return spec


def ensure_output_dir(path: Path) -> None:
    """
    Ensure that the specified output directory exists, creating it if necessary.

    Arguments
    ---------
    path : Path
        Path to the output directory.
    """
    path.mkdir(parents=True, exist_ok=True)
