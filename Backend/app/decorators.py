from functools import wraps
from typing import Any, Callable, Type
from flask import jsonify, request
from pydantic import BaseModel, ValidationError


def S(body: Type[BaseModel]):
    """Validate incoming JSON request body against a Pydantic schema."""
    def decorator(fn: Callable) -> Callable:
        @wraps(fn)
        def wrapper(*args, **kwargs):
            payload = request.get_json(silent=True)
            if payload is None:
                return jsonify({"error": "Invalid or missing JSON payload"}), 400
            try:
                validated_body = body.model_validate(payload)
            except ValidationError as exc:
                return jsonify({
                    "error": "Validation Error",
                    "details": exc.errors(include_url=False),
                }), 422
            return fn(*args, body=validated_body, **kwargs)
        return wrapper
    return decorator


def R(status_code: int = 200):
    """Serialize controller dictionary output into a Flask JSON response."""
    def decorator(fn: Callable) -> Callable:
        @wraps(fn)
        def wrapper(*args, **kwargs):
            result: Any = fn(*args, **kwargs)
            return jsonify(result), status_code
        return wrapper
    return decorator
