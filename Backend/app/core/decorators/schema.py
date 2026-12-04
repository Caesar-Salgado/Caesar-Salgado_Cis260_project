from functools import wraps
from flask import request
from pydantic import BaseModel, ValidationError

from Backend.app.core.exceptions import AppValidationError


def S(
    body: type[BaseModel] | None = None,
    query: type[BaseModel] | None = None,
):
    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            if body:
                raw_json = request.get_json(silent=True)
                if raw_json is None:
                    raise AppValidationError("Request body must be valid JSON")
                try:
                    parsed = body.model_validate(raw_json)
                except ValidationError as e:
                    raise AppValidationError(str(e))
                kwargs["body"] = parsed

            if query:
                try:
                    parsed = query.model_validate(request.args.to_dict())
                except ValidationError as e:
                    raise AppValidationError(str(e))
                kwargs["query"] = parsed

            return fn(*args, **kwargs)
        return wrapper
    return decorator
