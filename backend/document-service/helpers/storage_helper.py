from uuid import UUID

from configs.settings import settings


def generate_storage_key(tenant_id: UUID, document_id: UUID, filename: str) -> str:
    return f"documents/{tenant_id}/{document_id}/{filename}"


def generate_presigned_upload_url(storage_key: str, mime_type: str) -> dict:
    expires_in = settings.presigned_url_expires_seconds
    base_url = settings.mock_s3_base_url.rstrip("/")
    return {
        "upload_url": f"{base_url}/{storage_key}?expires={expires_in}",
        "storage_key": storage_key,
        "method": "PUT",
        "headers": {"Content-Type": mime_type},
        "expires_in": expires_in,
    }
