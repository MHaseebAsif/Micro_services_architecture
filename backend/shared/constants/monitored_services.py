from dataclasses import dataclass


@dataclass(frozen=True)
class MonitoredService:
    name: str
    display_name: str
    base_url: str
    port: int
    k8s_deployment: str
    docker_container: str
    health_path: str = "/health"
    probe_paths: tuple[str, ...] = ("/health", "/ready")


MONITORED_SERVICES: tuple[MonitoredService, ...] = (
    MonitoredService(
        name="auth-service",
        display_name="Auth Service",
        base_url="http://auth-service:8001",
        port=8001,
        k8s_deployment="auth-service",
        docker_container="kb-auth-service",
    ),
    MonitoredService(
        name="user-service",
        display_name="User Service",
        base_url="http://user-service:8002",
        port=8002,
        k8s_deployment="user-service",
        docker_container="kb-user-service",
    ),
    MonitoredService(
        name="document-service",
        display_name="Document Service",
        base_url="http://document-service:8003",
        port=8003,
        k8s_deployment="document-service",
        docker_container="kb-document-service",
    ),
    MonitoredService(
        name="ai-service",
        display_name="AI Service",
        base_url="http://ai-service:8004",
        port=8004,
        k8s_deployment="ai-service",
        docker_container="kb-ai-service",
    ),
    MonitoredService(
        name="chat-service",
        display_name="Chat Service",
        base_url="http://chat-service:8005",
        port=8005,
        k8s_deployment="chat-service",
        docker_container="kb-chat-service",
    ),
    MonitoredService(
        name="notification-service",
        display_name="Notification Service",
        base_url="http://notification-service:8006",
        port=8006,
        k8s_deployment="notification-service",
        docker_container="kb-notification-service",
    ),
)


def get_service_by_name(name: str) -> MonitoredService | None:
    for service in MONITORED_SERVICES:
        if service.name == name:
            return service
    return None
