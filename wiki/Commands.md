# Commands

`deb-get` mirrors common `apt-get` subcommands so you can search, inspect, install, upgrade, and remove third-party `.deb` packages consistently.

Run `deb-get` as your normal user rather than with `sudo`. `deb-get` elevates privileges automatically when writing cache files or invoking `apt-get`, and keeps your shell environment variables intact.

## Synopsis

```text
deb-get {update [--repos-only] [--quiet] | upgrade [--dg-only] | show <pkg list> | install <pkg list>
        | reinstall <pkg list> | remove [--remove-repo] <pkg list>
        | purge [--remove-repo] <pkg list>
        | search [--include-unsupported] <regex> | cache | clean
        | list [--include-unsupported] [--raw|--installed|--not-installed]
        | prettylist [<repo>] | csvlist [<repo>] | fix-installed [--old-apps]
        | help | version}
```

## Subcommands

### `update [--repos-only] [--quiet]`

Resynchronise package index files from their configured sources.

- `--repos-only`: initialise and update `deb-get` external repositories only, without running `apt-get update` or checking upstream updates for installed packages.
- `--quiet`: fetch `deb-get` repository updates without progress feedback.

### `upgrade [--dg-only]`

Install the newest versions of installed packages.

- `--dg-only`: upgrade only packages managed by `deb-get`, leaving other system packages untouched.

### `install <pkg list>`

Install or upgrade one package, or a space-separated list of packages.

```bash
deb-get install google-chrome-stable
deb-get install code 1password
```

### `reinstall <pkg list>`

Reinstall one or more packages. For `apt` and `ppa` packages, `reinstall` refreshes the Deb822 `.sources` configuration and any configured APT pin, and installs the keyring if it is missing.

### `remove [--remove-repo] <pkg list>`

Remove one or more installed packages while keeping their configuration files.

- `--remove-repo`: also delete the configured APT repository and keyring for `apt` or `ppa` packages. Any `deb-get` APT pin file is always removed automatically.

### `purge [--remove-repo] <pkg list>`

Remove one or more installed packages and delete their configuration files.

- `--remove-repo`: also delete the configured APT repository and keyring for `apt` or `ppa` packages. Any `deb-get` APT pin file is always removed automatically.

### `search [--include-unsupported] <regex>`

Search available packages using a `regex(7)` pattern and display matching entries.

- `--include-unsupported`: include packages whose architecture or upstream codename does not match the current host, including Launchpad PPAs on Debian-derived distributions.

### `show <pkg list>`

Display metadata for one or more packages, including summary, website, install source, and update mechanism.

### `list [--include-unsupported] [--raw|--installed|--not-installed]`

List packages available through `deb-get`.

- No options: list all supported packages and mark which ones are installed (slower).
- `--include-unsupported`: include packages with unsupported architectures or codenames, including PPAs on Debian derivatives (faster).
- `--raw`: list package names without checking install status (faster).
- `--installed`: list only installed packages (faster).
- `--not-installed`: list only packages that are not installed (faster).

### `cache`

List the downloaded `.deb` files and metadata currently stored in `/var/cache/deb-get`.

### `clean`

Clear downloaded package files from `/var/cache/deb-get`.

### `prettylist [<repo>]`

Print a Markdown table of packages in `<repo>` (default `01-main`). When `<repo>` is `00-builtin` or `01-main`, builtin packages from `00-builtin` are included. Maintainers use this command to regenerate `01-main/README.md`.

### `csvlist [<repo>]`

Print a CSV list of packages in `<repo>` (default `01-main`) for third-party wrappers and scripts. Includes `00-builtin` when `<repo>` is `00-builtin` or `01-main`.

### `fix-installed [--old-apps]`

Refresh installed packages whose repository or key definitions changed (`DEFVER` bump).

- `--old-apps`: transition legacy package definitions to the current format. Intended for internal use.

### `help`

Print the built-in usage text.

### `version`

Print the installed `deb-get` version.

## Environment variables

| Variable | Purpose |
| --- | --- |
| `DEBGET_TOKEN` | Dedicated GitHub API token (highest precedence). See [Package Updates and Security](Package-Updates-and-Security#github-api-rate-limits). |
| `GH_TOKEN` | GitHub CLI token, checked when `DEBGET_TOKEN` is unset. |
| `GITHUB_TOKEN` | GitHub API token, checked when `DEBGET_TOKEN` and `GH_TOKEN` are unset. |
| `DEBGET_CACHE_RTN` | Metadata cache retention time in minutes (default: `60`). |

## Key files and directories

- `/etc/deb-get/`: external repository definitions (`<priority>-<repo>.repo`) and downloaded repository caches.
- `/etc/deb-get/99-local.d/`: optional directory for local user package definitions and overrides.
- `/var/cache/deb-get/`: downloaded `.deb` files and cached upstream release metadata.
- `/etc/apt/sources.list.d/<name>.sources`: Deb822 APT source files written by `deb-get`.
- `/etc/apt/preferences.d/99-deb-get-<app>.pref`: per-package APT origin pin files created for packages with `APT_PIN="true"`.
- `/usr/share/keyrings/<name>-archive-keyring.gpg`: repository signing keys installed by `deb-get`.
