from datetime import datetime, timezone
from Backend.app.extensions import db


class ScenarioRun(db.Document):
    meta = {
        "collection": "scenario_runs",
        "indexes": ["-started_at", "status", "playbook_name"],
    }

    playbook_name = db.StringField(required=True)
    title = db.StringField(required=True)
    status = db.StringField(
        required=True,
        default="pending",
        choices=("pending", "running", "completed", "cancelled", "failed"),
    )
    total_steps = db.IntField(default=0)
    completed_steps = db.IntField(default=0)
    error = db.StringField()
    started_by = db.StringField()
    started_at = db.DateTimeField(default=lambda: datetime.now(timezone.utc))
    finished_at = db.DateTimeField()


def serialize_scenario_run(run: ScenarioRun) -> dict:
    return {
        "id": str(run.id),
        "playbook_name": run.playbook_name,
        "title": run.title,
        "status": run.status,
        "total_steps": run.total_steps,
        "completed_steps": run.completed_steps,
        "error": run.error,
        "started_by": run.started_by,
        "started_at": run.started_at.isoformat() if run.started_at else None,
        "finished_at": run.finished_at.isoformat() if run.finished_at else None,
    }
