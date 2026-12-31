# Supported distributions

`deb-get` supports Debian, Ubuntu, and distributions derived from either of them.

## How distribution detection works

`deb-get` reads `/etc/os-release` directly and validates release codenames dynamically against `/usr/share/distro-info/` (provided by `distro-info-data`). It does not rely on a hardcoded derivative allowlist and has no hard dependency on `lsb-release`.

- **Ubuntu**: releases listed in `/usr/share/distro-info/ubuntu.csv`, plus development releases as soon as `distro-info-data` includes the new codename.
- **Debian**: `sid` and releases listed in `/usr/share/distro-info/debian.csv` (suite aliases such as `stable` and `testing` resolve to their concrete release codename, for example `trixie` or `forky`, not the literal alias).
- **Derivatives**: any distribution based on Ubuntu or Debian, including Linux Mint, LMDE, Pop!_OS, elementary OS, Zorin OS, KDE Neon, TUXEDO OS, Devuan, Parrot Security, MX Linux, Raspberry Pi OS, PikaOS, and rolling Debian derivatives such as Kali Linux.

To identify a derivative, `deb-get` resolves the upstream family (`ubuntu` or `debian`) from `ID`, `ID_LIKE`, or upstream release metadata. It then resolves the upstream codename from:

1. `UBUNTU_CODENAME`, `DEBIAN_CODENAME`, `VERSION_CODENAME`, or `DEBIAN_VERSION_FULL` in `/etc/os-release`
2. `/etc/debian_version`
3. `/etc/upstream-release/lsb-release`
4. `apt-cache policy`
5. Dynamic Debian Testing lookup for `*-rolling` Debian derivatives

## Rolling Debian derivatives

On rolling Debian derivatives such as Kali Linux or Debian `sid`, direct `.deb` packages (`github`, `gitlab`, `website`, and `direct`) work without modifying APT sources. Third-party `apt` repositories may conflict with fast-moving rolling dependencies, so inspect dependencies before adding external APT repositories on rolling systems.

## Per-package release and architecture filtering

Each package definition can restrict which hosts it supports:

- `ARCHS_SUPPORTED`: space-separated `dpkg` architecture names (defaults to `amd64`).
- `CODENAMES_SUPPORTED`: space-separated upstream release filters, using exact codenames (such as `bookworm`, `trixie`, `noble`, `resolute`, `sid`), bare family names (`debian`, `ubuntu`), or numeric release floors (`debian>=13`, `ubuntu>=24.04`).
- Launchpad PPAs (`PPA="..."`): apply only to Ubuntu and Ubuntu derivatives.

To inspect every package regardless of host architecture or release restrictions, pass `--include-unsupported`:

```bash
deb-get list --include-unsupported
deb-get search --include-unsupported <regex>
```
