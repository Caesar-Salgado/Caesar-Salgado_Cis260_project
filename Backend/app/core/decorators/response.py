from functools import wraps
from flask import Response, jsonify


def R(status_code: int = 200):
    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            result = fn(*args, **kwargs)
            if isinstance(result, Response):
                return result
            return jsonify(result), status_code
        return wrapper
    return decorator
