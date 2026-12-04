from datetime import datetime, timezone
from app.core.streaming import publish_log_event
from app.engine.normalizer import normalize
from app.engine.severity import classify_severity
from app.models.log_event import LogEvent, serialize_document
from app.schemas.log_schemas import LogIngestSchema


def ingest_event(body: LogIngestSchema) -> dict:
    raw = body.model_dump(mode="json", exclude_none=True)

    # Normalize: common fields + source-specific extraction
    normalized_data = normalize(raw)

    # Classify severity based on event type and content
    severity = classify_severity(raw)

    # Build and save the document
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

    # Publish to Redis Stream for real-time consumers
    publish_log_event(event)

    return serialize_document(event)
