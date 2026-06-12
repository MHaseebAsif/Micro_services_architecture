#!/bin/sh
set -e

WORKERS="${UVICORN_WORKERS:-2}"
HOST="${HOST:-0.0.0.0}"
PORT="${PORT:?PORT is required}"

exec uvicorn main:app \
  --host "$HOST" \
  --port "$PORT" \
  --workers "$WORKERS" \
  --proxy-headers \
  --forwarded-allow-ips="*" \
  --log-level "${LOG_LEVEL:-info}"
