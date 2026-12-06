# The base URL

It is the URL that is used as base to build the URLs to download all the files from the external repository. It must be in a format so that the following gives the URLs of the manifest file and the package definition files:

```bash
${REPO_URL}/manifest
${REPO_URL}/packages/${APP}
```

The URL can point to any HTTP(S) server, as long as the URLs above correctly provide the desired files. Ideally, to prevent unnecessary traffic and slow repository updates, the server should support the `Last-Modified`/`If-Modified-Since` HTTP headers.

As an example, the base URL of an external repository hosted in a GitHub repository would be:

```
https://raw.githubusercontent.com/<user-organization>/<repository>/<branch>
```

# The manifest file

This is the most important file in an external repository, since without it nothing else would work. Its first line must always contain the base URL of the repository. The following lines must contain the names of the package definition files present in the `packages` path, one per line, ideally sorted and without repetition. They can also be commented (starting with `#`), in which case the package definition file is considered deprecated. **No file declared in the manifest should be missing, or else the caching mechanism will break**. The manifest body must list relative package paths only; absolute URLs (lines containing `://`) are ignored, because they would let a manifest redirect downloads to other hosts.

# The package definition files

A package definition file is a bash script whose purpose is to define the required information about a package. Since it is not meant to be executed by itself, but rather sourced by `deb-get`, it does not need to have the bash shebang or be set as executable. It also does not have the `.sh` extension.

Create a package definition file named `<the-package-name>` in the `packages` path in the repository, where `<the-package-name>` **must** be **exactly** the `Package:` name shown using `apt show`. Then add `<the-package-name>` to the `manifest` file.

The variables defined in the package definition file are the following:

* `DEFVER`: An integer greater than or equal to `1` that represents the version of the package definition. It must be incremented every time `ASC_KEY_URL`, `GPG_KEY_URL`, `APT_REPO_URL`, `APT_REPO_OPTIONS`, `APT_PIN` or `PPA` are added, changed or removed, or the package installation method changes.
* `ARCHS_SUPPORTED`: A space-separated list of supported architectures, following the format used by `dpkg --print-architecture`.
* `CODENAMES_SUPPORTED`: A space-separated list of supported upstream release filters. Each entry may be an exact `UPSTREAM_CODENAME` (such as `bookworm`, `trixie`, `noble`, `resolute`, `sid`), a bare `UPSTREAM_ID` (`debian` or `ubuntu`), or a numeric minimum release floor (`debian>=13`, `ubuntu>=24.04`). On Debian `sid` (`UPSTREAM_RELEASE=unstable`), any `debian>=N` floor matches. Use numeric floors only for release-independent `.deb` packages or suite-independent repositories; keep exact codenames whenever `URL` or `APT_REPO_URL` interpolates `UPSTREAM_CODENAME` or `UPSTREAM_RELEASE`.
* `ASC_KEY_URL`: A URL to the ASCII-armored keyring file.
* `GPG_KEY_URL`: A URL to the binary keyring file.
* `GPG_KEY_ID`: The Key ID to be fetched from a keyserver.
* `APT_LIST_NAME`: The base name of the Deb822 `/etc/apt/sources.list.d/<APT_LIST_NAME>.sources` file (without the `.sources` extension) and its `/usr/share/keyrings/<APT_LIST_NAME>-archive-keyring.gpg` keyring. When `deb-get` writes the `.sources` file, it removes any matching legacy `/etc/apt/sources.list.d/<APT_LIST_NAME>.list` file.
* `APT_REPO_URL`: The one-line APT repository entry (`<uri> <suite> [components...]`). `deb-get` converts it automatically into a Deb822 `.sources` stanza (`Types: deb`, `URIs:`, `Suites:`, and `Components:` when present). It handles multi-component suites and flat repositories whose suite ends with `/` (such as `/`, `./`, or `amd64/`, omitting `Components:`).
* `APT_REPO_OPTIONS`: Space-separated one-line APT options (such as `arch=amd64,arm64`, `by-hash=force`, `pdiffs=no`, or `inrelease-path=...`). `deb-get` converts them into Deb822 fields (`Architectures:`, `By-Hash:`, `PDiffs:`, `InRelease-Path:`, and title-cased names for other options). Comma-separated values become space-separated lists, and `+=` or `-=` add `-Add` or `-Remove` field suffixes. `deb-get` sets `Signed-By:` from the repository keyring automatically, and `signed-by=` or `signed-by+=` overrides or extends it.
* `APT_PIN`: Optional APT pinning toggle for `apt` and `ppa` packages. Set `APT_PIN="true"` to write `/etc/apt/preferences.d/99-deb-get-<app>.pref` (replacing any character in `${APP}` outside `[A-Za-z0-9._-]` with `_`). That file pins `Package: <app>` to `Pin: origin "<host>"` at `Pin-Priority: 1001`, using the hostname from the repository URI. Use this when a third-party `.deb` needs priority over a distribution package such as an Ubuntu transitional Snap package. `deb-get` deletes the pin file on `remove` and `purge` (even without `--remove-repo`). It also rolls back a new pin on install failure and updates it when `DEFVER` changes.
* `PPA`: The PPA address, following the format used by `apt-add-repository`, including the `ppa:` prefix.
* `URL`: The URL to the `*.deb` file that will be downloaded. The name of the file must be the last thing at the end of it.
* `VERSION_PUBLISHED`: The version of the package.
* `EULA`: An End User License Agreement message for packages that have them.
* `POST_INSTALL_NOTE`: Optional plain-text guidance printed once after `apt-get` finishes on `deb-get install` or `deb-get reinstall` (for `apt`, `ppa`, and `.deb` downloads from `direct`, `github`, `gitlab`, or `website` packages). It is declarative text, not an executable hook, so `deb-get` prints each non-empty line literally without shell evaluation. `deb-get` omits it on non-install commands (`list`, `search`, `update`, `upgrade`, `remove`, `purge`, `show`, `prettylist`, `csvlist`), up-to-date no-ops, and failed installs.
* `PRETTY_NAME`: The brand name of the software.
* `WEBSITE`: A URL to the official website for the software.
* `SUMMARY`: A brief description of what the software is and does.

