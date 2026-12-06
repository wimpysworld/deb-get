# deb-get wiki

`deb-get` installs and updates `.deb` packages published by upstream vendors in third-party APT repositories, Launchpad PPAs, GitHub Releases, GitLab Releases, and direct website downloads.

## Why deb-get exists

Third-party APT repositories and direct `.deb` downloads are a permanent part of the Debian and Ubuntu ecosystem. Many vendors publish official `.deb` packages directly because:

- The software is not yet packaged in the official Debian or Ubuntu archives.
- Upstream ships faster than distribution release cycles.
- Licensing terms prevent Debian or Ubuntu from redistributing the package.

`deb-get` provides a curated index of over 500 vendor-published `.deb` packages with a familiar `apt-get` command line. It draws inspiration from Software Boutique, the graphical application included in [Ubuntu MATE](https://ubuntu-mate.org) since 2015.

Browse the full catalogue of supported applications in [01-main/README.md](https://github.com/wimpysworld/deb-get/blob/main/01-main/README.md).

## Guides

### Using deb-get

- [Commands](Commands): full command reference, options, environment variables, and cache paths.
- [Supported Distributions](Supported-Distributions): Debian, Ubuntu, derivative detection, rolling releases, and release filtering.
- [Package Updates and Security](Package-Updates-and-Security): how APT/PPA and direct updates work, Deb822 `.sources`, APT pinning, GitHub API tokens, and download integrity.

### Extending deb-get

- [External Repositories and Overrides](External-Repositories-and-Overrides): adding third-party `deb-get` repositories, hosting your own repository, and creating local package overrides.
- [Package Definitions](Package-Definitions): complete specification for recipe variables, environment variables, helper functions, and templates.

### Contributing and community

- [Adding Packages](Adding-Packages): package acceptance rules, pull request workflow, CI checks, and maintainer notes.
- [Related Projects](Related-Projects): similar tools in the Linux packaging ecosystem and press coverage.
