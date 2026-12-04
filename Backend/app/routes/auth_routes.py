from flask import Blueprint, g
from Backend.app.controllers import auth_ctrl
from Backend.app.core.decorators import R, S
from app.core.decorators import endpoint
from Backend.app.extensions import limiter
from Backend.app.models.user import serialize_user
from Backend.app.schemas.auth_schemas import LoginSchema

bp = Blueprint("auth", __name__, url_prefix="/api/auth")


@bp.post("/login")
@limiter.limit("10 per minute")
@S(body=LoginSchema)
@R(status_code=200)
def login_route(body: LoginSchema):
    return auth_ctrl.login(body)


@bp.get("/me")
@endpoint()
@R(status_code=200)
def current_user_route():
    return serialize_user(g.current_user)
