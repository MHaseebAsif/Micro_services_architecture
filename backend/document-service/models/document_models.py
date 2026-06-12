from enum import Enum

from tortoise import fields, models


class DocumentStatus(str, Enum):
    PENDING = "pending"
    PARSED = "parsed"
    INDEXED = "indexed"
    FAILED = "failed"


class ACLPermission(str, Enum):
    READ = "read"
    WRITE = "write"


class Collection(models.Model):
    id = fields.UUIDField(pk=True)
    tenant_id = fields.UUIDField(index=True)
    name = fields.CharField(max_length=255)
    description = fields.TextField(null=True)
    parent_id = fields.UUIDField(null=True)

    class Meta:
        table = "collections"


class Document(models.Model):
    id = fields.UUIDField(pk=True)
    tenant_id = fields.UUIDField(index=True)
    collection = fields.ForeignKeyField(
        "models.Collection", related_name="documents", null=True
    )
    title = fields.CharField(max_length=500)
    filename = fields.CharField(max_length=255)
    mime_type = fields.CharField(max_length=255)
    storage_key = fields.CharField(max_length=500)
    status = fields.CharEnumField(DocumentStatus, default=DocumentStatus.PENDING)
    enabled = fields.BooleanField(default=True)
    file_size = fields.BigIntField()
    uploaded_by = fields.UUIDField()
    created_at = fields.DatetimeField(auto_now_add=True)
    updated_at = fields.DatetimeField(auto_now=True)

    class Meta:
        table = "documents"


class DocumentVersion(models.Model):
    id = fields.UUIDField(pk=True)
    document = fields.ForeignKeyField("models.Document", related_name="versions")
    version_number = fields.IntField()
    storage_key = fields.CharField(max_length=500)
    created_at = fields.DatetimeField(auto_now_add=True)

    class Meta:
        table = "document_versions"


class ChunkMetadata(models.Model):
    id = fields.UUIDField(pk=True)
    document = fields.ForeignKeyField("models.Document", related_name="chunks")
    chunk_index = fields.IntField()
    text_preview = fields.TextField()
    token_count = fields.IntField()

    class Meta:
        table = "chunk_metadata"


class DocumentACL(models.Model):
    id = fields.UUIDField(pk=True)
    document = fields.ForeignKeyField("models.Document", related_name="acls")
    user_id = fields.UUIDField()
    permission = fields.CharEnumField(ACLPermission)

    class Meta:
        table = "document_acls"
