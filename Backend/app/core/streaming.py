import json
import logging
import time
from typing import Iterator
from Backend.app.config import get_settings
from Backend.app.extensions import get_redis
from Backend.app.models.alert import Alert, serialize_alert
from Backend.app.models.log_event import LogEvent, serialize_document

logger = logging.getLogger(__name__)


def publish_log_event(event: LogEvent) -> str:
    config = get_settings()
    r = get_redis()
    payload = serialize_document(event)
    return r.xadd(
        name=config.STREAM_KEY,
        fields={
            "event_id": payload["id"],
            "data": json.dumps(payload),
        },
    )


def publish_alert(alert: Alert) -> str:
    config = get_settings()
    r = get_redis()
    payload = serialize_alert(alert)
    return r.xadd(
        name=config.ALERT_STREAM_KEY,
        fields={
            "alert_id": payload["id"],
            "data": json.dumps(payload),
        },
    )


def sse_log_stream(last_id: str = "$", stream_key: str | None = None) -> Iterator[str]:
    config = get_settings()
    r = get_redis()
    target_stream = stream_key or config.STREAM_KEY

    while True:
        try:
            results = r.xread(
                streams={target_stream: last_id},
                count=10,
                block=config.STREAM_BLOCK_MS,
            )
            if results:
                for _, entries in results:
                    for entry_id, raw_fields in entries:
                        last_id = entry_id
                        payload = raw_fields.get("data", raw_fields)
                        data_str = payload if isinstance(payload, str) else json.dumps(payload)
                        yield f"id: {entry_id}\ndata: {data_str}\n\n"
            else:
                yield ": keepalive\n\n"
        except GeneratorExit:
            break
        except Exception:
            logger.exception("SSE stream error")
            yield ": error\n\n"
            time.sleep(1)

