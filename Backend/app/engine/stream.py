import json
from flask import current_app
from app.extensions import get_redis
from app.models.log_event import LogEvent, serialize_document


def publish_log_event(event: LogEvent) -> str:
    """Publish a serialized LogEvent onto the Redis Stream for the correlation engine."""
    r = get_redis()
    stream_key = current_app.config["STREAM_KEY"]
    payload = serialize_document(event)

    # Redis XADD requires flat string key-value pairs
    entry = {
        "event_id": payload["id"],
        "source_type": payload["source_type"],
        "event_type": payload["event_type"],
        "severity": payload["severity"],
        "data": json.dumps(payload),
    }

    return r.xadd(name=stream_key, fields=entry)
