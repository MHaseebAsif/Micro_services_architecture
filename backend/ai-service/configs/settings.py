from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str = "ai-service"
    debug: bool = False
    host: str = "0.0.0.0"
    port: int = 8004

    database_url: str = "postgres://postgres:postgres@localhost:5432/ai_db"

    redis_url: str = "redis://localhost:6379/0"

    rabbitmq_url: str = "amqp://guest:guest@localhost:5672/"

    default_embedding_model: str = "text-embedding-3-small"
    default_embedding_dimensions: int = 384
    default_top_k: int = 5

    openai_api_key: str = ""
    openai_embedding_model: str = "text-embedding-3-small"
    document_service_url: str = "http://document-service:8003"


settings = Settings()
