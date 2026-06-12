#!/bin/bash
set -e

SERVICES=("auth-service" "user-service" "document-service" "ai-service" "chat-service" "notification-service")

for svc in "${SERVICES[@]}"; do
    echo "Running migrations for $svc..."
    cd "/app/$svc"
    aerich upgrade || aerich init-db
done
