# Package definitions

A package definition file is a Bash script sourced by `deb-get`. Do not add a shebang, a `.sh` extension, or executable permissions.

Place the file in `packages/<package-name>` (for the main repository, `01-main/packages/<package-name>`), where `<package-name>` matches the `Package:` field reported by `apt show` or `dpkg-deb --info` exactly. Add the same name to `manifest` in `LC_ALL=C` alphabetical order.

## Definition variables

| Variable | Required | Description |
| --- | --- | --- |
| `DEFVER` | Yes | Integer `>= 1` tracking the recipe revision. Increment whenever `ASC_KEY_URL`, `GPG_KEY_URL`, `GPG_KEY_ID`, `APT_LIST_NAME`, `APT_REPO_URL`, `APT_REPO_OPTIONS`, `APT_PIN`, `PPA`, or the install method changes. |
| `PRETTY_NAME` | Yes | Display name of the software. |
| `WEBSITE` | Yes | Official project website URL. |
| `SUMMARY` | Yes | Concise one-line description of what the software does. |
| `ARCHS_SUPPORTED` | No | Space-separated `dpkg --print-architecture` values (defaults to `amd64`). |
| `CODENAMES_SUPPORTED` | No | Space-separated upstream release filters: exact `UPSTREAM_CODENAME` values (`bookworm`, `trixie`, `noble`, `resolute`, `sid`), bare `UPSTREAM_ID` values (`debian`, `ubuntu`), or numeric minimum floors (`debian>=13`, `ubuntu>=24.04`). On Debian `sid`, any `debian>=N` floor matches. Keep exact codenames whenever `URL` or `APT_REPO_URL` interpolates `UPSTREAM_CODENAME` or `UPSTREAM_RELEASE`, and avoid numeric floors in `01-main/` until a `deb-get` release supporting them has shipped. |
| `ASC_KEY_URL` | APT | URL to an ASCII-armored signing key (`*.asc`). |
| `GPG_KEY_URL` | APT | URL to a binary signing key (`*.gpg`). |
| `GPG_KEY_ID` | APT | GPG key ID fetched from a keyserver. |
| `APT_LIST_NAME` | No | Base name for `/etc/apt/sources.list.d/<APT_LIST_NAME>.sources` and `/usr/share/keyrings/<APT_LIST_NAME>-archive-keyring.gpg` (defaults to `${APP}`). Matching legacy `.list` files are removed automatically. |
| `APT_REPO_URL` | APT | One-line APT repository entry (`<uri> <suite> [components...]`). Converted automatically into a Deb822 `.sources` stanza (`Types: deb`, `URIs:`, `Suites:`, and `Components:` when present), including flat suites ending with `/` (such as `/`, `./`, or `amd64/`). |
| `APT_REPO_OPTIONS` | No | Space-separated one-line APT options (such as `arch=amd64,arm64`, `by-hash=force`, `pdiffs=no`, `inrelease-path=...`). Converted into Deb822 fields (`Architectures:`, `By-Hash:`, `PDiffs:`, `InRelease-Path:`). Comma-separated values become space-separated lists, and `+=`/`-=` add `-Add`/`-Remove` suffixes. `Signed-By:` is added automatically unless overridden or extended with `signed-by=` or `signed-by+=`. |
| `APT_PIN` | No | Set `APT_PIN="true"` for `apt` or `ppa` packages that need `/etc/apt/preferences.d/99-deb-get-<app>.pref` pinning `Package: <app>` to `Pin: origin "<host>"` at priority `1001`. Characters in `${APP}` outside `[A-Za-z0-9._-]` become `_`. Removed automatically on `remove`, `purge`, or failed install. |
| `PPA` | PPA | Launchpad PPA address including the `ppa:` prefix (for example `ppa:<person>/<archive>`). |
| `URL` | Direct/Release | Download URL for the `.deb` file. The `.deb` filename must appear at the end of the URL. |
| `VERSION_PUBLISHED` | Direct/Release | Current upstream package version, matching the Debian `Version:` field. |
| `EULA` | No | End User Licence Agreement notice shown for packages that require one. |
| `POST_INSTALL_NOTE` | No | Plain-text setup note printed once after `install` or `reinstall` succeeds. Declarative text only, printed literally without shell evaluation, and omitted on non-install commands, no-ops, and failures. |

Use HTTPS URLs whenever upstream supports HTTPS. Both `curl` and `jq` are required runtime dependencies checked at startup, so recipes can call `curl` and `jq` directly.

### Guarding expensive work for `prettylist` and `csvlist`

