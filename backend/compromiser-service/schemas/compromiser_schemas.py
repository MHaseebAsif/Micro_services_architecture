from enum import Enum
from typing import Literal

from pydantic import BaseModel, Field


class CompromiseMode(str, Enum):
    INJECTION = "injection"
    LOAD = "load"
    BOTH = "both"


class CompromiseRequest(BaseModel):
    mode: CompromiseMode = CompromiseMode.BOTH


class ServiceStatusResponse(BaseModel):
    name: str
    display_name: str
    port: int
    base_url: str
    compromised: bool
    compromise_mode: str | None = None
    compromised_at: str | None = None
    reachable: bool
    response_ms: float | None = None


class ServicesListResponse(BaseModel):
    items: list[ServiceStatusResponse]
    total: int


class CompromiseResponse(BaseModel):
    name: str
    mode: str
    message: str
    compromised: bool = True


class RestoreResponse(BaseModel):
    name: str
    message: str
    compromised: bool = False
