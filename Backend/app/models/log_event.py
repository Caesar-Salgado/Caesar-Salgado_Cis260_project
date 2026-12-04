from datetime import datetime, timezone
from app.extensions import db


class LogEvent(db.Document):
    meta = {
        "collection": "log_events",
        "indexes": [
            "-timestamp",
            "source_type",
            "event_type",
            "severity",
            "source_ip",
            "username",
        ],
    }

    source_type = db.StringField(required=True)
    event_type = db.StringField(required=True)
    severity = db.StringField(required=True, default="low")
    timestamp = db.DateTimeField(required=True, default=lambda: datetime.now(timezone.utc))

    # Indexed top-level fields for fast dashboard filtering
    source_ip = db.StringField()
    source_port = db.IntField()
    dest_ip = db.StringField()
    dest_port = db.IntField()
    protocol = db.StringField()
    username = db.StringField()
    hostname = db.StringField()
    message = db.StringField()

    # Dual storage: original payload + normalized schema
    raw = db.DictField(default=dict)
    normalized = db.DictField(default=dict)


def serialize_document(doc: LogEvent) -> dict:
    """Convert a MongoEngine LogEvent document into a JSON-serializable dictionary."""
    return {
        "id": str(doc.id),
        "source_type": doc.source_type,
        "event_type": doc.event_type,
        "severity": doc.severity,
        "timestamp": doc.timestamp.isoformat() if doc.timestamp else None,
        "source_ip": doc.source_ip,
        "source_port": doc.source_port,
        "dest_ip": doc.dest_ip,
        "dest_port": doc.dest_port,
        "protocol": doc.protocol,
        "username": doc.username,
        "hostname": doc.hostname,
        "message": doc.message,
        "raw": doc.raw,
        "normalized": doc.normalized,
    }
