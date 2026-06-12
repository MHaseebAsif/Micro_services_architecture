#!/usr/bin/env sh
# Run inside auth-service container before app startup (initContainer / Job).
set -e

export PYTHONPATH="${PYTHONPATH:-/app}"

echo "==> [auth-service] Checking Aerich migrations..."

if [ ! -d migrations/models ] || [ -z "$(ls -A migrations/models 2>/dev/null)" ]; then
  echo "==> [auth-service] No migration files found — skipping aerich upgrade."
  echo "    Run: aerich init-db && aerich migrate --name init (once per environment)"
  exit 0
fi

echo "==> [auth-service] Applying Aerich migrations..."
aerich upgrade
echo "==> [auth-service] Migrations applied."
