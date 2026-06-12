from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str = "healer-service"
    host: str = "0.0.0.0"
    port: int = 8008

    redis_url: str = "redis://localhost:6379/0"

    ping_interval_seconds: int = 5
    ping_timeout_seconds: float = 3.0
    heal_cooldown_seconds: int = 15
    failure_threshold: int = 3

    heal_mode: str = "auto"  # auto | kubernetes | docker
    kubernetes_namespace: str = "knowledgebase"
    kubernetes_in_cluster: bool = False
    docker_socket_path: str = "/var/run/docker.sock"
    docker_host: str = "unix:///var/run/docker.sock"


settings = Settings()
