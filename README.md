# setup-gdal

A GitHub Action that installs [GDAL](https://gdal.org/), the library and its command line programs, on a runner. It does not care what Python tooling you use, or whether you use Python at all.

- `source: conda` (the default) installs **any GDAL version you pick** from conda-forge on Linux, macOS (Apple silicon and Intel) and Windows.
- `source: system` installs **the GDAL your runner's package manager ships** (apt or Homebrew) on Linux and Apple silicon macOS.
- `bindings: true` also installs Python and the matching GDAL Python bindings from conda-forge.

If you use uv or pip and want the bindings in your own environment, see [Using it with Python](#using-it-with-python).

## Which version to use

Use the `v2` tag to get fixes without changing your workflow:

```yaml
- uses: palewire/setup-gdal@v2
```

For a build that never changes underneath you, pin the full commit SHA of a release instead:

```yaml
- uses: palewire/setup-gdal@3128bb9f0ad1af9d92a53eed917a03d859c4b478 # v2.0.1
```

This action is listed in the GitHub Marketplace. Coming from v1? See [Upgrading from v1](#upgrading-from-v1).

## Quick start

```yaml
steps:
  - uses: actions/checkout@v7
    with:
      persist-credentials: false

  - id: gdal
    uses: palewire/setup-gdal@v2
    with:
      gdal-version: "3.13.2" # or "3.12" for the newest 3.12.x

  - run: gdalinfo --version
```

## Inputs

| Input | Default | Meaning |
| --- | --- | --- |
| `source` | `conda` | Where GDAL comes from: `conda` or `system`. |
| `gdal-version` | none | Required for `conda`. `3.12` picks the newest 3.12.x. `3.13.2` pins that release. For `system` it is optional, and the action fails if the system GDAL does not match. |
| `bindings` | `false` | `true` also installs Python and the matching bindings from conda-forge. `conda` only. |
| `python-version` | `3.12` | Python for the conda environment. Used only with `bindings: true`. |
| `packages` | empty | Extra conda-forge packages, separated by spaces, such as `numpy shapely`. `conda` only. |
| `environment-name` | `gdal` | Name of the conda environment. `conda` only. |

## Outputs

| Output | Meaning |
| --- | --- |
| `prefix` | Directory GDAL is installed in. For conda, the environment. For system, the output of `gdal-config --prefix`. |
| `gdal-version` | The GDAL version that was installed, such as `3.13.2`. |
| `python-path` | Path of the conda environment's Python. Empty unless `bindings: true`. |

## What it does, in order

1. Checks the inputs and fails early with a clear message if they do not fit together.
2. For `conda`: creates a conda-forge environment (strict channel priority) with GDAL, using [setup-micromamba](https://github.com/mamba-org/setup-micromamba). With `bindings: true` it also installs Python and the bindings. Without it, only GDAL itself (`libgdal-core`) is installed.
3. For `conda`: adds the environment to `PATH` for later steps and sets `GDAL_CONFIG` (not on Windows), `GDAL_DATA`, `PROJ_DATA` and the library search paths.
4. For `system`: installs `gdal-bin` and `libgdal-dev` with apt, or `gdal` with Homebrew. On macOS it also sets `CPLUS_INCLUDE_PATH` so a later `pip install gdal` can find Homebrew's headers.
5. Checks `gdalinfo`, `gdal_contour` and `gdal-config --version` (not shipped on Windows), and fails if the version is not the one you asked for. With `bindings: true` it also checks `from osgeo import gdal`.

## Conda or system?

Use `source: conda` when you need a specific version or the same version on every OS. It works everywhere.

Use `source: system` when whatever the runner ships is good enough. It is quicker, and it matches what your users probably have. It works on Linux and Apple silicon macOS only, and does not support `bindings`.

### What the system package managers gave on 2026-12-25

| Runner | Package manager | GDAL version |
| --- | --- | --- |
| `ubuntu-latest` | apt (`libgdal-dev`) | 3.12.2 |
| `macos-latest` (arm64) | Homebrew (`gdal`) | 3.13.4 |
| `macos-15-intel` | Homebrew | not available: Homebrew builds no packages for Intel Macs (Tier 3), so the action stops with a clear error |
| `windows-latest` | not supported | use `source: conda` |

These versions move whenever the runner image or Homebrew updates. Set `gdal-version` to fail loudly when that happens.

### Windows notes

- Steps use `bash` (Git Bash on the runner). The action converts paths with `cygpath` where bash needs it.
- Conda puts GDAL's programs and DLLs in `<env>\Library\bin`, and the action adds that to `PATH`. `gdal_contour` and `gdalinfo` are found there.
- The conda GDAL package for Windows does not include `gdal-config`, so that check is skipped. With `bindings: true` the Python bindings are checked instead.
- `source: system` is not available on Windows.

## Using it with Python

GDAL stays out of `uv.lock` (and out of `requirements.txt`). GDAL's PyPI package is source-only and has to be built against a GDAL library of the same version, which uv and pip cannot arrange on their own. So install GDAL first with this action, then connect the bindings with one of these recipes. All three are tested in CI.

### Conda bindings, then uv

```yaml
  - id: gdal
    uses: palewire/setup-gdal@v2
    with:
      gdal-version: "3.13.2"
      bindings: true
      python-version: "3.12"

  - uses: astral-sh/setup-uv@36300bab3f61b84e19f32b6bd26b7897f3c7e951 # v10.4.2

  - name: Sync the project into the conda environment
    run: uv sync --inexact --active --python "$PYTHON_PATH"
    env:
      VIRTUAL_ENV: ${{ steps.gdal.outputs.prefix }}
      PYTHON_PATH: ${{ steps.gdal.outputs.python-path }}

  - run: uv run --active --no-sync pytest
    env:
      VIRTUAL_ENV: ${{ steps.gdal.outputs.prefix }}
```

`--inexact` stops uv from deleting GDAL, which is not in the lock file.

### Build the bindings with uv (system or conda GDAL, Linux and macOS)

```yaml
  - uses: palewire/setup-gdal@v2
    with:
      source: system # or conda with a gdal-version

  - uses: astral-sh/setup-uv@36300bab3f61b84e19f32b6bd26b7897f3c7e951 # v10.4.2

  - name: Build the bindings against the installed GDAL
    run: |
      uv venv
      uv pip install setuptools wheel numpy
      uv pip install --no-build-isolation "gdal==$(gdal-config --version)"
      uv sync --inexact
```

### Build the bindings with pip

```yaml
  - uses: palewire/setup-gdal@v2
    with:
      source: system # or conda with a gdal-version

  - uses: actions/setup-python@6d4fd22b20465ccc0f7354476588e8df7c9ca0e0 # v7.1.0
    with:
      python-version: "3.12"

  - name: Build the bindings against the installed GDAL
    run: |
      python -m pip install --upgrade setuptools wheel numpy
      python -m pip install --no-build-isolation "gdal==$(gdal-config --version)"
```

The bindings must be built with `--no-build-isolation` so the build sees the numpy you just installed, and the version must match the library exactly. Using `$(gdal-config --version)` inside the shell guarantees that.

## Upgrading from v1

v2 is a breaking change. The action now only installs GDAL; Python tooling is up to you.

- The `system/` action is now `source: system` on the main action. Replace `palewire/setup-gdal/system@v1` with `palewire/setup-gdal@v2`.
- Removed inputs: `uv-version`, `sync`, `uv-sync-args`, `working-directory`, `environment-path`, and the system action's `expected-gdal-version`. Use `gdal-version` as the check for system GDAL.
- The `environment-path` output is now `prefix`.
- Conda users who relied on Python being installed must add `bindings: true`.
- The uv sync step is now a step in your workflow. See [Conda bindings, then uv](#conda-bindings-then-uv) and [Build the bindings with uv](#build-the-bindings-with-uv-system-or-conda-gdal-linux-and-macos).

## Supported GDAL versions

The window is the **four newest GDAL feature releases, plus any version a downstream project pins**.

| GDAL release | conda-forge latest patch checked |
| --- | --- |
| 3.13 | 3.13.4 |
| 3.12 | 3.12.4 |
| 3.11 | 3.11.5 |
| 3.10 | 3.10.3 |
| pinned | 3.13.2 (exact, used by a downstream project) |

When a new feature release ships, add it and drop the oldest. This is a manual step; see [CONTRIBUTING.md](CONTRIBUTING.md). Nothing runs on a schedule.

## Tests

The Test workflow runs this repository's action against a tiny uv project (`tests/fixture`). One matrix covers a set of recipes: GDAL only, system only, conda bindings with uv, uv build, and pip build.

- **Pull requests and pushes to `main`**: a representative subset that covers every GDAL feature release, every Python version from 3.11 to 3.14 and every OS at least twice, plus GDAL 3.13.2 on Python 3.12.
- **Manual run (Actions tab, Test, Run workflow) and `v*` tags**: the full grid.

## License

MIT
