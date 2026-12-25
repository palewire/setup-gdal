# setup-gdal

Two small GitHub Actions that give a [uv](https://docs.astral.sh/uv/) project a working GDAL, with Python bindings that match the installed library:

| Action | What it does | Platforms |
| --- | --- | --- |
| `palewire/setup-gdal@<sha>` | Installs **any GDAL version you pick** from conda-forge, plus matching bindings, then runs `uv sync --inexact` into that environment. | Linux, macOS (Apple silicon and Intel), Windows |
| `palewire/setup-gdal/system@<sha>` | Installs **the GDAL your runner's package manager ships** (apt or Homebrew) and builds the bindings against it into a uv-managed environment. | Linux, macOS on Apple silicon (Homebrew no longer builds packages for Intel Macs) |

GDAL stays out of `uv.lock` in both cases. That matters because GDAL's PyPI package is source-only and has to be built against a GDAL library of the same version, which uv cannot arrange on its own.

## Which version to use

Use the `v1` tag to get fixes without changing your workflow:

```yaml
- uses: palewire/setup-gdal@v1
```

For a build that never changes underneath you, pin the full commit SHA of a release instead:

```yaml
- uses: palewire/setup-gdal@<full-commit-sha> # v1.0.0
```

The system-package mode lives at `palewire/setup-gdal/system` and uses the same tags. It is not listed separately in the GitHub Marketplace.

## Conda mode

```yaml
steps:
  - uses: actions/checkout@v7
    with:
      persist-credentials: false

  - id: gdal
    uses: palewire/setup-gdal@v1
    with:
      gdal-version: "3.13.2" # or "3.12" for the newest 3.12.x
      python-version: "3.12"
      packages: "numpy shapely" # optional extra conda-forge packages
      uv-sync-args: "--locked --group test" # optional

  - name: Run tests
    run: uv run --active --no-sync pytest
    env:
      VIRTUAL_ENV: ${{ steps.gdal.outputs.environment-path }}
```

### Inputs

| Input | Default | Meaning |
| --- | --- | --- |
| `gdal-version` | required | `3.12` picks the newest 3.12.x. `3.13.2` pins that release. |
| `python-version` | `3.12` | Python for the conda environment. |
| `packages` | empty | Extra conda-forge packages, separated by spaces. |
| `environment-name` | `gdal` | Name of the conda environment. |
| `uv-version` | `0.13.13` | uv version to install. |
| `sync` | `true` | Set to `false` to skip `uv sync` (no `pyproject.toml`). |
| `uv-sync-args` | empty | Extra arguments for `uv sync`. The action always adds `--inexact --active` and the environment's Python. |
| `working-directory` | `.` | Where the uv project lives. |

### Outputs

| Output | Meaning |
| --- | --- |
| `environment-path` | Absolute path of the conda environment. |
| `python-path` | Absolute path of its Python interpreter. |
| `gdal-version` | The GDAL version that was installed, such as `3.13.2`. |

### What it does, in order

1. Creates a conda-forge environment (strict channel priority) with the Python and GDAL you asked for, using [setup-micromamba](https://github.com/mamba-org/setup-micromamba).
2. Installs uv.
3. Adds the environment to `PATH` for later steps and sets `GDAL_CONFIG` (not on Windows), `GDAL_DATA`, `PROJ_DATA` and the library search paths.
4. Runs `uv sync --inexact --active` with `VIRTUAL_ENV` pointing at the conda environment. `--inexact` stops uv from deleting GDAL, which is not in the lock file.
5. Checks `gdal-config --version` (not shipped on Windows), `gdalinfo`, `gdal_contour` and `from osgeo import gdal`, and fails if the version is not the one you asked for.

### Windows notes

- Steps use `bash` (Git Bash on the runner). The action converts the environment path with `cygpath` where bash needs it.
- Conda puts GDAL's programs and DLLs in `<env>\Library\bin`, and the action adds that to `PATH`. `gdal_contour` and `gdalinfo` are found there.
- The conda GDAL package for Windows does not include `gdal-config`, so that check is skipped. The Python bindings are checked instead.

## System mode

```yaml
  - id: gdal
    uses: palewire/setup-gdal/system@v1
    with:
      python-version: "3.12"
      expected-gdal-version: "3.8" # optional: fail if the runner ships something else
      sync: "true"
      uv-sync-args: "--locked"
```

It installs `gdal-bin` and `libgdal-dev` with apt, or `gdal` with Homebrew, creates a virtual environment with `uv venv`, and installs `gdal==<system version>` from PyPI into it with `--no-build-isolation` after installing numpy and setuptools. Inputs and outputs match the conda mode, except `environment-path` is an input (default `.venv-gdal`) and there is no `gdal-version` input: you get what the system has. The output `gdal-version` reports it.

Use conda mode when you need a specific version or the same version on every OS.

### What the system package managers gave on 2026-12-25

| Runner | Package manager | GDAL version |
| --- | --- | --- |
| `ubuntu-latest` | apt (`libgdal-dev`) | 3.12.2 |
| `macos-latest` (arm64) | Homebrew (`gdal`) | 3.13.4 |
| `macos-15-intel` | Homebrew | not available: Homebrew builds no packages for Intel Macs (Tier 3), so the action stops with a clear error |
| `windows-latest` | not supported | use conda mode |

These versions move whenever the runner image or Homebrew updates. Use `expected-gdal-version` to fail loudly when that happens.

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

The Test workflow runs this repository's actions against a tiny uv project (`tests/fixture`).

- **Pull requests and pushes to `main`**: a representative subset. It covers every GDAL feature release, every Python version from 3.11 to 3.14 and every OS (Linux, macOS arm64, macOS Intel, Windows; system mode covers Linux and macOS arm64) at least twice, plus GDAL 3.13.2 on Python 3.12.
- **Manual run (Actions tab, Test, Run workflow) and `v*` tags**: the full grid of 4 GDAL releases x 4 Python versions x 4 runners (conda mode), plus system mode on every Python (Linux and macOS arm64).

## License

MIT
