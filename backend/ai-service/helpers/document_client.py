from uuid import UUID

import httpx

from configs.settings import settings


class DocumentClient:
    async def get_enabled_document_ids(self, tenant_id: UUID) -> set[UUID]:
        url = f"{settings.document_service_url.rstrip('/')}/api/v1/documents/internal/enabled-ids"
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.get(url, params={"tenant_id": str(tenant_id)})
                response.raise_for_status()
                payload = response.json()
        except httpx.HTTPError:
            return set()

        return {UUID(value) for value in payload.get("document_ids", [])}
