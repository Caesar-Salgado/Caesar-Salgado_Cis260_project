from datetime import datetime, timezone
from flask import current_app, g
from pydantic import BaseModel, Field

from app.core.exceptions import NotFoundError
from app.models.scenario_run import ScenarioRun, serialize_scenario_run
from app.scenarios.playbook import list_playbooks, load_playbook
from app.scenarios.runner import ScenarioRunner


class ScenarioStartSchema(BaseModel):
    playbook_name: str = Field(..., min_length=1, max_length=128)


def get_available_playbooks() -> dict:
    return {"playbooks": list_playbooks()}


def start_scenario(body: ScenarioStartSchema) -> dict:
    playbook = load_playbook(body.playbook_name)
    run = ScenarioRun(
        playbook_name=body.playbook_name,
        title=playbook.get("name", body.playbook_name),
        status="pending",
        total_steps=len(playbook["steps"]),
        started_by=g.current_user.username,
    )
    run.save()

    # Pass the underlying Flask app object (not the proxy) to the background thread
    app = current_app._get_current_object()
    ScenarioRunner.start(body.playbook_name, str(run.id), app)

    return serialize_scenario_run(run)


def cancel_scenario(run_id: str) -> dict:
    run = ScenarioRun.objects(id=run_id).first()
    if run is None:
        raise NotFoundError(f"Scenario run '{run_id}' not found")

    if run.status in ("pending", "running"):
        run.update(status="cancelled", finished_at=datetime.now(timezone.utc))
        run.reload()

    return serialize_scenario_run(run)


def list_runs() -> dict:
    runs = ScenarioRun.objects().order_by("-started_at").limit(25)
    return {"runs": [serialize_scenario_run(r) for r in runs]}
