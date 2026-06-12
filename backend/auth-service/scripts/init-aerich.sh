#!/usr/bin/env bash
# First-time Aerich setup for auth-service.
# Run from auth-service/ with Postgres available.
set -euo pipefail

cd "$(dirname "$0")/.."

export PYTHONPATH="${PYTHONPATH:-.}"

echo "==> Checking Aerich config (aerich.ini + TORTOISE_ORM)..."
python -c "from configs.database import TORTOISE_ORM; print('Models:', TORTOISE_ORM['apps']['models']['models'])"

if [ ! -f "migrations/models/0_init.py" ] && [ ! -d "migrations/models" ] || [ -z "$(ls -A migrations/models 2>/dev/null || true)" ]; then
  echo "==> Initializing database and first migration (aerich init-db)..."
  aerich init-db
else
  echo "==> Migrations already exist. Applying pending migrations..."
  aerich upgrade
fi

echo "==> Aerich setup complete."
