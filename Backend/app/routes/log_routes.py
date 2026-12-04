from flask import Blueprint, Response, request
from app.controllers import log_ctrl
from app.core.decorators import R, S, endpoint
from app.core.streaming import sse_log_stream
from app.schemas.log_schemas import LogIngestSchema

bp = Blueprint("logs", __name__, url_prefix="/api/logs")


@bp.post("/ingest")
@S(body=LogIngestSchema)
@R(status_code=201)
def ingest_log(body: LogIngestSchema):
    return log_ctrl.ingest_event(body)


@bp.get("/stream")
@endpoint()
def stream_logs():
    # Support Last-Event-ID header on reconnects, defaulting to latest ("$")
    last_id = request.headers.get("Last-Event-ID", "$")
    return Response(
        sse_log_stream(last_id=last_id),
        mimetype="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",  # Disable Nginx response buffering
        },
    )
