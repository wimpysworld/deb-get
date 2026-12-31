# External repositories and overrides

`deb-get` resolves package definitions by priority from `00` to `99`. When two sources define the same package name, the higher priority wins:

- `00`: builtin definitions inside the `deb-get` script.
- `01`: the official `deb-get` main repository (`01-main`).
- `02` to `98`: external `deb-get` repositories configured in `/etc/deb-get/`.
- `99`: local custom user includes in `/etc/deb-get/99-local.d/`.

## Adding an external repository

Add an external repository when you want to install packages outside the scope of `01-main` or maintain an organisation-wide catalogue.

1. Create `/etc/deb-get/<priority>-<repo>.repo` containing the repository base URL on its first line, where `<priority>` is a two-digit number from `00` to `99` and `<repo>` is a unique name.
2. Run `deb-get update` to download the manifest and package definitions.

## Custom user includes (local overrides)

Use `/etc/deb-get/99-local.d/` to test a new package definition before submitting a pull request, or to override a package locally without modifying the main repository cache.

1. Create `/etc/deb-get/99-local.d/` if it does not exist.
2. Place package definition files directly inside `/etc/deb-get/99-local.d/` (for example `/etc/deb-get/99-local.d/myapp`).
3. Match the filename **exactly** to the `Package:` name of the `.deb`. See [Package Definitions](Package-Definitions) for the file format.

`deb-get` sources every file in `/etc/deb-get/99-local.d/` after all configured repositories:

- For new packages not present in `01-main`, `deb-get` prints a reminder with a link to submit the package upstream.
- For packages that override an existing definition, `deb-get` prints a conflict warning so you remember to remove the local file once your change lands upstream.

## Hosting an external repository

An external repository is an HTTPS server that serves a `manifest` file and a `packages/` directory under a single `https://` base URL (`${REPO_URL}`). `deb-get update` skips repositories whose base URL does not start with `https://`.

### Base URL

`deb-get` builds file URLs from `${REPO_URL}` as:

```text
${REPO_URL}/manifest
${REPO_URL}/packages/${APP}
```

To avoid redundant transfers during `deb-get update`, host the files on a server that supports `Last-Modified` and `If-Modified-Since` HTTP headers.

For a repository hosted on GitHub, the base URL looks like:

```text
https://raw.githubusercontent.com/<user-or-org>/<repository>/<branch>
```

### Manifest file

The `manifest` file drives repository updates:

- The first line must contain the repository's base URL.
- Each subsequent line lists one package definition filename inside `packages/`, ideally sorted under `LC_ALL=C` with no duplicates.
- Lines starting with `#` mark a package definition as deprecated.
- Every active entry listed in `manifest` must exist under `packages/`, or repository caching will fail.
- Entries must be relative package names only. `deb-get` ignores lines containing `://` so a manifest cannot redirect downloads to another host.

For the format of files inside `packages/`, see [Package Definitions](Package-Definitions).
