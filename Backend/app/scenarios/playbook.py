from pathlib import Path
import yaml
from app.core.exceptions import AppValidationError, NotFoundError

PLAYBOOK_DIR = Path(__file__).parent / "playbooks"


def load_playbook(name: str) -> dict:
    """Safely load and validate a YAML scenario playbook by name."""
    target = (PLAYBOOK_DIR / f"{name}.yml").resolve()
    if target.parent != PLAYBOOK_DIR.resolve() or not target.exists():
        raise NotFoundError(f"Playbook '{name}' not found")

    with open(target, encoding="utf-8") as f:
        playbook = yaml.safe_load(f)

    if not isinstance(playbook, dict) or "steps" not in playbook:
        raise AppValidationError("Playbook missing required 'steps' list")

    return playbook


def list_playbooks() -> list[dict]:
    """Return metadata for all available YAML playbooks."""
    if not PLAYBOOK_DIR.exists():
        return []

    items = []
    for path in sorted(PLAYBOOK_DIR.glob("*.yml")):
        with open(path, encoding="utf-8") as f:
            data = yaml.safe_load(f) or {}
        items.append({
            "name": path.stem,
            "title": data.get("name", path.stem),
            "description": data.get("description", ""),
            "mitre_techniques": data.get("mitre_techniques", []),
            "step_count": len(data.get("steps", [])),
        })
    return items
