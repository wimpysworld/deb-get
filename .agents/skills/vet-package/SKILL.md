---
name: vet-package
description: Vets an upstream .deb against the deb-get inclusion policy and writes its 01-main recipe. Use when adding, reviewing or fixing a package in 01-main, or when assessing an app request.
---

# Vet a package

Decide whether an upstream `.deb` belongs in `01-main`, then write a recipe that installs it on every listed release.

## Sources of truth

- The rules are in the "Inclusion policy" section of `wiki/Adding-Packages.md`. Read it in full before judging a candidate. This skill is the procedure, and it does not restate those rules.
- Recipe syntax is in `wiki/Package-Definitions.md`. Read it before writing a recipe, and copy the form of a recent recipe that uses the same source type.
- When this skill and the code disagree, follow the code and report the difference.

## Verdicts

Every candidate ends with one verdict, backed by evidence:

- **accepted:** it meets every rule, and the recipe passes validation.
- **rejected:** it breaks a rule. Name the rule and the evidence, for example the exact `postinst` line.
- **ask a maintainer:** a rule is borderline. Put the question and the evidence in the issue or pull request. Do not guess, and do not stage the recipe.

Never guess an asset name, a package name or a dependency. Read them from live metadata.

## Procedure

1. **Identity.** Take the package name from the `.deb` `Package:` field, not from the asset name or the request. Search `01-main/manifest`, including commented lines, for that name. Search `01-main/packages/` for the upstream repository slug, because a project can already be packaged under another name. Search open and closed issues for an earlier request or a refusal.
2. **Legitimacy.** Read the repository or vendor site: age, commit history, contributors, outside issues and pull requests, release notes. Treat many stars with very few downloads as a reason to look harder, and look for corroboration in Homebrew, nixpkgs, the AUR, Flathub or a known organisation.
3. **Releases.** Confirm that the latest stable release and an earlier release both carry a `.deb`, and that the latest is under 12 months old. Note any prerelease that carries a `.deb`, because it changes the recipe (see Recipe pitfalls).
4. **Inspect the package.** Download each published architecture into a new, empty directory. Run `python3 -I scripts/debinspect.py <file.deb>` from this skill directory. It prints the control file, every maintainer script and the highest GLIBC symbol, and needs only `readelf` and, for `.zst` members, `zstd`. Read every maintainer script line by line against the policy.
5. **Archive check.** Run `python3 -I scripts/archivecheck.py <Package> <Version>`. Run it again for any well-known archive name of the app, for example `fd-find` for `fd`. Record both versions when the archive has the app.
6. **Vendor apt repository.** Fetch the key, check its expiry with `gpg --show-keys`, and verify the repository's `InRelease` or `Release.gpg` with it. List the suites that the repository publishes, and read its package index for packages that would replace archive packages.
7. **Write the recipe.** Name the file exactly as the `Package:` field, with no shebang, no extension and no executable bit. Set `CODENAMES_SUPPORTED` from the table below. Wrap expensive calls in the `prettylist` guard, as `AGENTS.md` describes. Add the name to `01-main/manifest` in `LC_ALL=C` order.
8. **Validate.** Run `bash -n` on the recipe and `python3 -I .github/scripts/lint_recipes.py`. On a Debian or Ubuntu host or container, run `./deb-get show <name>` and `./deb-get install <name>`. CI repeats the install, version match and purge on every pull request.

## Codenames from the GLIBC floor

Use explicit codenames only. Installed `deb-get` clients read recipes from `main`, so numeric floors break older clients.

| Highest GLIBC symbol or dependency | `CODENAMES_SUPPORTED` |
| --- | --- |
| none, or up to 2.35, and no `t64` dependency | `bookworm trixie forky sid jammy noble resolute stonking` |
| 2.36 | `bookworm trixie forky sid noble resolute stonking` |
| 2.37 to 2.39, or any `t64` dependency | `trixie forky sid noble resolute stonking` |
| 2.40 or later | reject: it does not install on noble |

Remove any codename for which the vendor publishes no build or no repository suite. Never list `plucky` or `questing`, which are end of life.

## Recipe pitfalls

- **Prereleases.** Installed `deb-get` 0.4.x clients do not filter prereleases from the GitHub release list. When prereleases carry a `.deb`, pass `"latest"` to `get_github_releases`, or match a stable version only, for example `name_[0-9.]*_${HOST_ARCH}\.deb`.
- **Version match.** `VERSION_PUBLISHED` must equal the installed `Version`, or sort lower than it. Add the epoch when the control file has one (`1:`), drop a file revision that the control `Version` lacks, and copy any character swap, such as `-` in the file name becoming `+` in `Version`. CI fails with "Version mismatch" when it sorts higher.
- **Unversioned asset names.** When the file name has no version, take the version from the tag and set a versioned `FILE`, guarded on a non-empty `VERSION_PUBLISHED`, as `kubefwd` does.
- **Architecture-independent packages.** An `_all.deb` gets `ARCHS_SUPPORTED="all"`.
- **Per-release builds.** When upstream builds one `.deb` per distribution release, select the asset with `UPSTREAM_CODENAME`, and list only the codenames that have a build.
- **Shared apt repositories.** When another recipe already uses the same repository, reuse its `APT_LIST_NAME`, key URL and repository line, because `deb-get` reference-counts shared lists.
- **CI access.** Some GitHub organisations return HTTP 403 to the CI token, for example `Shopify` and `aquasecurity`. A package from such an organisation cannot pass CI, so report it instead of submitting it.

## Pull request evidence

Follow `CONTRIBUTING.md`: one app per pull request, linked to its New App issue. For each package, state the version, architectures, GLIBC floor, a one-line summary of the maintainer scripts, the archive check result, any telemetry and how to turn it off, and the corroborating evidence from step 2.

## Anti-patterns

- Taking the package name from the asset file name. `rustnet` installs as `rustnet-monitor`, which was already in `01-main`.
- Wrapping `get_*` helper calls, `PRETTY_NAME`, `WEBSITE` or `SUMMARY` in the `prettylist` guard.
- Editing `01-main/README.md`, which a workflow regenerates.
- Accepting a borderline maintainer script or exclusion without asking a maintainer.
