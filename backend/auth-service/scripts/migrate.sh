#!/usr/bin/env bash
# Apply all pending Aerich migrations.
set -euo pipefail

cd "$(dirname "$0")/.."
export PYTHONPATH="${PYTHONPATH:-.}"

echo "==> Upgrading auth_db schema..."
aerich upgrade
echo "==> Migration upgrade complete."
