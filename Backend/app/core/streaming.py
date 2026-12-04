import json
import logging
import time
from typing import Iterator
from app.config import get_settings
from app.extensions import get_redis
from app.models.log_event import LogEvent, serialize_document

logger = logging.getLogger(__name__)


def publish_log_event(event: LogEvent) -> str:
    """Publish a serialized LogEvent to the Redis Stream for real-time consumers."""
    config = get_settings()
    r = get_redis()
    payload = serialize_document(event)

    entry = {
        "event_id": payload["id"],
        "source_type": payload["source_type"],
        "event_type": payload["event_type"],
        "severity": payload["severity"],
        "data": json.dumps(payload),
    }

    return r.xadd(name=config.STREAM_KEY, fields=entry)


def sse_log_stream(last_id: str = "$") -> Iterator[str]:
    """Generator that yields SSE events from the log stream."""
    config = get_settings()
    r = get_redis()

    while True:
        try:
            results = r.xread(
                streams={config.STREAM_KEY: last_id},
                count=10,
                block=config.STREAM_BLOCK_MS,
            )
            if results:
                for _, entries in results:
                    for entry_id, raw_fields in entries:
                        last_id = entry_id
                        payload = raw_fields.get("data", raw_fields)
                        if isinstance(payload, str):
                            yield f"id: {entry_id}\ndata: {payload}\n\n"
                        else:
                            yield f"id: {entry_id}\ndata: {json.dumps(payload)}\n\n"
            else:
                # No events within block timeout - send keepalive
                yield ": keepalive\n\n"
        except GeneratorExit:
            break
        except Exception:
            logger.exception("SSE stream error")
            yield ": error\n\n"
            time.sleep(1)
