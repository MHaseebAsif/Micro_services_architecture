from pydantic import model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str = "notification-service"
    debug: bool = False
    host: str = "0.0.0.0"
    port: int = 8006

    database_url: str = "postgres://postgres:postgres@localhost:5432/notification_db"
    redis_url: str = "redis://localhost:6379/0"
    rabbitmq_url: str = "amqp://guest:guest@localhost:5672/"

    consumer_name: str = "notification-service"
    dedup_ttl_seconds: int = 86400
    rabbitmq_prefetch_count: int = 10

    # Email
    email_from: str = "noreply@knowledgebase.local"
    email_from_name: str = "Knowledge Base"
    smtp_enabled: bool = False
    smtp_provider: str = "mailhog"  # mailhog | gmail | custom
    smtp_host: str = "localhost"
    smtp_port: int = 1025
    smtp_username: str = ""
    smtp_password: str = ""
    smtp_use_tls: bool = False
    smtp_use_ssl: bool = False
    app_base_url: str = "http://localhost:8000"

    @model_validator(mode="after")
    def apply_smtp_provider_defaults(self) -> "Settings":
        if self.smtp_provider == "gmail":
            if self.smtp_host in ("mailhog", "localhost", ""):
                self.smtp_host = "smtp.gmail.com"
            if self.smtp_port in (1025, 0):
                self.smtp_port = 587
            self.smtp_use_tls = True
            self.smtp_use_ssl = False
        elif self.smtp_provider == "mailhog":
            if self.smtp_host in ("", "localhost"):
                self.smtp_host = "mailhog"
            if self.smtp_port == 0:
                self.smtp_port = 1025
        return self

    @property
    def resolved_email_from(self) -> str:
        """Gmail requires From address to match the authenticated account."""
        if self.smtp_username and (
            not self.email_from
            or self.email_from.endswith("@knowledgebase.local")
            or self.email_from == "noreply@knowledgebase.local"
        ):
            return self.smtp_username
        return self.email_from


settings = Settings()
