from datetime import datetime, timezone
from app.extensions import db


class Alert(db.Document):
    meta = {
        "collection": "alerts",
        "indexes": ["-created_at", "status", "severity", "rule_id"],
    }

    rule_id = db.StringField(required=True)
    rule_name = db.StringField(required=True)
    severity = db.StringField(required=True, default="high")
    status = db.StringField(
        required=True,
        default="open",
        choices=("open", "acknowledged", "resolved"),
    )
    description = db.StringField(default="")
    source_ip = db.StringField()
    username = db.StringField()
    hostname = db.StringField()

    # IDs of the LogEvent documents that triggered this alert
    matched_event_ids = db.ListField(db.StringField(), default=list)
    created_at = db.DateTimeField(default=lambda: datetime.now(timezone.utc))


def serialize_alert(alert: Alert) -> dict:
    return {
        "id": str(alert.id),
        "rule_id": alert.rule_id,
        "rule_name": alert.rule_name,
        "severity": alert.severity,
        "status": alert.status,
        "description": alert.description,
        "source_ip": alert.source_ip,
        "username": alert.username,
        "hostname": alert.hostname,
        "matched_event_ids": alert.matched_event_ids,
        "created_at": alert.created_at.isoformat() if alert.created_at else None,
    }
