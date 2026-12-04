class AppError(Exception):
    status_code: int = 500
    error_type: str = "AppError"

    def __init__(self, message: str):
        self.message = message
        super().__init__(message)


class NotFoundError(AppError):
    status_code = 404
    error_type = "NotFoundError"


class ValidationError(AppError):
    status_code = 422
    error_type = "ValidationError"


class AuthenticationError(AppError):
    status_code = 401
    error_type = "AuthenticationError"


class ForbiddenError(AppError):
    status_code = 403
    error_type = "ForbiddenError"


class ConflictError(AppError):
    status_code = 409
    error_type = "ConflictError"
