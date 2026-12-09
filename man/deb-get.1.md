---
author: Martin Wimpress
date: December 2026
footer: deb-get
header: deb-get User Manual
section: 1
title: deb-get
---

# NAME

deb-get - apt-get functionality for third-party .deb packages

# SYNOPSIS

**deb-get** *COMMAND* [*OPTIONS*]... [*PACKAGE*...]

```
deb-get {update [--repos-only] [--quiet] | upgrade [--dg-only] | show <pkg list> | install <pkg list>
        | reinstall <pkg list> | remove [--remove-repo] <pkg list>
        | purge [--remove-repo] <pkg list>
        | search [--include-unsupported] <regex> | cache | clean
        | list [--include-unsupported] [--raw|--installed|--not-installed]
        | prettylist [<repo>] | csvlist [<repo>] | fix-installed [--old-apps]
        | help | version}
```

# DESCRIPTION

**deb-get** provides a high-level command-line interface to find, install,
update, and remove `.deb` packages published by upstream vendors in third-party
APT repositories, Launchpad PPAs, GitHub Releases, GitLab Releases, or direct
website downloads.

Run **deb-get** as your normal user rather than under **sudo**(8). **deb-get**
elevates privileges automatically when writing cache files or invoking
**apt-get**(8), keeping shell environment variables such as **DEBGET_TOKEN**
intact.

# COMMANDS

**update** [**--repos-only**] [**--quiet**]
:   Resynchronise package index files from their sources. When **--repos-only**
    is provided, only initialise and update **deb-get**'s external repositories
    without running **apt-get update** or checking installed packages. When
    **--quiet** is provided, fetch repository updates without progress
    feedback.

**upgrade** [**--dg-only**]
:   Install the newest versions of installed packages. When **--dg-only** is
    provided, upgrade only packages installed via **deb-get**.

**install** *pkg*...
:   Install or upgrade one package, or a space-separated list of packages.

**reinstall** *pkg*...
:   Reinstall one or more packages. For `apt` and `ppa` packages, also refresh
    the APT `.sources` and pin files, and install the keyring if missing.

**remove** [**--remove-repo**] *pkg*...
:   Remove one or more installed packages while keeping configuration files.
    When **--remove-repo** is provided, also remove the APT repository and
    keyring for `apt` and `ppa` packages. Any **deb-get** APT pin file is
    always removed.

**purge** [**--remove-repo**] *pkg*...
:   Remove one or more installed packages and delete their configuration files.
    When **--remove-repo** is provided, also remove the APT repository and
    keyring for `apt` and `ppa` packages. Any **deb-get** APT pin file is
    always removed.

**clean**
:   Clear retrieved package files from `/var/cache/deb-get`.

**search** [**--include-unsupported**] *regex*
:   Search available packages using a **regex**(7) pattern and display matches.
    When **--include-unsupported** is provided, include packages with
    unsupported architecture or upstream codename, including Launchpad PPAs on
    Debian-derived distributions.

**show** *pkg*...
:   Display metadata for one or more packages, including install source and
    update mechanism.

**list** [**--include-unsupported**] [**--raw**|**--installed**|**--not-installed**]
:   List packages available through **deb-get**. With no option, list all
    supported packages and show installed status (slower). **--include-unsupported**
    includes unsupported architectures, codenames, and Debian PPAs (faster).
    **--raw** lists all packages without checking install status (faster).
    **--installed** lists only installed packages (faster). **--not-installed**
    lists only packages not currently installed (faster).

**prettylist** [*repo*]
:   Output a Markdown table of packages in *repo* (default `01-main`). Includes
    `00-builtin` when *repo* is `00-builtin` or `01-main`. Used by maintainers
    to regenerate `01-main/README.md`.

**csvlist** [*repo*]
:   Output a CSV list of packages in *repo* (default `01-main`) for third-party
    wrappers. Includes `00-builtin` when *repo* is `00-builtin` or `01-main`.

**cache**
:   List the contents of `/var/cache/deb-get`.

**fix-installed** [**--old-apps**]
:   Refresh installed packages whose definitions changed (`DEFVER` increment).
    **--old-apps** transitions legacy definitions to the current format and is
    intended for internal use.

**help**
:   Display built-in usage text.

**version**
:   Display the installed **deb-get** version.

# ENVIRONMENT

**DEBGET_TOKEN**
:   Dedicated GitHub API token (highest precedence) to raise the GitHub REST
    API rate limit from 60 to 5,000 requests per hour.

**GH_TOKEN**
:   GitHub API token checked when **DEBGET_TOKEN** is unset.

**GITHUB_TOKEN**
:   GitHub API token checked when **DEBGET_TOKEN** and **GH_TOKEN** are unset.

**DEBGET_CACHE_RTN**
:   Metadata cache retention time in minutes (default: `60`).

# FILES

`/etc/deb-get/<priority>-<repo>.repo`
:   External **deb-get** repository definitions. The first line holds the
    repository base URL.

`/etc/deb-get/99-local.d/`
:   Optional directory for local user package definitions and overrides.

`/var/cache/deb-get/`
:   Local cache for downloaded `.deb` archives and upstream release metadata.

`/etc/apt/sources.list.d/<name>.sources`
:   Deb822 APT source files written by **deb-get** for `apt` and `ppa`
    packages.

`/etc/apt/preferences.d/99-deb-get-<app>.pref`
:   Per-package APT origin pin files written for packages with `APT_PIN="true"`.

`/usr/share/keyrings/<name>-archive-keyring.gpg`
:   Signing keyrings installed by **deb-get**.

# EXAMPLES

Search for a package and inspect its metadata:

```bash
deb-get search chrome
deb-get show google-chrome-stable
```

Install a package:

```bash
deb-get install google-chrome-stable
```

Update metadata and upgrade only **deb-get**-managed packages:

```bash
deb-get update
deb-get upgrade --dg-only
```

Run an update with a GitHub CLI token for higher API rate limits:

```bash
GH_TOKEN="$(gh auth token)" deb-get update
```

# BUGS

Report bugs and request packages at:
<https://github.com/wimpysworld/deb-get/issues>

# SEE ALSO

**apt-get**(8), **dpkg**(1), **regex**(7)

Full documentation: <https://github.com/wimpysworld/deb-get/wiki>

Source repository: <https://github.com/wimpysworld/deb-get>
