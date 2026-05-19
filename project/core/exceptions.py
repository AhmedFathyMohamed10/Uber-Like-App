from rest_framework.views import exception_handler
from rest_framework.response import Response
from rest_framework import status


class AppException(Exception):
    def __init__(self, error_code, message, status_code=status.HTTP_400_BAD_REQUEST):
        self.error_code = error_code
        self.message = message
        self.status_code = status_code


class InvalidStatusTransition(AppException):
    def __init__(self, current, target):
        super().__init__(
            error_code="INVALID_STATUS_TRANSITION",
            message=f"Cannot transition from '{current}' to '{target}'.",
            status_code=status.HTTP_409_CONFLICT,
        )


class NotFound(AppException):
    def __init__(self, resource="Resource"):
        super().__init__(
            error_code="NOT_FOUND",
            message=f"{resource} not found.",
            status_code=status.HTTP_404_NOT_FOUND,
        )


class Conflict(AppException):
    def __init__(self, message="Conflict"):
        super().__init__(
            error_code="CONFLICT",
            message=message,
            status_code=status.HTTP_409_CONFLICT,
        )


class Unauthorized(AppException):
    def __init__(self, message="Unauthorized"):
        super().__init__(
            error_code="UNAUTHORIZED",
            message=message,
            status_code=status.HTTP_401_UNAUTHORIZED,
        )


class Forbidden(AppException):
    def __init__(self, message="Forbidden"):
        super().__init__(
            error_code="FORBIDDEN",
            message=message,
            status_code=status.HTTP_403_FORBIDDEN,
        )


def custom_exception_handler(exc, context):
    if isinstance(exc, AppException):
        return Response(
            {
                "success": False,
                "error": exc.error_code,
                "message": exc.message,
            },
            status=exc.status_code,
        )
    response = exception_handler(exc, context)
    if response is not None:
        detail = response.data
        if isinstance(detail, dict):
            first_error = list(detail.values())[0]
            if isinstance(first_error, list):
                first_error = first_error[0]
            response.data = {
                "success": False,
                "error": "VALIDATION_ERROR",
                "message": str(first_error),
                "details": detail,
            }
        else:
            response.data = {
                "success": False,
                "error": "SERVER_ERROR",
                "message": str(detail),
            }
    return response
