from datetime import datetime, timedelta, timezone
from Backend.app.core.exceptions import AppValidationError
from Backend.app.models.alert import Alert
from Backend.app.models.log_event import LogEvent, serialize_document

VALID_PIVOT_FIELDS = {
    "source_ip",
    "dest_ip",
    "username",
    "hostname",
    "event_type",
    "source_type",
}


def get_timeline(hours: int = 24, bucket_minutes: int = 15) -> list[dict]:
    cutoff = datetime.now(timezone.utc) - timedelta(hours=hours)

    pipeline = [
        {"$match": {"timestamp": {"$gte": cutoff}}},
        {
            "$group": {
                "_id": {
                    "$dateTrunc": {
                        "date": "$timestamp",
                        "unit": "minute",
                        "binSize": bucket_minutes,
                    }
                },
                "count": {"$sum": 1},
                "critical": {
                    "$sum": {"$cond": [{"$eq": ["$severity", "critical"]}, 1, 0]}
                },
                "high": {
                    "$sum": {"$cond": [{"$eq": ["$severity", "high"]}, 1, 0]}
                },
                "medium": {
                    "$sum": {"$cond": [{"$eq": ["$severity", "medium"]}, 1, 0]}
                },
                "low": {
                    "$sum": {"$cond": [{"$eq": ["$severity", "low"]}, 1, 0]}
                },
            }
        },
        {"$sort": {"_id": 1}},
    ]

    results = list(LogEvent.objects.aggregate(pipeline))
    return [
        {
            "timestamp": row["_id"].isoformat() if row.get("_id") else None,
            "count": row["count"],
            "critical": row["critical"],
            "high": row["high"],
            "medium": row["medium"],
            "low": row["low"],
        }
        for row in results
    ]


def get_summary(hours: int = 24) -> dict:
    """Aggregate KPI counts, severity breakdown, and top source IPs for dashboard cards."""
    cutoff = datetime.now(timezone.utc) - timedelta(hours=hours)

    severity_pipeline = [
        {"$match": {"timestamp": {"$gte": cutoff}}},
        {"$group": {"_id": "$severity", "count": {"$sum": 1}}},
    ]
    top_sources_pipeline = [
        {"$match": {"timestamp": {"$gte": cutoff}, "source_ip": {"$ne": None}}},
        {"$group": {"_id": "$source_ip", "count": {"$sum": 1}}},
        {"$sort": {"count": -1}},
        {"$limit": 10},
    ]

    severity_counts = {
        row["_id"]: row["count"]
        for row in LogEvent.objects.aggregate(severity_pipeline)
    }
    top_sources = [
        {"source_ip": row["_id"], "count": row["count"]}
        for row in LogEvent.objects.aggregate(top_sources_pipeline)
    ]

    return {
        "total_events": sum(severity_counts.values()),
        "open_alerts": Alert.objects(status="open").count(),
        "severity_breakdown": severity_counts,
        "top_sources": top_sources,
    }


def pivot(field: str, value: str, limit: int = 100) -> list[dict]:
    """Find all events matching a specific whitelisted indicator field."""
    if field not in VALID_PIVOT_FIELDS:
        raise AppValidationError(f"Invalid pivot field: {field}")

    docs = LogEvent.objects(**{field: value}).order_by("-timestamp").limit(limit)
    return [serialize_document(doc) for doc in docs]
