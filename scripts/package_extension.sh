#!/usr/bin/env bash
# Builds dist/reviewshield-extension.zip, ready for the Chrome Web Store.
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p dist
rm -f dist/reviewshield-extension.zip
(cd extension && zip -r ../dist/reviewshield-extension.zip . -x "*.DS_Store")
echo "Created dist/reviewshield-extension.zip"
