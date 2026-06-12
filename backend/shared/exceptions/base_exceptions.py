class ServiceError(Exception):
    def __init__(self, message: str, code: str = "SERVICE_ERROR", status_code: int = 500):
        self.message = message
        self.code = code
        self.status_code = status_code
        super().__init__(message)


class NotFoundError(ServiceError):
    def __init__(self, message: str = "Resource not found", code: str = "NOT_FOUND"):
        super().__init__(message, code=code, status_code=404)


class UnauthorizedError(ServiceError):
    def __init__(self, message: str = "Unauthorized", code: str = "UNAUTHORIZED"):
        super().__init__(message, code=code, status_code=401)


class ForbiddenError(ServiceError):
    def __init__(self, message: str = "Forbidden", code: str = "FORBIDDEN"):
        super().__init__(message, code=code, status_code=403)


class ConflictError(ServiceError):
    def __init__(self, message: str = "Conflict", code: str = "CONFLICT"):
        super().__init__(message, code=code, status_code=409)


class ValidationError(ServiceError):
    def __init__(self, message: str = "Validation failed", code: str = "VALIDATION_ERROR"):
        super().__init__(message, code=code, status_code=422)