`ARCHS_SUPPORTED`, `CODENAMES_SUPPORTED`, `APT_LIST_NAME`, `APT_REPO_OPTIONS`, `APT_PIN`, `EULA` and `POST_INSTALL_NOTE` are optional and can be omitted when not needed. `ARCHS_SUPPORTED` defaults to `amd64`, and `APT_LIST_NAME` defaults to `${APP}`. The URLs must use the HTTPS protocol whenever possible (i.e. except when using HTTPS would not work). Both `curl` and `jq` are required runtime dependencies checked at startup, so package definitions can use `curl` for direct HTTP requests and `jq` to parse JSON. To ensure the optimal performance of the commands `prettylist` and `csvlist`, if more complex operations (such as `curl`, `unroll_url`, `jq` or `grep` over `${CACHE_FILE}`) are needed to define the variables (most likely `URL` and `VERSION_PUBLISHED`), they (and the variables that depend on them) must be wrapped by the following condition:

```bash
if [ "${ACTION}" != prettylist ]; then
    # Code goes here
fi
```

`APT_REPO_URL`, `PPA`, `PRETTY_NAME`, `WEBSITE`, `SUMMARY` and the calls to `get_github_releases`, `get_gitlab_releases` or `get_website` must never be wrapped by the condition above.

The environment variables available to the package definition file are the following:

* `CACHE_DIR`: The path to `deb-get` cache, `/var/cache/deb-get`.
* `HOST_CPU`: The CPU architecture of the host system, as output by `uname -m`. Supported values are `aarch64`, `armv7l` and `x86_64`.
* `HOST_ARCH`: The CPU architecture of the host system, as output by `dpkg --print-architecture`.
* `OS_ID`: The id of the OS (from `lsb_release --id --short` if installed, otherwise capitalised `ID` from `/etc/os-release`). Prefer `UPSTREAM_ID` in package definitions so derivatives work automatically.
* `OS_ID_PRETTY`: The brand name of the OS (from `NAME` or `PRETTY_NAME` in `/etc/os-release`).
* `OS_CODENAME`: The codename of the OS (from `VERSION_CODENAME` in `/etc/os-release`, falling back to `lsb_release --codename --short`). Prefer `UPSTREAM_CODENAME` in package definitions so derivatives work automatically.
* `UPSTREAM_ID`: The id of the upstream distribution. Supported values are `ubuntu` and `debian`.
* `UPSTREAM_CODENAME`: The codename of the upstream distribution, resolved dynamically against `/usr/share/distro-info/{debian,ubuntu}.csv` (for example `bookworm`, `trixie`, `forky`, `sid`, `jammy`, `noble`, `resolute`).
* `UPSTREAM_RELEASE`: The release version of the upstream distribution.
* `ACTION`: The command being executed by `deb-get`. Supported values are `update`, `upgrade`, `show`, `install`, `reinstall`, `remove`, `purge`, `prettylist` and `fix-installed`. `ACTION` for `csvlist` is `prettylist`.
* `APP`: The name of the package.
* `CACHE_FILE`: The path to the cached file for `website`, `github` and `gitlab` packages.
* `USER_AGENT`: A browser user-agent string populated with `${HOST_CPU}`, for passing `--user-agent "${USER_AGENT}"` to `get_website` when a site blocks the default `deb-get/${VERSION}` user-agent.

