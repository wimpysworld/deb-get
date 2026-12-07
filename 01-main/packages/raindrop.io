DEFVER=1
ARCHS_SUPPORTED="amd64 arm64"
get_github_releases "raindropio/desktop" "latest"
if [ "${ACTION}" != "prettylist" ]; then
    URL=$(grep -m 1 "browser_download_url.*/Raindrop-${HOST_ARCH}\.deb\"" "${CACHE_FILE}" | cut -d '"' -f 4)
    VERSION_PUBLISHED=$(cut -d '/' -f 8 <<< "${URL}" | sed 's/^v//')
fi
PRETTY_NAME="Raindrop.io"
WEBSITE="https://raindrop.io/"
SUMMARY="All-in-one bookmark manager desktop application."
