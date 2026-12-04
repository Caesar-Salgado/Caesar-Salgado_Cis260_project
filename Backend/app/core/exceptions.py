class AppError(Exception):
    """Base application exception with an HTTP status code."""
    status_code: int = 500

    def __init__(self, message: str, status_code: int | None = None):
        super().__init__(message)
        self.message = message
        if status_code is not None:
            self.status_code = status_code


class AuthenticationError(AppError):
    status_code = 401


class ForbiddenError(AppError):
    status_code = 403


class AppValidationError(AppError):
    status_code = 422

class NotFoundError(AppError):
    status_code = 404