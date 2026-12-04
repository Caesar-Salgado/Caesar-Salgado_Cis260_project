from typing import Any
from pydantic import BaseModel, Field
from Backend.app.core.errors import ConflictError, NotFoundError
from Backend.app.models.correlation_rule import CorrelationRule


class RuleCreateSchema(BaseModel):
    name: str = Field(..., min_length=1, max_length=128)
    description: str = ""
    enabled: bool = True
    severity: str = Field(default="high", pattern="^(info|low|medium|high|critical)$")
    rule_type: str = Field(..., pattern="^(threshold|sequence|aggregation)$")
    source_type: str | None = None
    event_type: str | None = None
    conditions: dict[str, Any] = Field(default_factory=dict)


class RuleUpdateSchema(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=128)
    description: str | None = None
    enabled: bool | None = None
    severity: str | None = Field(default=None, pattern="^(info|low|medium|high|critical)$")
    conditions: dict[str, Any] | None = None


def serialize_rule(rule: CorrelationRule) -> dict:
    return {
        "id": str(rule.id),
        "name": rule.name,
        "description": rule.description,
        "enabled": rule.enabled,
        "severity": rule.severity,
        "rule_type": rule.rule_type,
        "source_type": rule.source_type,
        "event_type": rule.event_type,
        "conditions": rule.conditions,
        "created_at": rule.created_at.isoformat() if rule.created_at else None,
    }


def list_rules() -> list[dict]:
    rules = CorrelationRule.objects().order_by("-created_at")
    return [serialize_rule(r) for r in rules]


def create_rule(body: RuleCreateSchema) -> dict:
    if CorrelationRule.objects(name=body.name).first():
        raise ConflictError(f"Correlation rule '{body.name}' already exists")

    rule = CorrelationRule(**body.model_dump())
    rule.save()
    return serialize_rule(rule)


def update_rule(rule_id: str, body: RuleUpdateSchema) -> dict:
    rule = CorrelationRule.objects(id=rule_id).first()
    if rule is None:
        raise NotFoundError(f"Correlation rule '{rule_id}' not found")

    updates = body.model_dump(exclude_none=True)
    if "name" in updates:
        existing = CorrelationRule.objects(name=updates["name"], id__ne=rule.id).first()
        if existing:
            raise ConflictError(f"Correlation rule '{updates['name']}' already exists")

    if updates:
        rule.update(**updates)
        rule.reload()
    return serialize_rule(rule)


def delete_rule(rule_id: str) -> dict:
    rule = CorrelationRule.objects(id=rule_id).first()
    if rule is None:
        raise NotFoundError(f"Correlation rule '{rule_id}' not found")

    rule.delete()
    return {"deleted": True, "id": rule_id}
