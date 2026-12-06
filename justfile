# Requires just 1.23.0 or later.
set allow-duplicate-recipes

import 'just/loader.just'

# List available recipes
default:
    @just --list

# Build and lint the man page from man/deb-get.1.md
man:
    #!/usr/bin/env bash
    set -euo pipefail
    pandoc --standalone --from markdown-smart --to man man/deb-get.1.md -o man/deb-get.1
    warnings="$(groff -man -Tutf8 -ww -z man/deb-get.1 2>&1)" || {
        printf '%s\n' "${warnings}" >&2
        exit 1
    }
    if [[ -n "${warnings}" ]]; then
        printf '%s\n' "${warnings}" >&2
        exit 1
    fi

# Bump deb-get VERSION if needed and create a local bare release tag: just release 0.5.0
release VERSION:
    #!/usr/bin/env bash
    set -euo pipefail

    version="{{VERSION}}"
    if [[ ! "${version}" =~ ^[0-9]+\.[0-9]+\.[0-9]+$ ]]; then
        echo "Error: VERSION must be semver x.y.z (e.g., 0.5.0)" >&2
        exit 1
    fi

    branch="$(git branch --show-current)"
    if [[ "${branch}" != "main" ]]; then
        echo "Error: must be on main branch (currently on ${branch:-detached HEAD})" >&2
        exit 1
    fi

    if [[ -n "$(git status --porcelain)" ]]; then
        echo "Error: working tree is not clean" >&2
        exit 1
    fi

    if git show-ref --tags --verify --quiet "refs/tags/${version}" || git show-ref --tags --verify --quiet "refs/tags/v${version}"; then
        echo "Error: tag ${version} (or v${version}) already exists" >&2
        exit 1
    fi

    current_version="$(grep -m 1 '^readonly VERSION=' deb-get | cut -d'"' -f2 || true)"
    if [[ -z "${current_version}" ]]; then
        echo "Error: could not read readonly VERSION from deb-get" >&2
        exit 1
    fi

    bumped=false
    if [[ "${current_version}" != "${version}" ]]; then
        tmp="$(mktemp)"
        trap 'rm -f -- "${tmp}"' EXIT
        awk -v v="${version}" '
            !done && /^readonly VERSION="[^"]*"$/ {
                print "readonly VERSION=\"" v "\""
                done = 1
                next
            }
            { print }
            END { if (!done) exit 1 }
        ' deb-get > "${tmp}"
        cat "${tmp}" > deb-get
        bash -n deb-get
        updated_version="$(grep -m 1 '^readonly VERSION=' deb-get | cut -d'"' -f2 || true)"
        if [[ "${updated_version}" != "${version}" ]]; then
            echo "Error: expected VERSION=${version} in deb-get, found ${updated_version}" >&2
            exit 1
        fi
        git add -- deb-get
        git commit -m "chore(release): bump version to ${version}" -- deb-get
        bumped=true
        echo "Version bumped from ${current_version} to ${version}"
    else
        echo "Version already at ${version}"
    fi

    echo "Creating release tag ${version}..."
    git tag -a "${version}" -m "${version}"
    echo "Tag ${version} created"
    echo ""
    echo "To publish the release:"
    if [[ "${bumped}" == "true" ]]; then
        echo "  git push origin main"
    fi
    echo "  git push origin ${version}"
    echo ""
