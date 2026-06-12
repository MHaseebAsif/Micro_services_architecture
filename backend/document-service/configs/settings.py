from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str = "document-service"
    debug: bool = False
    host: str = "0.0.0.0"
    port: int = 8003

    database_url: str = "postgres://postgres:postgres@localhost:5432/document_db"

    redis_url: str = "redis://localhost:6379/0"

    rabbitmq_url: str = "amqp://guest:guest@localhost:5672/"

    presigned_url_expires_seconds: int = 3600
    mock_s3_base_url: str = "https://mock-s3.local"
    ai_service_url: str = "http://ai-service:8004"
    indexing_timeout_seconds: float = 180.0


settings = Settings()
