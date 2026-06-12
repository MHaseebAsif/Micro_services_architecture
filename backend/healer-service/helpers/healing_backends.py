import json
import logging
from urllib.parse import quote

import httpx

from configs.settings import settings
from shared.constants.monitored_services import MonitoredService

logger = logging.getLogger(__name__)


class DockerHealer:
    def __init__(self) -> None:
        self._available: bool | None = None

    async def is_available(self) -> bool:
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

    async def restart_service(self, service: MonitoredService) -> str:
        transport = httpx.AsyncHTTPTransport(uds=settings.docker_socket_path)
        filters = quote(json.dumps({"name": [service.docker_container]}))
        async with httpx.AsyncClient(transport=transport, timeout=30.0) as client:
            listing = await client.get(f"http://docker/containers/json?all=true&filters={filters}")
            listing.raise_for_status()
            containers = listing.json()
            if not containers:
                raise RuntimeError(f"Container {service.docker_container} not found")

            container_id = containers[0]["Id"]
            restart = await client.post(f"http://docker/containers/{container_id}/restart?t=5")
            restart.raise_for_status()
        return "docker-restart"


class KubernetesHealer:
    def __init__(self) -> None:
        self._available: bool | None = None
        self._core_v1 = None
        self._apps_v1 = None

    def _load_client(self) -> None:
        if self._core_v1 is not None:
            return
        from kubernetes import client, config

        if settings.kubernetes_in_cluster:
            config.load_incluster_config()
        else:
            try:
                config.load_kube_config()
            except Exception:
                config.load_incluster_config()
        self._core_v1 = client.CoreV1Api()
        self._apps_v1 = client.AppsV1Api()

    async def is_available(self) -> bool:
        if settings.heal_mode.lower() == "docker":
            return False
        if self._available is not None:
            return self._available
        try:
            self._load_client()
            self._core_v1.list_namespaced_pod(
                namespace=settings.kubernetes_namespace,
                limit=1,
            )
            self._available = True
        except Exception:
            self._available = False
        return self._available

    async def restart_service(self, service: MonitoredService) -> str:
        self._load_client()
        namespace = settings.kubernetes_namespace
        deployment = service.k8s_deployment

        pods = self._core_v1.list_namespaced_pod(
            namespace=namespace,
            label_selector=f"app={deployment}",
        ).items
        if not pods:
            pods = self._core_v1.list_namespaced_pod(
                namespace=namespace,
                label_selector=f"app.kubernetes.io/name={deployment}",
            ).items

        deleted = 0
        for pod in pods:
            self._core_v1.delete_namespaced_pod(name=pod.metadata.name, namespace=namespace)
            deleted += 1

        if deleted == 0:
            from datetime import datetime, timezone

            restarted_at = datetime.now(timezone.utc).isoformat()
            self._apps_v1.patch_namespaced_deployment(
                name=deployment,
                namespace=namespace,
                body={
                    "spec": {
                        "template": {
                            "metadata": {
                                "annotations": {"healer/restartedAt": restarted_at},
                            }
                        }
                    }
                },
            )
            return "k8s-rollout-restart"

        return f"k8s-pod-delete:{deleted}"
