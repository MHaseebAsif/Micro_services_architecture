from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str = "chat-service"
    debug: bool = False
    host: str = "0.0.0.0"
    port: int = 8005

    database_url: str = "postgres://postgres:postgres@localhost:5432/chat_db"

    redis_url: str = "redis://localhost:6379/0"

    rabbitmq_url: str = "amqp://guest:guest@localhost:5672/"

    ai_service_url: str = "http://ai-service:8004"
    openai_api_key: str = ""
    openai_model: str = "gpt-4o-mini"
    default_model_name: str = "gpt-4o-mini"
    default_temperature: float = 0.7
    default_max_tokens: int = 1024
    retrieval_top_k: int = 5


settings = Settings()
