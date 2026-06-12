from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str = "compromiser-service"
    host: str = "0.0.0.0"
    port: int = 8007

    redis_url: str = "redis://localhost:6379/0"

    ping_timeout_seconds: float = 3.0
    load_concurrency: int = 40
    load_requests_per_burst: int = 80
    injection_burst_size: int = 15

    docker_compromise_enabled: bool = True
    docker_socket_path: str = "/var/run/docker.sock"


settings = Settings()
