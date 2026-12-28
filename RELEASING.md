# Releasing

Versions follow [Semantic Versioning](https://semver.org/). Removing or renaming
an input or output, or changing what a default does, needs a new major version.

1. Check that the `description` in `action.yaml` is under 125 characters. The
   GitHub Marketplace refuses to list a release with a longer one.
2. Run the Test workflow on `main` with the `full` grid and wait for it to pass.
3. Create the version tag, such as `v2.0.1`, on that commit and push it.
4. Move the major tag to the same commit: `git tag -f v2 v2.0.1` and
   `git push -f origin v2`.
5. Publish a GitHub release for the version tag. On the release page, keep
   "Publish this Action to the GitHub Marketplace" checked and choose a Primary
   Category. If the page shows a problem with `action.yaml`, fix it on `main`
   and tag a new patch release.
