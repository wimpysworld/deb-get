<!-- tailor:social-header:start -->
<p align="center">
  <a href="https://deb-get.wimpys.world"><picture><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/wimpysworld/deb-get/social-assets/hero-dark.svg"><img src="https://raw.githubusercontent.com/wimpysworld/deb-get/social-assets/hero-light.svg" alt="Deb Get"></picture></a>
</p>
<!-- tailor:social-header:end -->

<!-- tailor:social-links:start -->
<p align="center">
  <a href="https://bsky.app/profile/wimpys.world"><picture><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/wimpysworld/deb-get/social-assets/link-bluesky-dark.svg"><img src="https://raw.githubusercontent.com/wimpysworld/deb-get/social-assets/link-bluesky-light.svg" alt="Bluesky"></picture></a>
  <a href="https://wimpysworld.social/@martin"><picture><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/wimpysworld/deb-get/social-assets/link-mastodon-dark.svg"><img src="https://raw.githubusercontent.com/wimpysworld/deb-get/social-assets/link-mastodon-light.svg" alt="Mastodon"></picture></a>
  <a href="https://linkedin.com/in/martinwimpress"><picture><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/wimpysworld/deb-get/social-assets/link-linkedin-dark.svg"><img src="https://raw.githubusercontent.com/wimpysworld/deb-get/social-assets/link-linkedin-light.svg" alt="LinkedIn"></picture></a>
</p>
<!-- tailor:social-links:end -->

<!-- tailor:social-community:start -->
<p align="center">
  <a href="https://discord.com/invite/vUsydfP"><picture><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/wimpysworld/deb-get/social-assets/community-dark.svg"><img src="https://raw.githubusercontent.com/wimpysworld/deb-get/social-assets/community-light.svg" alt="Discord community"></picture></a>
</p>
<!-- tailor:social-community:end -->

`deb-get` provides an `apt-get`-like interface for finding, installing, and updating `.deb` packages published directly by upstream vendors. It curates over 500 packages for Debian, Ubuntu, and derivatives from official third-party APT repositories, Launchpad PPAs, GitHub Releases, GitLab Releases, and direct website downloads.

Browse the full catalogue in [01-main/README.md](01-main/README.md).

## Features

- **Familiar workflow**: uses `update`, `upgrade`, `install`, `reinstall`, `remove`, `purge`, `search`, and `show` with Bash and Fish tab completion.
- **Official upstream sources**: installs vendor-published `.deb` packages directly with no community repackaging.
- **Modern APT integration**: writes Deb822 `.sources` files under `/etc/apt/sources.list.d/`, migrates legacy `.list` entries, supports per-package APT origin pinning, and displays plain-text post-install notes.
- **Broad distribution support**: detects Debian, Ubuntu, and derivatives dynamically from `/etc/os-release` and `distro-info-data`.
- **Extensible**: supports additional `deb-get` repositories in `/etc/deb-get/` and local package overrides in `/etc/deb-get/99-local.d/`.

<!-- tailor:social-stats:start -->
<p align="center">
  <a href="https://github.com/wimpysworld/deb-get/pulse"><picture><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/wimpysworld/deb-get/social-assets/stats-dark.svg"><img src="https://raw.githubusercontent.com/wimpysworld/deb-get/social-assets/stats-light.svg" alt="Deb Get statistics"></picture></a>
</p>
<!-- tailor:social-stats:end -->

## Install

