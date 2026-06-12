import json
import logging
from urllib.parse import quote

import httpx

from configs.settings import settings
from shared.constants.monitored_services import MonitoredService

logger = logging.getLogger(__name__)


class DockerChaos:
    def __init__(self) -> None:
        self._available: bool | None = None

    async def is_available(self) -> bool:
        if not settings.docker_compromise_enabled:
            return False
        if self._available is not None:
            return self._available
        try:
            transport = httpx.AsyncHTTPTransport(uds=settings.docker_socket_path)
            async with httpx.AsyncClient(transport=transport, timeout=3.0) as client:
                response = await client.get("http://docker/version")
                self._available = response.status_code == 200
        except Exception:
            self._available = False
        return self._available

    async def _container_id(self, service: MonitoredService) -> str:
        transport = httpx.AsyncHTTPTransport(uds=settings.docker_socket_path)
        filters = quote(json.dumps({"name": [service.docker_container]}))
        async with httpx.AsyncClient(transport=transport, timeout=10.0) as client:
            response = await client.get(f"http://docker/containers/json?all=true&filters={filters}")
            response.raise_for_status()
            containers = response.json()
            if not containers:
                raise RuntimeError(f"Container {service.docker_container} not found")
            return containers[0]["Id"]

    async def pause_service(self, service: MonitoredService) -> None:
        if not await self.is_available():
            return
        container_id = await self._container_id(service)
        transport = httpx.AsyncHTTPTransport(uds=settings.docker_socket_path)
        async with httpx.AsyncClient(transport=transport, timeout=15.0) as client:
            response = await client.post(f"http://docker/containers/{container_id}/pause")
            response.raise_for_status()
        logger.info("Paused container %s", service.docker_container)

    async def unpause_service(self, service: MonitoredService) -> None:
        if not await self.is_available():
            return
        container_id = await self._container_id(service)
        transport = httpx.AsyncHTTPTransport(uds=settings.docker_socket_path)
        async with httpx.AsyncClient(transport=transport, timeout=15.0) as client:
            response = await client.post(f"http://docker/containers/{container_id}/unpause")
            response.raise_for_status()
        logger.info("Unpaused container %s", service.docker_container)
