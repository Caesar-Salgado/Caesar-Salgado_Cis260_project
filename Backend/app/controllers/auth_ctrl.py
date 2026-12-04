from Backend.app.core.auth import create_access_token, verify_password_timing_safe
from Backend.app.core.exceptions import AuthenticationError
from Backend.app.models.user import User, serialize_user
from Backend.app.schemas.auth_schemas import LoginSchema


def login(body: LoginSchema) -> dict:
    user = User.objects(username=body.username).first()
    stored_hash = user.password_hash if user else None

    if not verify_password_timing_safe(body.password, stored_hash) or user is None:
        raise AuthenticationError("Invalid username or password")

    if not user.is_active:
        raise AuthenticationError("Account is disabled")

    token = create_access_token(user)
    return {
        "access_token": token,
        "token_type": "bearer",
        "user": serialize_user(user),
    }
