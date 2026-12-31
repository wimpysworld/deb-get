# Package updates and security

How a package updates depends on how its upstream vendor publishes `.deb` files.

## Third-party APT repositories and PPAs

Packages installed from a third-party `apt` repository or a Launchpad PPA receive updates through standard APT commands (`sudo apt-get update && sudo apt-get upgrade`) as well as `deb-get update && deb-get upgrade`.

### Deb822 `.sources` files

`deb-get` writes modern Deb822 `.sources` files under `/etc/apt/sources.list.d/` and installs signing keys under `/usr/share/keyrings/`. During `install`, `reinstall`, and `fix-installed`, `deb-get` removes any matching legacy `/etc/apt/sources.list.d/<name>.list` file automatically.

### Per-package APT pinning

An `apt` or `ppa` package definition can set `APT_PIN="true"`. When enabled, `deb-get` writes `/etc/apt/preferences.d/99-deb-get-<app>.pref` with `Pin-Priority: 1001` scoped to the repository origin hostname. That gives the third-party `.deb` priority over distribution packages such as Ubuntu transitional Snap packages.

`deb-get` removes the pin file automatically on `deb-get remove` and `deb-get purge`, even without `--remove-repo`.

### Post-install notes

Packages that define a plain-text `POST_INSTALL_NOTE` print setup guidance once after `deb-get install` or `deb-get reinstall` succeeds. Notes are declarative plain text without shell evaluation. `deb-get` omits them on `update`, `upgrade`, `list`, `search`, failed installs, and up-to-date no-ops.

## GitHub Releases, GitLab Releases, and direct downloads

Packages sourced from GitHub Releases, GitLab Releases, vendor websites, or direct download URLs do not configure an APT repository. Update them with:

```bash
deb-get update
deb-get upgrade
```

To upgrade only packages managed by `deb-get`, run `deb-get upgrade --dg-only`.

## GitHub API rate limits

`deb-get` queries the [GitHub REST API](https://docs.github.com/en/rest) only for GitHub-hosted packages you install, have installed, or explicitly inspect.

- **Unauthenticated requests**: limited to 60 requests per hour per source IP address.
- **Authenticated requests**: limited to 5,000 requests per hour per user. `deb-get` also sends `ETag` (`If-None-Match`) headers so unchanged releases return `304 Not Modified` without consuming quota.

A token is optional for light personal use. Provide one if you manage many GitHub-hosted packages, share an IP address behind NAT or a VPN, or run `deb-get` in CI.

`deb-get` reads the first non-empty environment variable in this order:

1. `DEBGET_TOKEN` (highest precedence, for a dedicated read-only token)
2. `GH_TOKEN`
3. `GITHUB_TOKEN`

### Option 1: fine-grained personal access token (recommended)

Create a [fine-grained personal access token](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/managing-your-personal-access-tokens#creating-a-fine-grained-personal-access-token) scoped to **Public repositories** with no extra permissions, then export it in your shell profile (`~/.profile`, `~/.bashrc`, or `~/.config/fish/config.fish`):

```bash
# In ~/.profile (never commit tokens to a public repository)
export DEBGET_TOKEN="<fine-grained-token>"
```

### Option 2: GitHub CLI token

If you already use `gh`, pass its token for a single command:

```bash
GH_TOKEN="$(gh auth token)" deb-get update
```

`gh auth login` usually grants broader scopes (such as `repo`) than `deb-get` needs, so prefer a dedicated read-only `DEBGET_TOKEN` for daily use.

Do not prefix `deb-get` with `sudo`. `deb-get` elevates internally when writing to `/var/cache/deb-get` or running `apt-get`, whereas `sudo deb-get` strips `DEBGET_TOKEN`, `GH_TOKEN`, and `GITHUB_TOKEN` unless you pass `sudo -E` or configure `env_keep`.

## Download integrity

Direct `.deb` downloads (`github`, `gitlab`, `website`, and `direct` package types) are fetched from the URL in the package definition, normally over HTTPS, and installed with `apt` and `dpkg`. `apt` and `dpkg` check the `.deb` archive format, but they do not verify an upstream signature for a local `.deb` file passed by path.

`deb-get` does not generate its own hash checks across the board. Most upstream vendors do not publish per-release signed checksums, so `deb-get` would have to hash the file from the same URL it downloads. A self-generated hash provides change detection, not authentication: if upstream serves a bad `.deb`, `deb-get` would hash the bad file and treat it as valid. Without an upstream-signed reference, a hash has no trust anchor.

Integrity for direct downloads therefore rests on the download transport (normally HTTPS) plus `apt` and `dpkg` package format checks. Where an upstream vendor publishes signed checksums or signatures, a per-package opt-in check is the right place to verify them.
