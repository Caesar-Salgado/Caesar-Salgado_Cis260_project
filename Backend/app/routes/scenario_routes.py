from flask import Blueprint
from Backend.app.controllers import scenario_ctrl
from Backend.app.controllers.scenario_ctrl import ScenarioStartSchema
from Backend.app.core.decorators import R, S
from app.core.decorators import endpoint
from Backend.app.models.user import ADMIN, ANALYST

bp = Blueprint("scenarios", __name__, url_prefix="/api/scenarios")


@bp.get("/playbooks")
@endpoint()
@R(status_code=200)
def list_playbooks_route():
    return scenario_ctrl.get_available_playbooks()


@bp.get("/runs")
@endpoint()
@R(status_code=200)
def list_runs_route():
    return scenario_ctrl.list_runs()


@bp.post("/start")
@endpoint(roles=(ADMIN, ANALYST))
@S(body=ScenarioStartSchema)
@R(status_code=201)
def start_scenario_route(body: ScenarioStartSchema):
    return scenario_ctrl.start_scenario(body)


@bp.post("/runs/<run_id>/cancel")
@endpoint(roles=(ADMIN, ANALYST))
@R(status_code=200)
def cancel_scenario_route(run_id: str):
    return scenario_ctrl.cancel_scenario(run_id)
