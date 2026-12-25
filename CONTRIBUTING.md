# Contributing

Thanks for helping. This repository is a small set of GitHub Actions, so changes are mostly YAML and shell.

1. Open an issue or a pull request describing what you want to change.
2. Install the hooks with `uvx pre-commit install`, or run them by hand with `uvx pre-commit run --all-files`. They run actionlint, zizmor (a GitHub Actions security linter), ruff and codespell.
3. Pin every third-party action to a full commit SHA with the version in a trailing comment.
4. Open a pull request. The Test workflow runs a representative subset of the GDAL, Python and operating system grid. Maintainers can run the full grid from the Actions tab (Test, then Run workflow).

## Changing the supported GDAL window

The window is the four newest GDAL feature releases, plus any version a downstream project pins. When GDAL ships a new feature release:

1. Check that conda-forge has `gdal` builds for it on linux-64, osx-arm64, osx-64 and win-64 for every Python version in the grid.
2. In `tests/plan_matrix.py`, add the new release to `GDALS`, drop the oldest, and update `CONDA_SUBSET` so each GDAL release still appears at least twice.
3. Update the table in `README.md`.
4. Run the Test workflow with the full grid and open a pull request.

Nothing does this automatically. There is no schedule on purpose.
