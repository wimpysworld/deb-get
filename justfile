# Requires just 1.23.0 or later.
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
