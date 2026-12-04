from datetime import datetime
from enum import Enum
from typing import Any
from pydantic import BaseModel, ConfigDict, Field


class SourceType(str, Enum):
    FIREWALL = "firewall"
    IDS = "ids"
    AUTH = "auth"
    ENDPOINT = "endpoint"
    DNS = "dns"
    PROXY = "proxy"
    GENERIC = "generic"


class LogIngestSchema(BaseModel):
    model_config = ConfigDict(extra="allow")
    source_type: SourceType
    event_type: str = Field(..., min_length=1, max_length=128)
    timestamp: datetime | None = None
    source_ip: str | None = None
    source_port: int | None = Field(default=None, ge=0, le=65535)
    dest_ip: str | None = None
    dest_port: int | None = Field(default=None, ge=0, le=65535)
    protocol: str | None = None
    username: str | None = None
    hostname: str | None = None
    message: str | None = None
    scenario_run_id: str | None = None
    action: str | None = None
    bytes_sent: int | None = None
    bytes_received: int | None = None
    url: str | None = None
    http_method: str | None = None
    status_code: int | None = None
    user_agent: str | None = None
    auth_method: str | None = None
    result: str | None = None
    failure_reason: str | None = None
    process_name: str | None = None
    process_id: int | None = None
    command_line: str | None = None
    file_path: str | None = None
    signature_id: str | None = None
    signature_name: str | None = None
    query: str | None = None
    query_type: str | None = None
    response_code: str | None = None
    metadata: dict[str, Any] | None = None
