from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str = "user-service"
    debug: bool = False
    host: str = "0.0.0.0"
    port: int = 8002

    database_url: str = "postgres://postgres:postgres@localhost:5432/user_db"

    redis_url: str = "redis://localhost:6379/0"

    rabbitmq_url: str = "amqp://guest:guest@localhost:5672/"

    profile_cache_ttl_seconds: int = 300
    rbac_cache_ttl_seconds: int = 300


settings = Settings()
