from tortoise import fields, models


class MessageRole:
    USER = "user"
    ASSISTANT = "assistant"
    SYSTEM = "system"


class ChatSession(models.Model):
    id = fields.UUIDField(pk=True)
    tenant_id = fields.UUIDField(index=True)
    user_id = fields.UUIDField(index=True)
    title = fields.CharField(max_length=255)
    created_at = fields.DatetimeField(auto_now_add=True)
    updated_at = fields.DatetimeField(auto_now=True)

    class Meta:
        table = "chat_sessions"


class Message(models.Model):
    id = fields.UUIDField(pk=True)
    session = fields.ForeignKeyField("models.ChatSession", related_name="messages")
    role = fields.CharField(max_length=32)
    content = fields.TextField()
    created_at = fields.DatetimeField(auto_now_add=True)

    class Meta:
        table = "messages"


class MessageCitation(models.Model):
    id = fields.UUIDField(pk=True)
    message = fields.ForeignKeyField("models.Message", related_name="citations")
    document_id = fields.UUIDField(index=True)
    chunk_id = fields.UUIDField()
    score = fields.FloatField()

    class Meta:
        table = "message_citations"


class SessionSettings(models.Model):
    id = fields.UUIDField(pk=True)
    session = fields.OneToOneField("models.ChatSession", related_name="settings")
    model_name = fields.CharField(max_length=128)
    temperature = fields.FloatField()
    max_tokens = fields.IntField()

    class Meta:
        table = "session_settings"
