#!/usr/bin/env bash
# curl-install for claude-cockpit.
# Downloads the latest release .pyz and drops it in ~/.local/bin/claude-cockpit.
set -euo pipefail

REPO="ShreyasSomnathe/claude-cockpit"
DEST="${HOME}/.local/bin"
NAME="claude-cockpit"

mkdir -p "$DEST"

# Fetch latest release download URL
if command -v jq >/dev/null 2>&1; then
  URL=$(curl -fsSL "https://api.github.com/repos/${REPO}/releases/latest" \
        | jq -r '.assets[] | select(.name=="claude-cockpit.pyz") | .browser_download_url')
else
  URL=$(curl -fsSL "https://api.github.com/repos/${REPO}/releases/latest" \
        | grep -o '"browser_download_url":[^"]*"[^"]*claude-cockpit.pyz"' \
        | head -1 | sed 's/.*"\(https[^"]*\)".*/\1/')
fi

if [ -z "${URL:-}" ]; then
  echo "Could not find a release asset. Is there a tagged release yet?"
  echo "Alternative: pipx install git+https://github.com/${REPO}"
  exit 1
fi

echo "Downloading $URL"
curl -fsSL "$URL" -o "${DEST}/${NAME}"
chmod +x "${DEST}/${NAME}"
echo "Installed to ${DEST}/${NAME}"
echo "Make sure ${DEST} is on your PATH, then run: ${NAME}"
