#!/bin/sh
# Pre-upload checks. No action is performed on the spacecraft.
set -e

echo "[pre-deploy] checking target revision"
test -f VERSION || { echo "VERSION is missing"; exit 1; }

echo "[pre-deploy] checking file integrity"
sha256sum -c SHA256SUMS

echo "[pre-deploy] OK"
