from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # Application
    app_name: str = "auth-service"
    debug: bool = False
    host: str = "0.0.0.0"
    port: int = 8001
    log_level: str = "info"

    # PostgreSQL
    database_url: str = Field(
        default="postgres://postgres:postgres@localhost:5432/auth_db",
        description="Tortoise ORM / Aerich connection string",
    )

    # Tortoise ORM
    db_timezone: str = "UTC"
    db_min_connections: int = 1
    db_max_connections: int = 10
    db_generate_schemas: bool = Field(default=False)

    # Aerich
    aerich_migration_location: str = "./migrations"

    # Redis
    redis_url: str = "redis://localhost:6379/0"

    # RabbitMQ
    rabbitmq_url: str = "amqp://guest:guest@localhost:5672/"

    # JWT — RS256 asymmetric signing
    jwt_private_key_path: str = "configs/keys/private.pem"
    jwt_public_key_path: str = "configs/keys/public.pem"
    jwt_private_key: str | None = Field(
        default=None,
        description="Inline PEM private key (overrides jwt_private_key_path; use K8s secret env injection)",
    )
    jwt_public_key: str | None = Field(
        default=None,
        description="Inline PEM public key (overrides jwt_public_key_path)",
    )
    jwt_algorithm: str = "RS256"
    jwt_issuer: str = "auth-service"
    jwt_audience: str = "knowledgebase-api"
    jwt_key_id: str = "auth-service-key-1"
    access_token_expire_minutes: int = 15
    refresh_token_expire_days: int = 7

    # RBAC cache
    rbac_cache_ttl_seconds: int = 300

    # OTP
    otp_length: int = 6
    otp_expire_minutes: int = 10
    otp_max_attempts: int = 5
    otp_resend_cooldown_seconds: int = 60
    otp_resend_rate_limit: int = 5
    otp_resend_rate_window_seconds: int = 3600

    # Password reset
    password_reset_expire_minutes: int = 60
    forgot_password_rate_limit: int = 3
    forgot_password_rate_window_seconds: int = 900

    # Redis
    redis_max_connections: int = 20
    redis_socket_timeout: int = 5

    # RabbitMQ
    rabbitmq_prefetch_count: int = 10

    # Security
    bcrypt_rounds: int = 12
    login_rate_limit: int = 10
    login_rate_window_seconds: int = 900

    @field_validator("database_url")
    @classmethod
    def normalize_database_url(cls, value: str) -> str:
        if value.startswith("postgresql://"):
            return value.replace("postgresql://", "postgres://", 1)
        return value

    @property
    def tortoise_model_modules(self) -> list[str]:
        return [
            "models.user_models",
            "models.rbac_models",
            "models.token_models",
            "models.otp_models",
            "aerich.models",
        ]


settings = Settings()
