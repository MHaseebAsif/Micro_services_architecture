#!/bin/bash
set -e

psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" <<-EOSQL
    CREATE DATABASE auth_db;
    CREATE DATABASE user_db;
    CREATE DATABASE document_db;
    CREATE DATABASE ai_db;
    CREATE DATABASE chat_db;
    CREATE DATABASE notification_db;
    CREATE DATABASE konga_db;
EOSQL

psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" -d ai_db <<-EOSQL
    CREATE EXTENSION IF NOT EXISTS vector;
EOSQL

psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" -d document_db <<-EOSQL
    CREATE EXTENSION IF NOT EXISTS vector;
EOSQL
