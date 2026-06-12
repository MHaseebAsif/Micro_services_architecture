import asyncio
import logging
import time
from dataclasses import dataclass, field
from datetime import datetime, timezone

import httpx

from configs.settings import settings
from helpers.healing_backends import DockerHealer, KubernetesHealer
from schemas.healer_schemas import HealthState, HealerStatusResponse, ServiceHealthResponse
from shared.constants.monitored_services import MONITORED_SERVICES, MonitoredService, get_service_by_name
from shared.exceptions.base_exceptions import NotFoundError, ValidationError

logger = logging.getLogger(__name__)


@dataclass
class ServiceHealthRecord:
    service: MonitoredService
    status: HealthState = HealthState.HEALTHY
    last_ping_at: str | None = None
    last_success_at: str | None = None
    last_failure_at: str | None = None
    consecutive_failures: int = 0
    response_ms: float | None = None
    last_error: str | None = None
    heal_count: int = 0
    last_heal_at: str | None = None
    heal_method: str | None = None
    last_heal_attempt_at: float = 0.0
    healing_lock: asyncio.Lock = field(default_factory=asyncio.Lock)


class HealthMonitor:
    def __init__(self) -> None:
        self._records = {svc.name: ServiceHealthRecord(service=svc) for svc in MONITORED_SERVICES}
        self._running = False
        self._task: asyncio.Task | None = None
        self._docker = DockerHealer()
        self._k8s = KubernetesHealer()
        self._heal_scheduled: set[str] = set()

    @property
    def running(self) -> bool:
        return self._running

    async def start(self) -> None:
        if self._running:
            return
        self._running = True
        self._task = asyncio.create_task(self._monitor_loop())
        logger.info("Healer monitor started (interval=%ss)", settings.ping_interval_seconds)

    async def stop(self) -> None:
        self._running = False
        if self._task:
            self._task.cancel()
            try:
                await self._task
            except asyncio.CancelledError:
                pass
            self._task = None

    def get_status(self) -> HealerStatusResponse:
        services = [self._to_response(record) for record in self._records.values()]
        healthy = sum(1 for s in services if s.status == HealthState.HEALTHY)
        unhealthy = sum(1 for s in services if s.status == HealthState.UNHEALTHY)
        healing = sum(1 for s in services if s.status == HealthState.HEALING)
        return HealerStatusResponse(
            running=self._running,
            ping_interval_seconds=settings.ping_interval_seconds,
            heal_mode=settings.heal_mode,
            services=services,
            healthy_count=healthy,
            unhealthy_count=unhealthy,
            healing_count=healing,
        )

    async def manual_heal(self, name: str) -> dict:
        service = get_service_by_name(name)
        if service is None:
            raise NotFoundError(f"Service '{name}' not found")

        record = self._records[service.name]
        async with record.healing_lock:
            record.status = HealthState.HEALING
            method = await self._heal_service(service, record)
            return {
                "name": service.name,
                "message": f"Healing triggered via {method}",
                "status": record.status,
            }

    async def _monitor_loop(self) -> None:
        while self._running:
            await self._ping_all()
            await asyncio.sleep(settings.ping_interval_seconds)

    async def _ping_all(self) -> None:
        now_iso = datetime.now(timezone.utc).isoformat()
        async with httpx.AsyncClient(timeout=settings.ping_timeout_seconds) as client:
            for record in self._records.values():
                record.last_ping_at = now_iso
                ok, response_ms, error = await self._ping(client, record.service)
                record.response_ms = response_ms

                if ok:
                    record.consecutive_failures = 0
                    record.last_success_at = now_iso
                    record.last_error = None
                    self._heal_scheduled.discard(record.service.name)
                    if record.status != HealthState.HEALTHY:
                        logger.info("%s recovered and is healthy again", record.service.name)
                    record.status = HealthState.HEALTHY
                    continue

                record.consecutive_failures += 1
                record.last_failure_at = now_iso
                record.last_error = error
                record.status = HealthState.UNHEALTHY
                logger.warning(
                    "%s unhealthy (failures=%s): %s",
                    record.service.name,
                    record.consecutive_failures,
                    error,
                )

                if record.service.name in self._heal_scheduled:
                    continue

                if record.consecutive_failures < settings.failure_threshold:
                    continue

                cooldown_elapsed = time.monotonic() - record.last_heal_attempt_at
                if record.last_heal_attempt_at > 0 and cooldown_elapsed < settings.heal_cooldown_seconds:
                    continue

                self._heal_scheduled.add(record.service.name)
                asyncio.create_task(self._auto_heal(record))

    async def _auto_heal(self, record: ServiceHealthRecord) -> None:
        async with record.healing_lock:
            if record.status == HealthState.HEALTHY:
                self._heal_scheduled.discard(record.service.name)
                return
            record.status = HealthState.HEALING
            try:
                method = await self._heal_service(record.service, record)
                logger.info("Auto-heal triggered for %s via %s", record.service.name, method)
            except Exception as exc:
                record.status = HealthState.UNHEALTHY
                record.last_error = str(exc)
                self._heal_scheduled.discard(record.service.name)
                logger.exception("Auto-heal failed for %s", record.service.name)

    async def _heal_service(self, service: MonitoredService, record: ServiceHealthRecord) -> str:
        record.last_heal_attempt_at = time.monotonic()
        record.last_heal_at = datetime.now(timezone.utc).isoformat()

        method = await self._pick_heal_method()
        if method == "kubernetes":
            heal_method = await self._k8s.restart_service(service)
        elif method == "docker":
            heal_method = await self._docker.restart_service(service)
        else:
            raise ValidationError("No healing backend available (kubernetes/docker)")

        record.heal_count += 1
        record.heal_method = heal_method
        return heal_method

    async def _pick_heal_method(self) -> str:
        mode = settings.heal_mode.lower()
        if mode == "kubernetes":
            if not await self._k8s.is_available():
                raise ValidationError("Kubernetes healing is not available")
            return "kubernetes"
        if mode == "docker":
            if not await self._docker.is_available():
                raise ValidationError("Docker healing is not available")
            return "docker"

        if await self._k8s.is_available():
            return "kubernetes"
        if await self._docker.is_available():
            return "docker"
        raise ValidationError("No healing backend available")

    async def _ping(
        self, client: httpx.AsyncClient, service: MonitoredService
    ) -> tuple[bool, float | None, str | None]:
        url = f"{service.base_url}{service.health_path}"
        started = time.perf_counter()
        try:
            response = await client.get(url)
            elapsed = round((time.perf_counter() - started) * 1000, 1)
            if response.status_code >= 500:
                return False, elapsed, f"HTTP {response.status_code}"
            return True, elapsed, None
        except httpx.TimeoutException:
            return False, None, "timeout"
        except httpx.HTTPError as exc:
            return False, None, str(exc)

    def _to_response(self, record: ServiceHealthRecord) -> ServiceHealthResponse:
        return ServiceHealthResponse(
            name=record.service.name,
            display_name=record.service.display_name,
            port=record.service.port,
            status=record.status,
            last_ping_at=record.last_ping_at,
            last_success_at=record.last_success_at,
            last_failure_at=record.last_failure_at,
            consecutive_failures=record.consecutive_failures,
            response_ms=record.response_ms,
            last_error=record.last_error,
            heal_count=record.heal_count,
            last_heal_at=record.last_heal_at,
            heal_method=record.heal_method,
        )
