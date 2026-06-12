-- Add chunk_text column for RAG context (safe to re-run)
ALTER TABLE embeddings ADD COLUMN IF NOT EXISTS chunk_text TEXT;
