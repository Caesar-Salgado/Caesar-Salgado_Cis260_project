from datetime import datetime, timezone
from Backend.app.extensions import db

ADMIN = "admin"
ANALYST = "analyst"
VIEWER = "viewer"


class User(db.Document):
    meta = {
        "collection": "users",
        "indexes": ["username", "role", "is_active"],
    }

    username = db.StringField(required=True, unique=True, max_length=64)
    password_hash = db.StringField(required=True)
    role = db.StringField(required=True, default=ANALYST, choices=(ADMIN, ANALYST, VIEWER))
    is_active = db.BooleanField(required=True, default=True)
    created_at = db.DateTimeField(default=lambda: datetime.now(timezone.utc))


def serialize_user(user: User) -> dict:
    return {
        "id": str(user.id),
        "username": user.username,
        "role": user.role,
        "is_active": user.is_active,
        "created_at": user.created_at.isoformat() if user.created_at else None,
    }
