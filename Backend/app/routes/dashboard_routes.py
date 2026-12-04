from flask import Blueprint
from pydantic import BaseModel, Field
from Backend.app.core.decorators import R, S
from Backend.app.controllers import dashboard_ctrl
from app.core.decorators import endpoint

bp = Blueprint("dashboard", __name__, url_prefix="/api/dashboard")


class TimelineQuery(BaseModel):
    hours: int = Field(default=24, ge=1, le=168)
    bucket_minutes: int = Field(default=15, ge=1, le=1440)


class HoursQuery(BaseModel):
    hours: int = Field(default=24, ge=1, le=168)


class PivotQuery(BaseModel):
    field: str = Field(..., min_length=1)
    value: str = Field(..., min_length=1)
    limit: int = Field(default=100, ge=1, le=500)


@bp.get("/timeline")
@endpoint()
@S(query=TimelineQuery)
@R(status_code=200)
def timeline_route(query: TimelineQuery):
    return dashboard_ctrl.get_timeline(
        hours=query.hours,
        bucket_minutes=query.bucket_minutes,
    )


@bp.get("/severity")
@endpoint()
@S(query=HoursQuery)
@R(status_code=200)
def severity_route(query: HoursQuery):
    return dashboard_ctrl.get_severity_breakdown(hours=query.hours)


@bp.get("/top-sources")
@endpoint()
@S(query=HoursQuery)
@R(status_code=200)
def top_sources_route(query: HoursQuery):
    return dashboard_ctrl.get_top_sources(hours=query.hours)


@bp.get("/summary")
@endpoint()
@S(query=HoursQuery)
@R(status_code=200)
def summary_route(query: HoursQuery):
    return dashboard_ctrl.get_summary(hours=query.hours)


@bp.get("/pivot")
@endpoint()
@S(query=PivotQuery)
@R(status_code=200)
def pivot_route(query: PivotQuery):
    return dashboard_ctrl.pivot(
        field=query.field,
        value=query.value,
        limit=query.limit,
    )