Wrap `curl`, `unroll_url`, `jq`, or `grep` operations over `${CACHE_FILE}` (typically `URL` and `VERSION_PUBLISHED` resolution) in an `ACTION` check so `prettylist` and `csvlist` stay fast:

```bash
if [ "${ACTION}" != "prettylist" ]; then
    # URL and VERSION_PUBLISHED logic goes here
fi
```

Never wrap `APT_REPO_URL`, `PPA`, `PRETTY_NAME`, `WEBSITE`, `SUMMARY`, or calls to `get_github_releases`, `get_gitlab_releases`, and `get_website` inside that guard.

## Runtime environment variables

`deb-get` exposes these variables to every sourced package definition:

- `CACHE_DIR`: path to the `deb-get` cache (`/var/cache/deb-get`).
- `HOST_CPU`: host CPU from `uname -m` (`aarch64`, `armv7l`, `x86_64`).
- `HOST_ARCH`: host architecture from `dpkg --print-architecture`.
- `OS_ID`: OS identifier from `lsb_release --id --short` if installed, otherwise capitalised `ID` from `/etc/os-release`. Prefer `UPSTREAM_ID` so derivatives work automatically.
- `OS_ID_PRETTY`: brand name of the OS from `NAME` or `PRETTY_NAME` in `/etc/os-release`.
- `OS_CODENAME`: OS codename from `VERSION_CODENAME` in `/etc/os-release`, falling back to `lsb_release --codename --short`. Prefer `UPSTREAM_CODENAME` so derivatives work automatically.
- `UPSTREAM_ID`: upstream distribution family (`ubuntu` or `debian`).
- `UPSTREAM_CODENAME`: upstream codename resolved dynamically against `/usr/share/distro-info/{debian,ubuntu}.csv` (for example `bookworm`, `trixie`, `forky`, `sid`, `jammy`, `noble`, `resolute`).
- `UPSTREAM_RELEASE`: upstream release version number.
- `ACTION`: current `deb-get` command (`update`, `upgrade`, `show`, `install`, `reinstall`, `remove`, `purge`, `prettylist`, `fix-installed`). `csvlist` sets `ACTION=prettylist`.
- `APP`: package name being evaluated.
- `CACHE_FILE`: cached metadata file path for `website`, `github`, and `gitlab` packages.
- `USER_AGENT`: browser user-agent string populated with `${HOST_CPU}`, for passing `--user-agent "${USER_AGENT}"` to `get_website` when a site blocks `deb-get/${VERSION}`.

## Helper functions

All HTTP helpers use `curl` and send `User-Agent: deb-get/${VERSION}` (`DEBGET_USER_AGENT`) by default:

- `unroll_url "<url>"`: follows HTTP and HTML meta-refresh redirects and returns the final URL.
- `get_github_releases "<org/repo>" [endpoint] [--no-filter]`: sets `METHOD=github`, fetches release metadata from the GitHub API, and validates the JSON with `jq`. Pass `"latest"` for `/releases/latest`, or omit `endpoint` to list `/releases` (drafts are always excluded, and prereleases are excluded automatically whenever stable releases exist). By default, only `.deb` `browser_download_url` lines are written to `${CACHE_FILE}`. Pass `--no-filter` to keep the full JSON in `${CACHE_FILE}` for `jq`.
- `get_gitlab_releases "<project-or-url>" [release]`: sets `METHOD=gitlab`, fetches release metadata from the GitLab API (`/releases/<release>/assets/links` when `release` is given, with `"latest"` mapped to `permalink/latest`, or `/releases` when omitted), and writes `.deb` `direct_asset_url` entries to `${CACHE_FILE}`. Invalid JSON responses are rejected without overwriting an existing cache file.
- `get_website "<url>" [curl-options...]`: sets `METHOD=website` and saves the response body to `${CACHE_FILE}`. Any extra flags after the URL are forwarded to `curl` (for example `--user-agent "${USER_AGENT}"` or `--ipv4`).

## Templates

