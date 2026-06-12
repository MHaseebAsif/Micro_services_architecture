from uuid import UUID

import httpx

from configs.settings import settings
from shared.exceptions.base_exceptions import ServiceError


class AIClient:
    async def retrieve(
        self,
        query: str,
        tenant_id: UUID,
        top_k: int | None = None,
        index_id: UUID | None = None,
    ) -> dict:
        payload = {
            "query": query,
            "tenant_id": str(tenant_id),
            "top_k": top_k or settings.retrieval_top_k,
        }
        if index_id:
            payload["index_id"] = str(index_id)

        url = f"{settings.ai_service_url}/api/v1/ai/retrieve"
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(url, json=payload)
                response.raise_for_status()
                return response.json()
        except httpx.HTTPStatusError as exc:
            raise ServiceError(
                message=f"AI service error: {exc.response.text}",
                code="AI_SERVICE_ERROR",
                status_code=exc.response.status_code,
            ) from exc
        except httpx.RequestError as exc:
            raise ServiceError(
                message=f"AI service unavailable: {exc}",
                code="AI_SERVICE_UNAVAILABLE",
                status_code=503,
            ) from exc