The helper functions available to the package definition file are the following. All HTTP helpers use `curl` and send `User-Agent: deb-get/${VERSION}` (`DEBGET_USER_AGENT`) by default:

* `unroll_url "<url>"`: Follows HTTP and HTML meta-refresh redirects with `curl` and returns the final URL.
* `get_github_releases "<org/repo>" [endpoint] [--no-filter]`: Sets `METHOD` to `github`, fetches release metadata from the GitHub API with `curl`, and validates the JSON with `jq`. Pass `"latest"` as `endpoint` to fetch `/releases/latest`, or omit `endpoint` to list `/releases`. When listing `/releases`, `draft` entries are excluded and `prerelease` entries are excluded automatically whenever stable releases exist, falling back to non-draft releases only if upstream publishes no stable releases. By default, only `browser_download_url` lines matching `.deb` are written to `CACHE_FILE`. Pass `--no-filter` to write the full JSON to `CACHE_FILE` so the package definition can query it with `jq`.
* `get_gitlab_releases "<project-or-url>" [release]`: Sets `METHOD` to `gitlab`, fetches release metadata from the GitLab API with `curl` (either `/releases/<release>/assets/links` when `release` is set, with `"latest"` mapped to `permalink/latest`, or `/releases` when omitted), and extracts `.deb` `direct_asset_url` entries via `jq` into `CACHE_FILE`. Invalid or non-array JSON responses are rejected without overwriting an existing `CACHE_FILE`.
* `get_website "<url>" [curl-options...]`: Sets `METHOD` to `website` and saves the response body to `CACHE_FILE` using `curl`. Extra `curl` flags after the URL are forwarded to `curl`, for example `--user-agent "${USER_AGENT}"` when a website requires a browser user-agent, or `--ipv4`.

Use the following package definition templates as reference for adding a new package to the repository, according to the installation method of the package. The package definition files already implemented in the main repository can serve as further reference.

## APT repository

`deb-get` converts `APT_REPO_URL`, `APT_REPO_OPTIONS`, and the keyring variable automatically into a Deb822 `/etc/apt/sources.list.d/${APT_LIST_NAME}.sources` file and deletes any matching legacy `.list` file. Add `APT_PIN="true"` only when the package needs an APT origin pin, and add `POST_INSTALL_NOTE="..."` when users need plain-text post-install guidance.

If the keyring file is in the ASCII-armored format (extension `*.asc`), use this template:

```bash
DEFVER=1
ARCHS_SUPPORTED="amd64 arm64 armhf"
CODENAMES_SUPPORTED="buster bullseye bookworm trixie sid focal jammy noble resolute"
ASC_KEY_URL=""
APT_LIST_NAME=""
APT_REPO_URL=""
APT_REPO_OPTIONS="arch=${HOST_ARCH}"
EULA=""
PRETTY_NAME=""
WEBSITE=""
SUMMARY=""
```

If the keyring file is in the binary format instead (extension `*.gpg`), use this template:

```bash
DEFVER=1
ARCHS_SUPPORTED="amd64 arm64 armhf"
CODENAMES_SUPPORTED="buster bullseye bookworm trixie sid focal jammy noble resolute"
GPG_KEY_URL=""
APT_LIST_NAME=""
APT_REPO_URL=""
APT_REPO_OPTIONS="arch=${HOST_ARCH}"
EULA=""
PRETTY_NAME=""
WEBSITE=""
SUMMARY=""
```

If the keyring file must be fetched from a keyserver by ID use this template:

