from flask import Flask
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from flask_mongoengine import MongoEngine
from redis import Redis

db = MongoEngine()
redis_client: Redis | None = None
limiter = Limiter(key_func=get_remote_address)


def init_extensions(app: Flask) -> None:
    """Bind MongoEngine and Redis connections to the Flask app instance."""
    db.init_app(app)

    global redis_client
    redis_client = Redis.from_url(
        app.config["REDIS_URL"],
        decode_responses=True,
    )


def init_rate_limiter(app: Flask) -> None:
    """Initialize Flask-Limiter using the Redis backend configured in app.config."""
    limiter.init_app(app)


def get_redis() -> Redis:
    """Safe accessor to ensure Redis is initialized before use."""
    if redis_client is None:
        raise RuntimeError("Redis client has not been initialized. Call init_extensions() first.")
    return redis_client
