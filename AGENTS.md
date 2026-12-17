# AGENTS.md

`deb-get` is a Bash CLI providing `apt-get`-like management of vendor-published `.deb` packages for Debian, Ubuntu, and derivatives.

When this file and the code disagree, follow the code and report the difference.

## Build, lint, and test

Run verification commands directly without asking.

```bash
# Syntax-check deb-get and every package recipe
for f in deb-get 01-main/packages/*; do bash -n "${f}" || exit 1; done

# Rebuild and lint man/deb-get.1 after editing man/deb-get.1.md
nix develop --command just man

# Lint a modified GitHub Actions workflow
nix develop --command actionlint .github/workflows/<workflow>.yml
```

- `apt-get` and `dpkg-deb` are absent on NixOS, so inspect `.deb` archives locally with Python (`ar` and `tar`) or curl metadata instead of calling `dpkg-deb`.
- End-to-end package installation, version matching, and purge verification run in GitHub Actions: `.github/workflows/tests-01-main.yml` for `01-main/` changes, `.github/workflows/tests-deb-get.yml` for `deb-get` changes, `.github/workflows/test-build-deb-get.yml` for `.deb` packaging changes, and `.github/workflows/health-check-01-main.yml` for scheduled live checks.

## Design and scope rules

- Prefer sensible default behaviour over adding CLI flags or options; do not introduce flags when the right behaviour can be the default.
- Reject speculative abstractions or complex cross-package batching in `deb-get`; keep the single-file Bash CLI straightforward to maintain.
- Accept only `.deb` packages that meet the inclusion policy in `wiki/Adding-Packages.md`: published authoritatively by the upstream vendor or maintainer, with dynamic version detection. Reject source builds, tarballs, unofficial community repackages, HWE kernel/Mesa replacements, and apps that Debian or Ubuntu already ship unless the vendor version is strictly newer.
- Keep `deb-get` itself in `00-builtin`; do not move it into `01-main`.

## Package recipes and manifest

Read `wiki/Package-Definitions.md` before writing or editing a package recipe. Load the `vet-package` skill (`.agents/skills/vet-package/SKILL.md`) before adding a package, fixing a recipe, or judging an app request.

- **Live-client compatibility**: installed `deb-get` clients fetch `01-main/manifest` and `01-main/packages/*` directly from `main`. Never use recipe syntax or helpers in `01-main/` (such as numeric `debian>=N` or `ubuntu>=X.YY` `CODENAMES_SUPPORTED` floors) until a `deb-get` release supporting them has shipped.
- Verify live upstream `.deb` metadata (`Package`, `Version`, `Architecture`, `Depends`) before creating or fixing a recipe; never guess asset names or dependencies.
- Match the filename in `01-main/packages/<name>` exactly to the `.deb` `Package:` field, with no shebang, no `.sh` extension, and no executable bit.
- Keep `01-main/manifest` sorted under `LC_ALL=C` (after the first URL line) with zero orphan files in `01-main/packages/`. Comment a line with `#` in `01-main/manifest` to deprecate a package.
- Increment `DEFVER` whenever `ASC_KEY_URL`, `GPG_KEY_URL`, `GPG_KEY_ID`, `APT_LIST_NAME`, `APT_REPO_URL`, `APT_REPO_OPTIONS`, `APT_PIN`, `PPA`, or the installation method changes, because `deb-get fix-installed` triggers on `DEFVER` bumps.
- Wrap expensive operations (`curl`, `jq`, `grep`, `unroll_url`) in `if [ "${ACTION}" != "prettylist" ]; then ... fi` so `prettylist` and `csvlist` stay fast. Never wrap `APT_REPO_URL`, `PPA`, `PRETTY_NAME`, `WEBSITE`, `SUMMARY`, or `get_*` helper calls.
- Do not edit the package table in `01-main/README.md` by hand. `.github/workflows/catalogue-01-main.yml` regenerates it with `deb-get prettylist 01-main` after changes reach `main`, and opens a pull request from `catalogue/01-main-readme`.

## Code style

- Write Bash with `LC_ALL=C` for sorting, 4-space indentation, `function name() {` declarations, `$(command)` substitution, and quoted expansions (`"${VAR}"`).
- Use `curl` for HTTP requests and `jq` for JSON parsing; both are required runtime dependencies checked at startup.

## Documentation, packaging, and Tailor

- Keep `README.md` as a lightweight landing page aligned with Tailor social markers (`<!-- tailor:social-* -->`). Put technical guides in `wiki/` and update `wiki/_Sidebar.md` when adding or renaming pages.
- Never edit or delete `wiki/.tailor-wiki-base`; `.github/workflows/tailor-wiki.yml` publishes `wiki/` to the GitHub Wiki automatically on merges to `main`.
- Edit `man/deb-get.1.md` and run `nix develop --command just man` rather than hand-editing `man/deb-get.1`.
- Load the `tailor` skill instead of hand-editing Tailor `always`-managed files (`SECURITY.md`, `CODE_OF_CONDUCT.md`, `CONTRIBUTING.md`, `SUPPORT.md`, `.tailor.yml`, `.github/workflows/tailor-*.yml`).
- Keep `nfpm.yaml` at the repository root, maintainer scripts in `packaging/scripts/{postinst,postrm}`, and shell completions in `completions/`.
- Use `just release <x.y.z>` on `main` to bump `readonly VERSION=` in `deb-get` if needed and create a bare release tag matching `.github/workflows/publish-release.yml`. Haberdasher publishes tagged releases to `apt.wimpys.world`.

## Commit and PR conventions

- Use Conventional Commits (`feat:`, `fix:`, `docs:`, `chore:`), for example `feat: add <package>` or `fix(<package>): deprecate <package>`.
- Check `CONTRIBUTING.md` for contributor issue and pull request rules.
- Never approve, merge, or close pull requests, force-push, or tag releases without explicit user instruction.
