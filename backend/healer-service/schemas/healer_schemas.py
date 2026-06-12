from enum import Enum

from pydantic import BaseModel


class HealthState(str, Enum):
    HEALTHY = "healthy"
    UNHEALTHY = "unhealthy"
    HEALING = "healing"


class ServiceHealthResponse(BaseModel):
    name: str
    display_name: str
    port: int
    status: HealthState
    last_ping_at: str | None = None
    last_success_at: str | None = None
    last_failure_at: str | None = None
    consecutive_failures: int = 0
    response_ms: float | None = None
    last_error: str | None = None
    heal_count: int = 0
    last_heal_at: str | None = None
    heal_method: str | None = None


class HealerStatusResponse(BaseModel):
    running: bool
    ping_interval_seconds: int
    heal_mode: str
    services: list[ServiceHealthResponse]
    healthy_count: int
    unhealthy_count: int
    healing_count: int


class ManualHealResponse(BaseModel):
    name: str
    message: str
    status: HealthState
