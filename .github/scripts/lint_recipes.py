#!/usr/bin/env python3
"""Static linter for 01-main/manifest and 01-main/packages/* recipes."""

import os
import re
import subprocess
import sys

MANIFEST = "01-main/manifest"
PKG_DIR = "01-main/packages"

FLOOR_RE = re.compile(r"(?:ubuntu|debian)>=[0-9]+(?:\.[0-9]+)*", re.IGNORECASE)
INTERP_RE = re.compile(
    r"\$(?:\{UPSTREAM_(?:CODENAME|RELEASE)\b|UPSTREAM_(?:CODENAME|RELEASE)\b)"
)
ASSIGN_RE = re.compile(
    r"(?:^|[\s;&|)])(?:(?:export|local)\s+)?(CODENAMES_SUPPORTED|APT_REPO_URL|URL)\+?="
)
VALID_URL_RE = re.compile(r"^https?://\S+$")


def check_floor_interpolation(path):
    """Return (line_number, message) pairs when numeric floors mix with suite interpolation."""
    with open(path, encoding="utf-8", errors="replace") as fh:
        raw_lines = fh.readlines()

    logical_lines = []
    buf = ""
    start_no = 1
    for idx, raw in enumerate(raw_lines, 1):
        line = raw.rstrip("\r\n")
        if not buf:
            if line.lstrip().startswith("#"):
                continue
            start_no = idx
        if line.endswith("\\"):
            buf += line[:-1] + " "
        else:
            logical_lines.append((start_no, buf + line))
            buf = ""
    if buf:
        logical_lines.append((start_no, buf))

    has_floor = False
    interpolations = []
    in_array_var = None

    for lineno, text in logical_lines:
        stripped = text.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if in_array_var is not None:
            if in_array_var == "CODENAMES_SUPPORTED" and FLOOR_RE.search(stripped):
                has_floor = True
            if ")" in stripped:
                in_array_var = None
            continue
        matches = list(ASSIGN_RE.finditer(stripped))
        for i, m in enumerate(matches):
            var = m.group(1)
            rhs_end = matches[i + 1].start() if i + 1 < len(matches) else len(stripped)
            rhs = stripped[m.end():rhs_end]
            if var == "CODENAMES_SUPPORTED":
                if FLOOR_RE.search(rhs):
                    has_floor = True
                if rhs.lstrip().startswith("(") and ")" not in rhs:
                    in_array_var = var
            elif INTERP_RE.search(rhs):
                interpolations.append((lineno, var))

    if has_floor and interpolations:
        return [
            (
                lineno,
                f"Combines numeric release floor in CODENAMES_SUPPORTED with "
                f"UPSTREAM_CODENAME/UPSTREAM_RELEASE interpolation in {var}; "
                f"use explicit codenames instead.",
            )
            for lineno, var in interpolations
        ]
    return []


def lint_manifest():
    """Validate 01-main/manifest ordering, membership, and orphans.

    Returns (active_packages, errors) where each error is (path, lineno_or_None, message).
    """
    manifest_errors = []
    active = []
    active_set = set()
    seen = {}
    prev_name = None

    if not os.path.isfile(MANIFEST):
        manifest_errors.append((MANIFEST, None, "Manifest file is missing."))
        return active, manifest_errors

    with open(MANIFEST, encoding="utf-8") as fh:
        manifest_lines = [line.rstrip("\r\n") for line in fh]

    if not manifest_lines or not VALID_URL_RE.match(manifest_lines[0]):
        manifest_errors.append(
            (MANIFEST, 1, "Manifest line 1 must contain a valid HTTP(S) repository URL.")
        )

    for lineno, line in enumerate(manifest_lines[1:], 2):
        if not line.strip():
            continue
        if line.startswith("#"):
            name = line[1:].strip()
            is_active = False
        else:
            name = line.strip()
            is_active = True
            if line != name:
                manifest_errors.append(
                    (
                        MANIFEST,
                        lineno,
                        f"Active manifest entry '{name}' has leading or trailing whitespace.",
                    )
                )
        if not name:
            continue

        if name in seen:
            manifest_errors.append(
                (
                    MANIFEST,
                    lineno,
                    f"Duplicate manifest entry '{name}' (first seen on line {seen[name]}).",
                )
            )
        else:
            seen[name] = lineno

        if prev_name is not None and name.encode("utf-8") < prev_name.encode("utf-8"):
            manifest_errors.append(
                (
                    MANIFEST,
                    lineno,
                    f"Manifest is not sorted under LC_ALL=C ('{name}' appears after '{prev_name}').",
                )
            )
        prev_name = name

        if is_active:
            active.append(name)
            active_set.add(name)
            pkg_path = os.path.join(PKG_DIR, name)
            if not os.path.isfile(pkg_path):
                manifest_errors.append(
                    (
                        MANIFEST,
                        lineno,
                        f"Active manifest entry '{name}' has no matching file {pkg_path}.",
                    )
                )

    for entry in sorted(os.listdir(PKG_DIR)):
        full_path = os.path.join(PKG_DIR, entry)
        if not os.path.isfile(full_path):
            continue
        if entry not in active_set:
            manifest_errors.append(
                (
                    full_path,
                    None,
                    f"Orphaned package file '{full_path}' is not an active entry in {MANIFEST}.",
                )
            )

    return active, manifest_errors


def main():
    active, manifest_errors = lint_manifest()
    errors = 0

    def report_error(path, lineno, message):
        nonlocal errors
        errors += 1
        loc = f"file={path},line={lineno}" if lineno else f"file={path}"
        print(f"::error {loc}::{message}")

    for path, lineno, msg in manifest_errors:
        report_error(path, lineno, msg)

    if not os.path.isfile(MANIFEST):
        sys.exit(1)

    for pkg in active:
        pkg_path = os.path.join(PKG_DIR, pkg)
        if not os.path.isfile(pkg_path):
            continue
        res = subprocess.run(["bash", "-n", pkg_path], capture_output=True, text=True)
        if res.returncode != 0:
            detail = (res.stderr or res.stdout).strip().replace("\n", " | ")
            report_error(pkg_path, None, f"Bash syntax error: {detail}")
        for lineno, msg in check_floor_interpolation(pkg_path):
            report_error(pkg_path, lineno, msg)

    if errors:
        print(f"Recipe lint failed with {errors} error(s) across {len(active)} active package(s).")
        sys.exit(1)
    print(f"Recipe lint passed: {len(active)} active package(s) verified.")


if __name__ == "__main__":
    main()
