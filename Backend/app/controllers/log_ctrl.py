from datetime import datetime, timezone
from Backend.app.core.streaming import publish_log_event
from Backend.app.engine.normalizer import normalize
from Backend.app.engine.severity import classify_severity
from Backend.app.models.log_event import LogEvent, serialize_document
from Backend.app.schemas.log_schemas import LogIngestSchema
from pydantic import BaseModel, Field


class LogSearchQuery(BaseModel):
    source_type: str | None = None
    event_type: str | None = None
    severity: str | None = None
    source_ip: str | None = None
    username: str | None = None
    limit: int = Field(default=100, ge=1, le=500)


def search_logs(query: LogSearchQuery) -> list[dict]:
    filters = {}
    if query.source_type:
        filters["source_type"] = query.source_type
    if query.event_type:
        filters["event_type"] = query.event_type
    if query.severity:
        filters["severity"] = query.severity
    if query.source_ip:
        filters["source_ip"] = query.source_ip
    if query.username:
        filters["username"] = query.username

    events = LogEvent.objects(**filters).order_by("-timestamp").limit(query.limit)
    return [serialize_document(e) for e in events]


def ingest_event(body: LogIngestSchema) -> dict:
    raw = body.model_dump(mode="json", exclude_none=True)
    normalized_data = normalize(raw)
    severity = classify_severity(raw)
    event = LogEvent(
        source_type=raw["source_type"],
        event_type=raw["event_type"],
        severity=severity,
        timestamp=body.timestamp or datetime.now(timezone.utc),
        source_ip=raw.get("source_ip"),
        source_port=raw.get("source_port"),
        dest_ip=raw.get("dest_ip"),
        dest_port=raw.get("dest_port"),
        protocol=raw.get("protocol"),
        username=raw.get("username"),
        hostname=raw.get("hostname"),
        message=raw.get("message"),
        scenario_run_id=raw.get("scenario_run_id"),
        raw=raw,
        normalized=normalized_data,
    )
    event.save()
    publish_log_event(event)

    return serialize_document(event)