```bash
DEFVER=1
ARCHS_SUPPORTED="amd64 arm64 armhf"
CODENAMES_SUPPORTED="buster bullseye bookworm trixie sid focal jammy noble resolute"
GPG_KEY_ID=""
APT_LIST_NAME=""
APT_REPO_URL=""
APT_REPO_OPTIONS="arch=${HOST_ARCH}"
EULA=""
PRETTY_NAME=""
WEBSITE=""
SUMMARY=""
```

## Launchpad PPA

`deb-get` converts Launchpad PPAs into Deb822 `.sources` files under `/etc/apt/sources.list.d/` and supports optional `APT_PIN="true"` and `POST_INSTALL_NOTE`.

```bash
DEFVER=1
PPA="ppa:<person>/<archive>"
EULA=""
PRETTY_NAME=""
WEBSITE=""
SUMMARY=""
```

## GitHub releases

Replace `<user-organization>` and `<repository>` with the correct values:

```bash
DEFVER=1
ARCHS_SUPPORTED="amd64 arm64 armhf"
CODENAMES_SUPPORTED="buster bullseye bookworm trixie sid focal jammy noble resolute"
get_github_releases "<user-organization>/<repository>" "latest"
if [ "${ACTION}" != prettylist ]; then
    URL=$(grep -m 1 "browser_download_url.*\.deb\"" "${CACHE_FILE}" | cut -d <delimiter> -f <field>)
    VERSION_PUBLISHED=$(cut -d <delimiter> -f <field> <<< "${URL/v/}")
fi
EULA=""
PRETTY_NAME=""
WEBSITE=""
SUMMARY=""
```

When upstream does not use `/releases/latest` or publishes prereleases alongside stable releases, omit the endpoint to list `/releases` (`deb-get` excludes drafts and prereleases automatically when stable releases exist):

```bash
get_github_releases "<user-organization>/<repository>"
```

When you want to parse the GitHub API JSON directly with `jq` instead of using `grep` and `cut`, pass `--no-filter` so `CACHE_FILE` retains the JSON payload:

```bash
get_github_releases "<user-organization>/<repository>" "latest" --no-filter
if [ "${ACTION}" != prettylist ]; then
    URL="$(jq -r --arg arch "${HOST_ARCH}" '.assets[] | select(.name | test($arch + "\\.deb$")) | .browser_download_url' "${CACHE_FILE}" | head -n 1)"
    VERSION_PUBLISHED="$(jq -r '.tag_name | ltrimstr("v")' "${CACHE_FILE}")"
fi
```

## Website download

For an HTML download page, fetch the page with `get_website`. Append `curl` flags after the URL when needed, for example `--user-agent "${USER_AGENT}"` for sites that block `deb-get/${VERSION}` or `--ipv4`:

```bash
DEFVER=1
ARCHS_SUPPORTED="amd64 arm64 armhf"
CODENAMES_SUPPORTED="buster bullseye bookworm trixie sid focal jammy noble resolute"
get_website "<website>"
if [ "${ACTION}" != prettylist ]; then
    URL=$(grep -m 1 "<pattern>" "${CACHE_FILE}" | cut -d <delimiter> -f <field>)
    VERSION_PUBLISHED=$(cut -d <delimiter> -f <field> <<< "${URL}")
fi
EULA=""
PRETTY_NAME=""
WEBSITE=""
SUMMARY=""
```

When the upstream endpoint returns JSON, fetch it with `get_website` and parse `${CACHE_FILE}` with `jq`:

```bash
DEFVER=1
ARCHS_SUPPORTED="amd64 arm64"
get_website "https://example.com/releases/latest.json"
if [ "${ACTION}" != prettylist ]; then
    URL="$(jq -r '.download_url' "${CACHE_FILE}")"
    VERSION_PUBLISHED="$(jq -r '.version' "${CACHE_FILE}")"
fi
EULA=""
PRETTY_NAME=""
WEBSITE=""
SUMMARY=""
```

## Direct download

```bash
DEFVER=1
ARCHS_SUPPORTED="amd64 arm64 armhf"
CODENAMES_SUPPORTED="buster bullseye bookworm trixie sid focal jammy noble resolute"
if [ "${ACTION}" != prettylist ]; then
    URL=$(unroll_url "<website>")
    VERSION_PUBLISHED=$(cut -d <delimiter> -f <field> <<< "${URL}")
fi
EULA=""
PRETTY_NAME=""
WEBSITE=""
SUMMARY=""
```
