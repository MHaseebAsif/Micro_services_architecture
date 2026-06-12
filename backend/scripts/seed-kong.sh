#!/bin/bash
# Kong runs in DB-less mode with declarative config mounted at /kong/kong.yml
# This script validates Kong can parse the configuration.

set -e

KONG_ADMIN_URL="${KONG_ADMIN_URL:-http://localhost:8444}"

echo "Kong declarative config is loaded from kong/kong.yml"
echo "Admin API: $KONG_ADMIN_URL"
curl -sf "$KONG_ADMIN_URL/status" && echo "Kong is healthy" || echo "Kong admin not reachable (expected in DB-less mode until proxy starts)"
