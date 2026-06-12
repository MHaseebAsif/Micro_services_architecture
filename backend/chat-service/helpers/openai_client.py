import logging

from configs.settings import settings

logger = logging.getLogger(__name__)


class OpenAIClient:
    """Async OpenAI chat completions for RAG responses."""

    def __init__(self) -> None:
        self._client = None
        if settings.openai_api_key:
            from openai import AsyncOpenAI

            self._client = AsyncOpenAI(api_key=settings.openai_api_key)

    @property
    def enabled(self) -> bool:
        return self._client is not None

    async def chat(
        self,
        messages: list[dict[str, str]],
        *,
        model: str | None = None,
        temperature: float = 0.7,
        max_tokens: int = 1024,
    ) -> str:
        if not self._client:
            raise RuntimeError("OPENAI_API_KEY is not configured")

        response = await self._client.chat.completions.create(
            model=model or settings.openai_model,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
        )
        content = response.choices[0].message.content
        if not content:
            raise RuntimeError("OpenAI returned empty response")
        logger.info("[OpenAI] chat completion model=%s tokens=%s", model or settings.openai_model, max_tokens)
        return content.strip()
