DEFVER=1
ARCHS_SUPPORTED="amd64 arm64"
get_github_releases "bholmesdev/hubble.md" "latest"
if [ "${ACTION}" != "prettylist" ]; then
    URL=$(grep -m 1 "browser_download_url.*/hubble_.*_${HOST_ARCH}\.deb\"" "${CACHE_FILE}" | cut -d '"' -f 4)
    VERSION_PUBLISHED=$(cut -d '/' -f 8 <<< "${URL}" | sed -E 's/^[^0-9]*//')
fi
PRETTY_NAME="hubble.md"
WEBSITE="https://github.com/bholmesdev/hubble.md"
SUMMARY="Local Markdown notepad desktop application."
