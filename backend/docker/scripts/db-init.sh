#!/bin/sh
set -e

: "${PGPASSWORD:?PGPASSWORD is required}"
: "${POSTGRES_USER:=postgres}"

for db in auth_db user_db document_db ai_db chat_db notification_db konga_db; do
  exists="$(psql -h postgres -U "$POSTGRES_USER" -d postgres -tAc "SELECT 1 FROM pg_database WHERE datname='${db}'")"
  if [ "$exists" != "1" ]; then
    echo "Creating database ${db}..."
    psql -h postgres -U "$POSTGRES_USER" -d postgres -c "CREATE DATABASE ${db}"
  else
    echo "Database ${db} already exists"
  fi
done

psql -h postgres -U "$POSTGRES_USER" -d ai_db -c "CREATE EXTENSION IF NOT EXISTS vector"
psql -h postgres -U "$POSTGRES_USER" -d document_db -c "CREATE EXTENSION IF NOT EXISTS vector"

psql -h postgres -U "$POSTGRES_USER" -d document_db -v ON_ERROR_STOP=1 <<-EOSQL
ALTER TABLE documents ADD COLUMN IF NOT EXISTS filename VARCHAR(255);
ALTER TABLE documents ADD COLUMN IF NOT EXISTS enabled BOOLEAN NOT NULL DEFAULT true;
UPDATE documents SET filename = COALESCE(filename, title) WHERE filename IS NULL;
DO \$\$ BEGIN
  IF EXISTS (
    SELECT 1 FROM information_schema.columns
    WHERE table_name = 'documents' AND column_name = 'filename' AND is_nullable = 'YES'
  ) THEN
    ALTER TABLE documents ALTER COLUMN filename SET NOT NULL;
  END IF;
END \$\$;
EOSQL

psql -h postgres -U "$POSTGRES_USER" -d ai_db -c "ALTER TABLE embeddings ADD COLUMN IF NOT EXISTS chunk_text TEXT"

echo "Database init complete."
