import logging

import asyncpg

from configs.settings import settings

logger = logging.getLogger(__name__)

MIGRATIONS = [
    "ALTER TABLE embeddings ADD COLUMN IF NOT EXISTS chunk_text TEXT",
]


async def apply_schema_patches() -> None:
    dsn = settings.database_url.replace("postgres://", "postgresql://", 1)
    conn = await asyncpg.connect(dsn)
    try:
        for sql in MIGRATIONS:
            await conn.execute(sql)
        logger.info("AI schema patches applied")
    finally:
        await conn.close()
