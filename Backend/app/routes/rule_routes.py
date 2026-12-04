from flask import Blueprint
from Backend.app.core.decorators import R, S
from Backend.app.controllers import rule_ctrl
from Backend.app.controllers.rule_ctrl import RuleCreateSchema, RuleUpdateSchema
from app.core.decorators import endpoint
from Backend.app.models.user import ADMIN

bp = Blueprint("rules", __name__, url_prefix="/api/rules")


@bp.get("")
@endpoint()
@R(status_code=200)
def list_rules_route():
    return rule_ctrl.list_rules()


@bp.post("")
@endpoint(roles=ADMIN)
@S(body=RuleCreateSchema)
@R(status_code=201)
def create_rule_route(body: RuleCreateSchema):
    return rule_ctrl.create_rule(body)


@bp.patch("/<rule_id>")
@endpoint(roles=ADMIN)
@S(body=RuleUpdateSchema)
@R(status_code=200)
def update_rule_route(rule_id: str, body: RuleUpdateSchema):
    return rule_ctrl.update_rule(rule_id, body)


@bp.delete("/<rule_id>")
@endpoint(roles=ADMIN)
@R(status_code=200)
def delete_rule_route(rule_id: str):
    return rule_ctrl.delete_rule(rule_id)
