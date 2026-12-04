import json
from flask import current_app
from Backend.app.extensions import get_redis
from Backend.app.models.log_event import LogEvent, serialize_document


def publish_log_event(event: LogEvent) -> str: 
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
