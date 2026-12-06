# AGENTS.md

## Project overview

`deb-get` is a Bash CLI providing apt-get-like functionality for `.deb` packages from 3rd party apt repositories, PPAs, GitHub Releases, and direct downloads. Targets Debian, Ubuntu and derivatives. Single-file script (~65KB) with ~400 package definitions.

## Tech stack

- **Language:** Bash (POSIX-compatible where practical)
- **Dependencies:** `curl`, `distro-info-data`, `apt` toolchain, `gpg`, `jq`
- **Documentation:** `wiki/` (published to GitHub Wiki by Tailor), `man/deb-get.1.md` (compiled to `man/deb-get.1` via `just man` using `pandoc` and `groff`), and `cogapp` (Python) for `01-main/README.md` generation
- **CI:** GitHub Actions on Ubuntu

## Commands

```bash
# Run locally (requires Debian/Ubuntu with apt)
./deb-get help
./deb-get list --raw
./deb-get show <package>

# Rebuild and lint the man page (requires pandoc and groff from the Nix dev shell)
just man

# Regenerate 01-main/README.md after adding or removing packages
sudo apt install python3-cogapp
cogapp -r 01-main/README.md
```

## Project structure

```
deb-get                 # Main script (single file)
01-main/
  manifest              # Package list (first line: repo URL, then package names)
  packages/             # Package definition files (~530 files)
  README.md             # Auto-generated package list
completions/
  deb-get_completion    # Bash completion script
  deb-get.fish          # Fish completion script
man/
  deb-get.1.md          # Man page source (Pandoc Markdown)
  deb-get.1             # Compiled man page shipped in the .deb
wiki/                   # GitHub Wiki documentation (Package-Definitions.md, Adding-Packages.md, etc.)
```

## Package definitions

Package files are Bash scripts in `01-main/packages/` (no shebang, no extension). Name must match the apt package name exactly.

**Required variables:**
- `DEFVER` - Definition version (increment when changing repo/key config)
- `PRETTY_NAME` - Display name
- `WEBSITE` - Official URL
- `SUMMARY` - Brief description

**For apt repositories:**
- `ASC_KEY_URL` or `GPG_KEY_URL` - Signing key
- `APT_REPO_URL` - One-line repository entry (`<uri> <suite> [components...]`). `deb-get` converts it into a Deb822 `.sources` file in `/etc/apt/sources.list.d/` and removes any matching legacy `.list` file.

**For direct downloads/GitHub:**
- `URL` - Download URL for the `.deb`
- `VERSION_PUBLISHED` - Current upstream version

**Optional variables:**
- `APT_PIN` - Set to `"true"` for `apt` or `ppa` packages to pin the package to its repository origin in `/etc/apt/preferences.d/` (increment `DEFVER` when changed).
- `POST_INSTALL_NOTE` - Declarative plain-text guidance printed once after `install` or `reinstall` without shell evaluation (not an executable hook).

**Helper functions:**
- `get_github_releases "org/repo" [endpoint] [--no-filter]` - Fetch GitHub releases JSON via `curl` and `jq`. Pass `"latest"` for `/releases/latest`, or omit `endpoint` to list `/releases` (drafts and prereleases are excluded automatically when stable releases exist). Pass `--no-filter` to keep full JSON.
- `get_gitlab_releases "org/repo|https://host/org/repo" [release|latest]` - Fetch GitLab releases JSON via `curl` and extract `.deb` `direct_asset_url` entries with `jq`.
- `get_website "url" [curl-options...]` - Fetch a page with `curl`, sending `User-Agent: deb-get/${VERSION}` (`DEBGET_USER_AGENT`) by default. Pass extra `curl` flags when needed, such as `--user-agent "${USER_AGENT}"` for sites that require a browser user-agent.
- `unroll_url "url"` - Follow redirects to the final URL with `curl`.

Use `curl` for HTTP requests and `jq` for JSON parsing, as both are required runtime dependencies checked at startup. Wrap expensive operations (`curl`, `jq`, `grep` on cached files) in:
```bash
if [ "${ACTION}" != "prettylist" ]; then
    # URL and VERSION_PUBLISHED logic here
fi
```

## Adding a package

1. Open an issue first using the new-app template
2. Create `01-main/packages/<package-name>` following `wiki/Package-Definitions.md`
3. Add package name to `01-main/manifest` (alphabetically sorted)
4. Do NOT manually update `01-main/README.md` - maintainers regenerate it

## Code style

- Bash with `LC_ALL=C` for consistent sorting
- Quote all variable expansions: `"${VAR}"`
- Use `$(command)` not backticks
- Functions: `function name() {` style
- Indentation: 4 spaces

## CI testing

PRs touching `01-main/packages/*` or `01-main/manifest` trigger installation tests:
- Changed packages are installed on Ubuntu
- Verifies package detection and version matching
- Runs `deb-get purge` after successful install

## Environment variables

- `DEBGET_TOKEN`, `GH_TOKEN`, `GITHUB_TOKEN` - Optional GitHub API token (checked in that order; avoids the 60/hr unauthenticated rate limit)
- `DEBGET_CACHE_RTN` - Cache retention in minutes (default: 60)

## Commit conventions

Use conventional commit prefixes:
- `feat:` - New package or feature
- `fix:` - Bug fix or package definition fix
- `chore:` - Maintenance, dependency updates

Examples from history:
- `feat: add Deemix Gui`
- `fix(gotop): deprecate gotop`
- `chore: update supported releases - alsa-scarlett-gui`

## Constraints

- Packages must be `.deb` published by upstream vendor
- No source builds, no unofficial community packages
- GitHub releases must use dynamic version detection (no hardcoded versions)
- Target platforms: Debian, Ubuntu and derivatives only
