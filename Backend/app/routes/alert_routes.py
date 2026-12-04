# app/routes/alert_routes.py
from flask import Blueprint, Response, request
from Backend.app.core.decorators import R, S
from Backend.app.controllers import alert_ctrl
from Backend.app.controllers.alert_ctrl import AlertQuerySchema, AlertStatusUpdateSchema
from app.core.decorators import endpoint
from Backend.app.core.streaming import sse_log_stream
from Backend.app.models.user import ADMIN, ANALYST

bp = Blueprint("alerts", __name__, url_prefix="/api/alerts")


@bp.get("")
@endpoint()
@S(query=AlertQuerySchema)
@R(status_code=200)
def get_alerts_route(query: AlertQuerySchema):
    return alert_ctrl.list_alerts(query)


@bp.patch("/<alert_id>/status")
@endpoint(roles=(ADMIN, ANALYST))
@S(body=AlertStatusUpdateSchema)
@R(status_code=200)
def update_alert_status_route(alert_id: str, body: AlertStatusUpdateSchema):
    return alert_ctrl.update_status(alert_id, body)


@bp.get("/stream")
@endpoint()
def stream_alerts_route():
    from Backend.app.config import get_settings
    config = get_settings()
    last_id = request.headers.get("Last-Event-ID", "$")
    return Response(
        sse_log_stream(last_id=last_id, stream_key=config.ALERT_STREAM_KEY),
        mimetype="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )
