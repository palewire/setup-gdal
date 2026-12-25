# Releasing

Versions follow [Semantic Versioning](https://semver.org/). Removing or renaming
an input or output, or changing what a default does, needs a new major version.

1. Run the Test workflow on `main` with the `full` grid and wait for it to pass.
2. Create the version tag, such as `v1.0.0`, on that commit and push it.
3. Move the major tag to the same commit: `git tag -f v1 v1.0.0` and
   `git push -f origin v1`.
4. Publish a GitHub release for the version tag. On the release page, keep
   "Publish this Action to the GitHub Marketplace" checked.
