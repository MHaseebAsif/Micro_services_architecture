import logging

import asyncpg

from configs.settings import settings

logger = logging.getLogger(__name__)

MIGRATIONS = [
    "ALTER TABLE documents ADD COLUMN IF NOT EXISTS filename VARCHAR(255)",
    "ALTER TABLE documents ADD COLUMN IF NOT EXISTS enabled BOOLEAN NOT NULL DEFAULT true",
    "UPDATE documents SET filename = COALESCE(filename, title) WHERE filename IS NULL",
]


async def apply_schema_patches() -> None:
    dsn = settings.database_url.replace("postgres://", "postgresql://", 1)
    conn = await asyncpg.connect(dsn)
    try:
        for sql in MIGRATIONS:
            await conn.execute(sql)
        await conn.execute(
            """
            DO $$ BEGIN
              IF EXISTS (
                SELECT 1 FROM information_schema.columns
                WHERE table_name = 'documents' AND column_name = 'filename' AND is_nullable = 'YES'
              ) THEN
                ALTER TABLE documents ALTER COLUMN filename SET NOT NULL;
              END IF;
            END $$;
            """
        )
        logger.info("Document schema patches applied")
    finally:
        await conn.close()
