from tortoise import fields, models


class IndexJobStatus:
    PENDING = "pending"
    COMPLETED = "completed"
    FAILED = "failed"


class VectorIndex(models.Model):
    id = fields.UUIDField(pk=True)
    tenant_id = fields.UUIDField(index=True)
    name = fields.CharField(max_length=255)
    embedding_model = fields.CharField(max_length=128)
    dimensions = fields.IntField()

    class Meta:
        table = "vector_indexes"


class Embedding(models.Model):
    id = fields.UUIDField(pk=True)
    tenant_id = fields.UUIDField(index=True)
    document_id = fields.UUIDField(index=True)
    chunk_id = fields.UUIDField(index=True)
    index = fields.ForeignKeyField("models.VectorIndex", related_name="embeddings")
    vector = fields.JSONField()
    chunk_text = fields.TextField(null=True)
    created_at = fields.DatetimeField(auto_now_add=True)

    class Meta:
        table = "embeddings"


class IndexJob(models.Model):
    id = fields.UUIDField(pk=True)
    document_id = fields.UUIDField(index=True)
    tenant_id = fields.UUIDField(index=True)
    status = fields.CharField(max_length=32, default=IndexJobStatus.PENDING)
    error_message = fields.TextField(null=True)
    chunk_count = fields.IntField(default=0)

    class Meta:
        table = "index_jobs"


class ModelConfig(models.Model):
    id = fields.UUIDField(pk=True)
    name = fields.CharField(max_length=128, unique=True)
    provider = fields.CharField(max_length=64)
    config = fields.JSONField()

    class Meta:
        table = "model_configs"


class RetrievalLog(models.Model):
    id = fields.UUIDField(pk=True)
    tenant_id = fields.UUIDField(index=True)
    query_text = fields.TextField()
    result_count = fields.IntField()
    latency_ms = fields.IntField()

    class Meta:
        table = "retrieval_logs"
