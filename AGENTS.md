# Agent Guide

This repository holds one composite GitHub Action that installs GDAL and works with any Python tooling, or none.

- `action.yaml`: GDAL from conda-forge (any version, Linux, macOS, Windows) or from the system (apt or Homebrew, Linux and Apple silicon macOS). Optional conda Python bindings with `bindings: true`. It does not run uv or pip.
- `tests/plan_matrix.py`: the test grid, one matrix of recipes (gdal-only, system-only, conda-bindings with uv, uv-build, pip-build). `subset` runs on pull requests, `full` runs on dispatch and tags.
- `tests/fixture/`: a tiny uv project used by the self-test.

## Rules

- Pin every third-party action to a full commit SHA with a version comment.
- No `schedule:` triggers anywhere.
- Never create tags or releases without the maintainer's approval. See RELEASING.md.
- Pass user inputs to shell through `env:`, never by putting `${{ inputs.* }}` inside `run:`.
- Run `uvx pre-commit run --all-files` before pushing. Batch fixes into one push so CI does not restart needlessly.
- Windows runs `bash` steps through Git Bash. Convert paths with `cygpath` and remember conda puts DLLs in `Library\bin`.
- Keep the supported-window steps in `CONTRIBUTING.md` in sync with `tests/plan_matrix.py`.
