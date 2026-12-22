#!/usr/bin/env bash
set -euo pipefail

TARGET_DIR="${HOME}/.local/bin"

rm -f "$TARGET_DIR/buscar" "$TARGET_DIR/buscar-unifi"
echo "✓ Enlaces eliminados de $TARGET_DIR."
