from functools import wraps
from flask import Request, g, request

from app.core.auth import decode_access_token
from app.core.exceptions import AuthenticationError, ForbiddenError
from app.models.user import User


def _extract_token(req: Request) -> str | None:
    """Extract Bearer token from Authorization header or query param (for SSE)."""
    auth_header = req.headers.get("Authorization", "")
    if auth_header.startswith("Bearer "):
        token = auth_header.removeprefix("Bearer ").strip()
        if token:
            return token

    # Fallback for browser EventSource (SSE) connections
    query_token = req.args.get("token", "").strip()
    if query_token:
        return query_token

    return None


def endpoint(roles: str | tuple[str, ...] | None = None):
    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            token = _extract_token(request)
            if token is None:
                raise AuthenticationError("Missing token")

            payload = decode_access_token(token)
            user = User.objects(id=payload["sub"]).first()

            if user is None or not user.is_active:
                raise AuthenticationError("Invalid or inactive user")

            if roles and user.role not in (
                roles if isinstance(roles, tuple) else (roles,)
            ):
                raise ForbiddenError("Insufficient permissions")

            g.current_user = user
            return fn(*args, **kwargs)
        return wrapper
    return decorator
