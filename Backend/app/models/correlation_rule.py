from datetime import datetime, timezone
from app.extensions import db


class CorrelationRule(db.Document):
    meta = {
        "collection": "correlation_rules",
        "indexes": ["enabled", "rule_type"],
    }

    name = db.StringField(required=True, unique=True)
    description = db.StringField(default="")
    enabled = db.BooleanField(default=True)
    severity = db.StringField(required=True, default="high")

    # Supported types: "threshold", "sequence", "aggregation"
    rule_type = db.StringField(
        required=True,
        choices=("threshold", "sequence", "aggregation"),
    )

    # Optional pre-filters before running the evaluator
    source_type = db.StringField()
    event_type = db.StringField()

    # Rule-specific parameters (group_by, window_seconds, threshold, steps, distinct_field, etc.)
    conditions = db.DictField(required=True, default=dict)
    created_at = db.DateTimeField(default=lambda: datetime.now(timezone.utc))
