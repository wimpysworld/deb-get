# Adding packages

This guide explains what software qualifies for the `deb-get` main repository (`01-main`) and how to submit a package definition. For general repository rules (commit format, pull request rules, and AI-assisted contributions), see [CONTRIBUTING.md](https://github.com/wimpysworld/deb-get/blob/main/CONTRIBUTING.md).

## Acceptance criteria

Every package in `01-main` must meet all of these criteria:

- Published as a `.deb` package. Source builds, tarballs, and bare binary archives are not accepted.
- Published authoritatively by the upstream vendor, project, or maintainer. Unofficial community repackages are not accepted.
- Actively maintained upstream.
- Stable or production releases only. Nightly, beta, or pre-release-only channels are not accepted.
- Dynamic upstream version detection for GitHub Releases, GitLab Releases, website, and direct downloads. Hardcoded versions are not accepted.
- Not already available in the official Debian or Ubuntu APT archives.
- Does not replace components in the hardware enablement stack (HWE), such as the Linux kernel or Mesa.

## Submitting a new package

1. Search existing packages in [01-main/README.md](https://github.com/wimpysworld/deb-get/blob/main/01-main/README.md) and check open and closed issues to make sure the app has not already been requested or declined.
2. Open a [New App issue](https://github.com/wimpysworld/deb-get/issues/new/choose) using the template, one application per issue.
3. Create `01-main/packages/<package-name>` following [Package Definitions](Package-Definitions). The filename must match the `.deb` `Package:` name exactly.
4. Add `<package-name>` to `01-main/manifest` in `LC_ALL=C` alphabetical order.
5. Do not edit `01-main/README.md` in your pull request. A workflow regenerates it after the merge.
6. Open a pull request referencing the issue (for example `Closes #123`).

## Automated CI checks

Pull requests that modify `01-main/packages/*` or `01-main/manifest` run the `tests-01-main` workflow on Ubuntu:

- Validates Bash syntax and manifest sorting and membership.
- Installs each changed package with `deb-get install`.
- Verifies package detection and upstream version matching.
- Removes the package cleanly with `deb-get purge`.

## Maintainer notes: updating `01-main/README.md`

The `catalogue-01-main` workflow regenerates the package table in `01-main/README.md` with `deb-get prettylist 01-main` whenever `01-main/manifest`, `01-main/packages/*`, or `deb-get` changes on `main`. When the table changes, the workflow opens or updates a pull request from the `catalogue/01-main-readme` branch for a maintainer to merge.
