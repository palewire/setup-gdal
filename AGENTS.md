# Agent Guide

This repository holds two composite GitHub Actions that set up GDAL for projects that use uv.

- `action.yaml`: conda-forge GDAL (any version) plus matching Python bindings, then `uv sync --inexact` into that environment.
- `system/action.yaml`: system GDAL (apt or Homebrew) plus bindings built into a uv-managed environment. Linux and macOS only.
- `tests/plan_matrix.py`: the test grid. `subset` runs on pull requests, `full` runs on dispatch and tags.
- `tests/fixture/`: a tiny uv project used by the self-test.

## Rules

- Pin every third-party action to a full commit SHA with a version comment.
- No `schedule:` triggers anywhere.
- Never create tags or releases without the maintainer's approval. See RELEASING.md.
- Pass user inputs to shell through `env:`, never by putting `${{ inputs.* }}` inside `run:`.
- Run `uvx pre-commit run --all-files` before pushing. Batch fixes into one push so CI does not restart needlessly.
- Windows runs `bash` steps through Git Bash. Convert paths with `cygpath` and remember conda puts DLLs in `Library\bin`.
- Keep the supported-window steps in `CONTRIBUTING.md` in sync with `tests/plan_matrix.py`.