Install `deb-get` from the first-party, signed APT repository on [wimpys.world](https://apt.wimpys.world/#deb-get) for Debian, Ubuntu, and derivatives:

<!-- tailor:social-packages:start -->
<p align="center">
  <a href="https://apt.wimpys.world/#deb-get"><picture><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/wimpysworld/deb-get/social-assets/pkg-apt-dark.svg"><img src="https://raw.githubusercontent.com/wimpysworld/deb-get/social-assets/pkg-apt-light.svg" alt="Debian and Ubuntu"></picture></a>
</p>
<!-- tailor:social-packages:end -->

<details>
<summary>Bootstrap directly</summary>

```bash
sudo apt install curl distro-info-data jq
curl -sL https://raw.githubusercontent.com/wimpysworld/deb-get/main/deb-get | sudo -E bash -s install deb-get
```

</details>

<details>
<summary>Download the .deb package manually</summary>

Download the latest `.deb` from the [releases page](https://github.com/wimpysworld/deb-get/releases/latest) and install it with:

```bash
sudo apt-get install ./path/to/deb-get_<version>_all.deb
```

</details>

<!-- tailor:social-sponsors:start -->
<p align="center">
  <a href="https://github.com/sponsors/flexiondotorg"><picture><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/wimpysworld/deb-get/social-assets/sponsors-dark.svg"><img src="https://raw.githubusercontent.com/wimpysworld/deb-get/social-assets/sponsors-light.svg" alt="Deb Get sponsors"></picture></a>
</p>
<!-- tailor:social-sponsors:end -->

## Quick start

Run `deb-get` as your normal user without `sudo` (`deb-get` elevates privileges automatically when needed):

```bash
# Search available packages
deb-get search chrome

# Inspect a package and its upstream source
deb-get show google-chrome-stable

# Install a package
deb-get install google-chrome-stable

# Update package metadata and upgrade installed packages
deb-get update
deb-get upgrade

# Remove a package (add --remove-repo to also delete its APT source)
deb-get purge google-chrome-stable
```

If you manage many GitHub-hosted packages or run `deb-get` behind a shared IP or CI runner, export a read-only `DEBGET_TOKEN` to raise the GitHub API rate limit from 60 to 5,000 requests per hour. See [Package Updates and Security](https://github.com/wimpysworld/deb-get/wiki/Package-Updates-and-Security#github-api-rate-limits) in the wiki.

## Documentation

Full technical documentation lives in the [deb-get wiki](https://github.com/wimpysworld/deb-get/wiki):

- [Supported software catalogue](01-main/README.md) (500+ packages in `01-main`)
- [Commands](https://github.com/wimpysworld/deb-get/wiki/Commands) (CLI flags, environment variables, and cache paths)
- [Supported distributions](https://github.com/wimpysworld/deb-get/wiki/Supported-Distributions) (Debian, Ubuntu, derivatives, and rolling releases)
- [Package updates and security](https://github.com/wimpysworld/deb-get/wiki/Package-Updates-and-Security) (APT/Deb822, pinning, GitHub tokens, and download integrity)
- [External repositories and overrides](https://github.com/wimpysworld/deb-get/wiki/External-Repositories-and-Overrides) (custom repos and `/etc/deb-get/99-local.d/`)
- [Package definitions](https://github.com/wimpysworld/deb-get/wiki/Package-Definitions) (recipe variables, helpers, and templates)

## Contributing

Read [CONTRIBUTING.md](CONTRIBUTING.md) for commit and pull request rules, and [Adding Packages](https://github.com/wimpysworld/deb-get/wiki/Adding-Packages) in the wiki for package acceptance criteria and submission steps.

<!-- tailor:social-stars:start -->
<p align="center">
  <a href="https://github.com/wimpysworld/deb-get"><picture><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/wimpysworld/deb-get/social-assets/stars-dark.svg"><img src="https://raw.githubusercontent.com/wimpysworld/deb-get/social-assets/stars-light.svg" alt="Deb Get star history"></picture></a>
</p>
<!-- tailor:social-stars:end -->

<!-- tailor:social-contributors:start -->
<p align="center">
  <a href="https://github.com/wimpysworld/deb-get/graphs/contributors"><picture><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/wimpysworld/deb-get/social-assets/contributors-dark.svg"><img src="https://raw.githubusercontent.com/wimpysworld/deb-get/social-assets/contributors-light.svg" alt="Deb Get contributors"></picture></a>
</p>
<!-- tailor:social-contributors:end -->

<!-- tailor:social-footer:start -->
<p align="center">
  <a href="https://tailor.wimpys.world"><picture><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/wimpysworld/deb-get/social-assets/footer-dark.svg"><img src="https://raw.githubusercontent.com/wimpysworld/deb-get/social-assets/footer-light.svg" alt="Fitted by Tailor"></picture></a>
</p>
<!-- tailor:social-footer:end -->
