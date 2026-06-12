import logging

from configs.settings import settings
from helpers.vector_helper import generate_mock_embedding

logger = logging.getLogger(__name__)


async def create_embedding_vector(text: str, dimensions: int) -> list[float]:
    """Return embedding vector — OpenAI when API key is set, otherwise deterministic mock."""
    if settings.openai_api_key:
        return await _openai_embedding(text, dimensions)
    return generate_mock_embedding(text, dimensions)


async def _openai_embedding(text: str, dimensions: int) -> list[float]:
    from openai import AsyncOpenAI

    client = AsyncOpenAI(api_key=settings.openai_api_key)
    kwargs: dict = {
        "model": settings.openai_embedding_model,
        "input": text,
    }
    # text-embedding-3-* supports reduced dimensions (min 512 for small model)
    if dimensions >= 512:
        kwargs["dimensions"] = dimensions

    response = await client.embeddings.create(**kwargs)
    vector = list(response.data[0].embedding)

    if len(vector) != dimensions and dimensions < 512:
        # Pad or truncate mock-sized vectors when using OpenAI without dimensions param
        if len(vector) > dimensions:
            vector = vector[:dimensions]
        else:
            vector = vector + [0.0] * (dimensions - len(vector))

    logger.info("[OpenAI] embedding model=%s dims=%d", settings.openai_embedding_model, len(vector))
    return vector
