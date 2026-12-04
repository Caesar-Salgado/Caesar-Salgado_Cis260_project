from flask import Blueprint, Response, request
from Backend.app.controllers import log_ctrl
from Backend.app.core.decorators import R, S
from app.core.decorators import endpoint
from Backend.app.core.streaming import sse_log_stream
from Backend.app.schemas.log_schemas import LogIngestSchema
from Backend.app.controllers.log_ctrl import LogSearchQuery
from app.core.decorators import endpoint

bp = Blueprint("logs", __name__, url_prefix="/api/logs")

@bp.get("")
@endpoint()
@S(query=LogSearchQuery)
@R(status_code=200)
def list_logs(query: LogSearchQuery):
    return log_ctrl.search_logs(query)

@bp.post("/ingest")
@S(body=LogIngestSchema)
@R(status_code=201)
def ingest_log(body: LogIngestSchema):
    return log_ctrl.ingest_event(body)


@bp.get("/stream")
@endpoint()
def stream_logs(): 
    last_id = request.headers.get("Last-Event-ID", "$")
    return Response(
        sse_log_stream(last_id=last_id),
        mimetype="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no", 
        },
    )
