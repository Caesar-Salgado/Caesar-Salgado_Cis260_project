# app/controllers/alert_ctrl.py
from pydantic import BaseModel, Field
from app.core.exceptions import NotFoundError
from app.models.alert import Alert, serialize_alert


class AlertQuerySchema(BaseModel):
    status: str | None = None
    severity: str | None = None
    limit: int = Field(default=50, ge=1, le=200)


class AlertStatusUpdateSchema(BaseModel):
    status: str = Field(..., pattern="^(open|acknowledged|resolved)$")


def list_alerts(query: AlertQuerySchema) -> list[dict]:
    filters = {}
    if query.status:
        filters["status"] = query.status
    if query.severity:
        filters["severity"] = query.severity

    alerts = Alert.objects(**filters).order_by("-created_at").limit(query.limit)
    return [serialize_alert(a) for a in alerts]


def update_status(alert_id: str, body: AlertStatusUpdateSchema) -> dict:
    alert = Alert.objects(id=alert_id).first()
    if alert is None:
        raise NotFoundError(f"Alert '{alert_id}' not found")

    alert.update(status=body.status)
    alert.reload()
    return serialize_alert(alert)
