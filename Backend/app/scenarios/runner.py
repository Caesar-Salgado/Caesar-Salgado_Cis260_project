import copy
import logging
import threading
import time
from datetime import datetime, timezone
from flask import Flask

from Backend.app.controllers import log_ctrl
from Backend.app.models.scenario_run import ScenarioRun
from Backend.app.scenarios.playbook import load_playbook
from Backend.app.schemas.log_schemas import LogIngestSchema

logger = logging.getLogger(__name__)


def _ingest_scenario_event(event_data: dict) -> dict:
    """Validate and route a simulated playbook event through the standard ingestion pipeline."""
    schema = LogIngestSchema.model_validate(event_data)
    return log_ctrl.ingest_event(schema)


class ScenarioRunner:
    _active_runs: dict[str, threading.Thread] = {}

    @classmethod
    def start(cls, playbook_name: str, run_id: str, app: Flask) -> None:
        thread = threading.Thread(
            target=cls._execute,
            args=(playbook_name, run_id, app),
            daemon=True,
            name=f"scenario-{run_id}",
        )
        cls._active_runs[run_id] = thread
        thread.start()

    @classmethod
    def _execute(cls, playbook_name: str, run_id: str, app: Flask) -> None:
        with app.app_context():
            playbook = load_playbook(playbook_name)
            run = ScenarioRun.objects(id=run_id).first()
            if run is None:
                cls._active_runs.pop(run_id, None)
                return

            try:
                run.update(status="running")
                for idx, step in enumerate(playbook["steps"], start=1):
                    if run.reload().status == "cancelled":
                        break

                    delay = float(step.get("delay", 0))
                    if delay > 0:
                        time.sleep(delay)

                    # Re-check cancellation after sleeping so stops feel immediate
                    if run.reload().status == "cancelled":
                        break

                    event_data = copy.deepcopy(step["event"])
                    event_data["scenario_run_id"] = str(run_id)
                    _ingest_scenario_event(event_data)
                    run.update(completed_steps=idx)

                final_status = "cancelled" if run.reload().status == "cancelled" else "completed"
                run.update(status=final_status, finished_at=datetime.now(timezone.utc))
            except Exception as exc:
                logger.exception("Scenario run %s failed", run_id)
                run.update(
                    status="failed",
                    error=str(exc),
                    finished_at=datetime.now(timezone.utc),
                )
            finally:
                cls._active_runs.pop(run_id, None)
