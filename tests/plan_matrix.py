"""Print the test matrix as JSON for GitHub Actions.

Usage:
    python tests/plan_matrix.py subset|full

The subset runs on every pull request. It covers every GDAL feature release,
every Python version and every operating system at least twice, plus the exact
GDAL 3.13.2 on Python 3.12 combination that a downstream project pins. The full
grid runs only on demand and on release tags.
"""

import itertools
import json
import sys

OSES = ["ubuntu-latest", "macos-latest", "macos-15-intel", "windows-latest"]
GDALS = ["3.10", "3.11", "3.12", "3.13"]
PYTHONS = ["3.11", "3.12", "3.13", "3.14"]
SYSTEM_OSES = ["ubuntu-latest", "macos-latest", "macos-15-intel"]

CONDA_SUBSET = [
    ("ubuntu-latest", "3.10", "3.11"),
    ("ubuntu-latest", "3.11", "3.12"),
    ("ubuntu-latest", "3.12", "3.13"),
    ("ubuntu-latest", "3.13", "3.14"),
    ("ubuntu-latest", "3.13.2", "3.12"),
    ("macos-latest", "3.10", "3.14"),
    ("macos-latest", "3.12", "3.11"),
    ("macos-latest", "3.13.2", "3.12"),
    ("macos-15-intel", "3.11", "3.13"),
    ("macos-15-intel", "3.13", "3.11"),
    ("macos-15-intel", "3.12", "3.12"),
    ("windows-latest", "3.10", "3.13"),
    ("windows-latest", "3.11", "3.11"),
    ("windows-latest", "3.12", "3.14"),
    ("windows-latest", "3.13.2", "3.12"),
]

SYSTEM_SUBSET = [
    ("ubuntu-latest", "3.12"),
    ("ubuntu-latest", "3.14"),
    ("macos-latest", "3.13"),
    ("macos-latest", "3.11"),
    ("macos-15-intel", "3.12"),
]


def plan(kind: str) -> dict:
    """Build the conda and system matrices.

    Args:
        kind: Either "subset" or "full".

    Returns:
        A dict with "conda" and "system" lists of matrix entries.
    """
    if kind == "full":
        conda = list(itertools.product(OSES, GDALS, PYTHONS))
        system = list(itertools.product(SYSTEM_OSES, PYTHONS))
    else:
        conda, system = CONDA_SUBSET, SYSTEM_SUBSET
    return {
        "conda": [{"os": o, "gdal": g, "python": p} for o, g, p in conda],
        "system": [{"os": o, "python": p} for o, p in system],
    }


if __name__ == "__main__":
    print(json.dumps(plan(sys.argv[1])))
