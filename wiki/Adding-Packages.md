# Adding packages

This guide explains what software qualifies for the `deb-get` main repository (`01-main`) and how to submit a package definition. Coding agents apply this policy through the `vet-package` skill in [`.agents/skills/vet-package`](https://github.com/wimpysworld/deb-get/tree/main/.agents/skills/vet-package). For general repository rules (commit format, pull request rules, and AI-assisted contributions), see [CONTRIBUTING.md](https://github.com/wimpysworld/deb-get/blob/main/CONTRIBUTING.md).

## Inclusion policy

A package in `01-main` must meet every eligibility rule and break none of the exclusions. When a case is borderline, say so in the issue or pull request with the evidence, and a maintainer decides.

Stars and download counts are not requirements. Reviewers use them, together with Homebrew, nixpkgs, the AUR and curated lists, only as corroboration that a project is real and in use.

### Eligibility

- **Vendor-published `.deb`.** The upstream vendor, project or maintainer publishes the `.deb` on GitHub or GitLab releases, its own download server, its own apt repository, or its own Launchpad PPA. Source builds, tarballs, bare binaries and community repackages are not accepted.
- **Actively maintained.** At least two releases published a `.deb`, and the latest one is less than 12 months old.
- **Stable releases.** Projects that publish only nightly, beta or prerelease builds are not accepted. A release candidate that upstream marks as stable (for example `3.4.1-rc2`) is not accepted either, because the final `3.4.1` sorts lower under dpkg version ordering and users would never be offered it.
- **Dynamic version detection.** The recipe reads the version from a release API, a vendor JSON or YAML update feed, a redirect to a versioned URL, or an apt repository index. Hardcoded versions, HTML scraping and versions found only in a `Content-Disposition` header are not accepted.
- **Installs on current releases.** The `.deb` installs on Debian bookworm or Ubuntu noble or later, with dependencies from the official archives or the same vendor source. A package whose highest GLIBC symbol is 2.40 or newer does not install on noble and is not accepted.
- **Baseline CPU support.** An amd64 `.deb` built only for x86-64-v3 or later is not accepted, because it installs and then fails on older CPUs.
- **A clean package name.** The `Package:` name is lowercase, is not in `01-main/manifest` (including commented entries), and the upstream project is not already packaged under another name. Mixed-case names are not accepted, because `deb-get` compares them with the lowercase names that dpkg reports.
- **Redistribution.** The licence permits redistribution, or a closed-source vendor publishes the `.deb` itself.

### Debian and Ubuntu archives

- An app that any Debian suite (including sid and experimental) or Ubuntu series (including the development series) already ships is accepted only when the vendor `.deb` version is strictly newer, under dpkg version ordering with epochs included, than the newest archive version. State both versions in the pull request.
- A `Package:` name that belongs to an unrelated archive package is not accepted.
- Packages that replace the Linux kernel, Mesa or other components of the hardware enablement stack (HWE) are not accepted.

### Exclusions

Any one of these rejects a package:

- Cryptocurrency wallets, miners, trading tools and web3 tools.
- Malware signals: obfuscated binaries, a publisher that imitates a known brand, a typosquatted name, or a binary that does not match the source it claims.
- Mass-produced AI output: a template README, features that the code does not have, generated screenshots, or a commit history that does not support the size of the project. New, small and AI-assisted projects are welcome when the code stands up.
- Piracy and cracking tools, cheats, spyware, and apps that stream or download content from a commercial service without the user's own account.
- Telemetry that the user cannot turn off. Telemetry with a setting, environment variable, command or flag that turns it off is accepted; name the switch in the pull request.
- Electron or Tauri wrappers around a website, and forks or rebrands of an eligible original.
- Kernel modules and DKMS packages, including a hard dependency on one.

### Maintainer scripts

Reviewers read every `preinst`, `postinst`, `prerm` and `postrm`. A package is not accepted when a script:

- downloads code;
- adds apt sources or signing keys, or changes anything under `/etc/apt`;
- enables or starts a system service (a unit shipped disabled is fine);
- writes files that dpkg does not track for the package, such as udev rules, `ld.so.conf.d` entries, cron jobs or copied systemd units (ship them as package files instead);
- changes or deletes files that belong to another package.

These patterns are accepted: refreshing desktop, MIME and icon caches; `update-alternatives` for the package's own binary; setting the setuid bit on the package's own `chrome-sandbox`; symlinks in `/usr/bin` to the package's own files; and the stock electron-builder AppArmor step, which copies the package's own profile to `/etc/apparmor.d`, loads it, and removes it in `postrm`.

### Vendor apt repositories

- The repository carries only the vendor's own packages. General-purpose repositories whose other packages replace archive packages (for example `libpq5` or container runtimes) are not accepted.
- The signing key verifies the repository's `InRelease` or `Release.gpg`, and it does not expire within the next 60 days.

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
