#!/bin/sh
# Post-upload logging.
set -e

echo "[post-deploy] applied revision: $(cat VERSION)"
echo "[post-deploy] waiting for onboard acknowledgement"
