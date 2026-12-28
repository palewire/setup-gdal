"""Print the test matrix as JSON for GitHub Actions.

Usage:
    python tests/plan_matrix.py subset|full

The output is one JSON list. Each entry has the keys name, os, source, gdal,
python and recipe. A key that does not apply to a recipe is an empty string.

Recipes:
    gdal-only       conda GDAL without Python. Checks the outputs and the CLI.
    system-only     apt or Homebrew GDAL without Python.
    conda-bindings  conda GDAL with bindings, then uv sync into that environment.
    uv-build        GDAL from conda or the system, bindings built with uv.
    pip-build       system GDAL, bindings built with pip in a venv.

The subset runs on every pull request. It covers every GDAL feature release,
every Python version, every operating system and every recipe at least twice
where the recipe allows it, plus the exact GDAL 3.13.2 on Python 3.12 on each
operating system, because a downstream project pins that combination. The full
grid runs only on demand and on release tags. It is the cross product for
gdal-only and conda-bindings and every combination for the other recipes.
"""

import itertools
import json
import sys

OSES = ["ubuntu-latest", "macos-latest", "macos-15-intel", "windows-latest"]
UNIX_OSES = ["ubuntu-latest", "macos-latest", "macos-15-intel"]
SYSTEM_OSES = ["ubuntu-latest", "macos-latest"]
GDALS = ["3.10", "3.11", "3.12", "3.13", "3.13.2"]
PYTHONS = ["3.11", "3.12", "3.13", "3.14"]

# (os, gdal) pairs. Every GDAL feature release and every OS appears.
GDAL_ONLY_SUBSET = [
    ("ubuntu-latest", "3.10"),
    ("ubuntu-latest", "3.13"),
    ("macos-latest", "3.11"),
    ("macos-latest", "3.12"),
    ("macos-15-intel", "3.12"),
    ("macos-15-intel", "3.13"),
    ("windows-latest", "3.10"),
    ("windows-latest", "3.11"),
    ("ubuntu-latest", "3.13.2"),
    ("macos-latest", "3.13.2"),
    ("macos-15-intel", "3.13.2"),
    ("windows-latest", "3.13.2"),
]

# (os, gdal, python) triples.
CONDA_BINDINGS_SUBSET = [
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
    ("macos-15-intel", "3.13.2", "3.12"),
    ("windows-latest", "3.10", "3.13"),
    ("windows-latest", "3.11", "3.11"),
    ("windows-latest", "3.12", "3.14"),
    ("windows-latest", "3.13.2", "3.12"),
]

UV_BUILD_CONDA_SUBSET = [
    ("ubuntu-latest", "3.10", "3.13"),
    ("ubuntu-latest", "3.13.2", "3.12"),
    ("macos-latest", "3.11", "3.11"),
    ("macos-latest", "3.13.2", "3.12"),
    ("macos-15-intel", "3.12", "3.14"),
    ("macos-15-intel", "3.13.2", "3.12"),
]

# (os, python) pairs for system GDAL.
UV_BUILD_SYSTEM_SUBSET = [
    ("ubuntu-latest", "3.12"),
    ("macos-latest", "3.13"),
    ("ubuntu-latest", "3.14"),
    ("macos-latest", "3.11"),
]

PIP_BUILD_SUBSET = [
    ("ubuntu-latest", "3.13"),
    ("macos-latest", "3.12"),
    ("ubuntu-latest", "3.11"),
    ("macos-latest", "3.14"),
]


def entry(recipe: str, os: str, source: str, gdal: str = "", python: str = "") -> dict:
    """Build one matrix entry with a readable job name.

    Args:
        recipe: Recipe name, matched by the workflow steps.
        os: Runner label.
        source: "conda" or "system".
        gdal: Requested GDAL version, or "" for the system's.
        python: Python version, or "" when the recipe does not choose one.

    Returns:
        A matrix entry dict.
    """
    parts = [recipe, source, os]
    if gdal:
        parts.append(f"GDAL {gdal}")
    if python:
        parts.append(f"Python {python}")
    return {
        "name": " / ".join(parts),
        "os": os,
        "source": source,
        "gdal": gdal,
        "python": python,
        "recipe": recipe,
    }


def plan(kind: str) -> list[dict]:
    """Build the matrix.

    Args:
        kind: Either "subset" or "full".

    Returns:
        A list of matrix entries.
    """
    if kind == "full":
        gdal_only = list(itertools.product(OSES, GDALS))
        bindings = list(itertools.product(OSES, GDALS, PYTHONS))
        uv_conda = list(itertools.product(UNIX_OSES, GDALS, PYTHONS))
        uv_system = list(itertools.product(SYSTEM_OSES, PYTHONS))
        pip_system = uv_system
    else:
        gdal_only = GDAL_ONLY_SUBSET
        bindings = CONDA_BINDINGS_SUBSET
        uv_conda = UV_BUILD_CONDA_SUBSET
        uv_system = UV_BUILD_SYSTEM_SUBSET
        pip_system = PIP_BUILD_SUBSET

    entries = [entry("gdal-only", o, "conda", g) for o, g in gdal_only]
    entries += [entry("system-only", o, "system") for o in SYSTEM_OSES]
    entries += [entry("conda-bindings", o, "conda", g, p) for o, g, p in bindings]
    entries += [entry("uv-build", o, "conda", g, p) for o, g, p in uv_conda]
    entries += [entry("uv-build", o, "system", "", p) for o, p in uv_system]
    entries += [entry("pip-build", o, "system", "", p) for o, p in pip_system]
    return entries


if __name__ == "__main__":
    print(json.dumps(plan(sys.argv[1])))
