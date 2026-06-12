#!/usr/bin/env bash
# Generate a new migration after model changes.
# Usage: ./scripts/makemigration.sh add_otp_table
set -euo pipefail

NAME="${1:?Usage: makemigration.sh <migration_name>}"

cd "$(dirname "$0")/.."
export PYTHONPATH="${PYTHONPATH:-.}"

echo "==> Generating migration: ${NAME}"
aerich migrate --name "$NAME"
echo "==> Review migrations/models/ then run: ./scripts/migrate.sh"