Existing definitions in [01-main/packages/](https://github.com/wimpysworld/deb-get/tree/main/01-main/packages) provide further real-world examples.

### APT repository

`deb-get` converts `APT_REPO_URL`, `APT_REPO_OPTIONS`, and the signing key variable into `/etc/apt/sources.list.d/${APT_LIST_NAME}.sources` and deletes any matching `.list` file. Add `APT_PIN="true"` only when origin pinning is required, and `POST_INSTALL_NOTE` only when users need setup instructions.

ASCII-armored keyring (`*.asc`):

```bash
DEFVER=1
ARCHS_SUPPORTED="amd64 arm64 armhf"
CODENAMES_SUPPORTED="bookworm trixie sid jammy noble resolute"
ASC_KEY_URL=""
APT_LIST_NAME=""
APT_REPO_URL=""
APT_REPO_OPTIONS="arch=${HOST_ARCH}"
EULA=""
PRETTY_NAME=""
WEBSITE=""
SUMMARY=""
```

Binary keyring (`*.gpg`):

```bash
DEFVER=1
ARCHS_SUPPORTED="amd64 arm64 armhf"
CODENAMES_SUPPORTED="bookworm trixie sid jammy noble resolute"
GPG_KEY_URL=""
APT_LIST_NAME=""
APT_REPO_URL=""
APT_REPO_OPTIONS="arch=${HOST_ARCH}"
EULA=""
PRETTY_NAME=""
WEBSITE=""
SUMMARY=""
```

Key fetched from a keyserver by ID:

```bash
DEFVER=1
ARCHS_SUPPORTED="amd64 arm64 armhf"
CODENAMES_SUPPORTED="bookworm trixie sid jammy noble resolute"
GPG_KEY_ID=""
APT_LIST_NAME=""
APT_REPO_URL=""
APT_REPO_OPTIONS="arch=${HOST_ARCH}"
EULA=""
PRETTY_NAME=""
WEBSITE=""
SUMMARY=""
```

### Launchpad PPA

```bash
DEFVER=1
PPA="ppa:<person>/<archive>"
EULA=""
PRETTY_NAME=""
WEBSITE=""
SUMMARY=""
```

### GitHub Releases

Using `/releases/latest`:

```bash
DEFVER=1
ARCHS_SUPPORTED="amd64 arm64"
CODENAMES_SUPPORTED="bookworm trixie sid jammy noble resolute"
get_github_releases "<user-or-org>/<repository>" "latest"
if [ "${ACTION}" != "prettylist" ]; then
    URL=$(grep -m 1 "browser_download_url.*${HOST_ARCH}\.deb\"" "${CACHE_FILE}" | cut -d '"' -f 4)
    VERSION_PUBLISHED=$(cut -d '_' -f 2 <<< "${URL}")
fi
EULA=""
PRETTY_NAME=""
WEBSITE=""
SUMMARY=""
```

When upstream does not use `/releases/latest` or publishes prereleases alongside stable releases, omit the endpoint so `deb-get` lists `/releases` and filters out drafts and prereleases automatically:

```bash
get_github_releases "<user-or-org>/<repository>"
```

To query the raw GitHub API JSON with `jq` instead of `grep` and `cut`, pass `--no-filter`:

```bash
get_github_releases "<user-or-org>/<repository>" "latest" --no-filter
if [ "${ACTION}" != "prettylist" ]; then
    URL="$(jq -r --arg arch "${HOST_ARCH}" '.assets[] | select(.name | test($arch + "\\.deb$")) | .browser_download_url' "${CACHE_FILE}" | head -n 1)"
    VERSION_PUBLISHED="$(jq -r '.tag_name | ltrimstr("v")' "${CACHE_FILE}")"
fi
```

### Website download

HTML page:

```bash
DEFVER=1
ARCHS_SUPPORTED="amd64 arm64"
CODENAMES_SUPPORTED="bookworm trixie sid jammy noble resolute"
get_website "<website-url>"
if [ "${ACTION}" != "prettylist" ]; then
    URL=$(grep -m 1 "<pattern>" "${CACHE_FILE}" | cut -d '"' -f 2)
    VERSION_PUBLISHED=$(cut -d '_' -f 2 <<< "${URL}")
fi
EULA=""
PRETTY_NAME=""
WEBSITE=""
SUMMARY=""
```

JSON endpoint parsed with `jq`:

```bash
DEFVER=1
ARCHS_SUPPORTED="amd64 arm64"
get_website "https://example.com/releases/latest.json"
if [ "${ACTION}" != "prettylist" ]; then
    URL="$(jq -r '.download_url' "${CACHE_FILE}")"
    VERSION_PUBLISHED="$(jq -r '.version' "${CACHE_FILE}")"
fi
EULA=""
PRETTY_NAME=""
WEBSITE=""
SUMMARY=""
```

### Direct download

```bash
DEFVER=1
ARCHS_SUPPORTED="amd64 arm64"
CODENAMES_SUPPORTED="bookworm trixie sid jammy noble resolute"
if [ "${ACTION}" != "prettylist" ]; then
    URL=$(unroll_url "<redirect-url>")
    VERSION_PUBLISHED=$(cut -d '_' -f 2 <<< "${URL}")
fi
EULA=""
PRETTY_NAME=""
WEBSITE=""
SUMMARY=""
```
