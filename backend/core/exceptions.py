import logging
from django.conf import settings
from rest_framework.views import exception_handler
from rest_framework.response import Response
from rest_framework import status
from rest_framework.exceptions import APIException, AuthenticationFailed, NotAuthenticated, PermissionDenied, ValidationError

logger = logging.getLogger(__name__)

class ResourceNotFoundError(APIException):
    status_code = status.HTTP_404_NOT_FOUND
    default_detail = "Requested resource was not found."
    default_code = "not_found"

class AgentExecutionError(APIException):
    status_code = status.HTTP_500_INTERNAL_SERVER_ERROR
    default_detail = "An error occurred while executing the AI agent workflow."
    default_code = "agent_error"

class PromptInjectionDetectedError(APIException):
    status_code = status.HTTP_400_BAD_REQUEST
    default_detail = "Suspicious instructions detected in document. Content treated as unsafe data."
    default_code = "security_violation"

def custom_exception_handler(exc, context):
    """
    Standardizes all API exceptions into a clean, predictable JSON schema:
    {
        "success": false,
        "error": {
            "code": "error_code",
            "message": "Human readable error description",
            "details": {...}
        }
    }
    """
    response = exception_handler(exc, context)

    if response is not None:
        error_code = getattr(exc, 'default_code', 'api_error')
        if hasattr(exc, 'get_codes'):
            codes = exc.get_codes()
            if isinstance(codes, str):
                error_code = codes
            elif isinstance(codes, dict):
                error_code = "validation_error"

        message = str(exc)
        if isinstance(exc.detail, dict):
            message = "Validation failed for one or more fields."
            details = exc.detail
        elif isinstance(exc.detail, list):
            message = "Validation failed."
            details = exc.detail
        else:
            details = getattr(exc, 'detail', str(exc))

        response.data = {
            "success": False,
            "error": {
                "code": error_code,
                "message": message,
                "details": details
            }
        }
    else:
        logger.error(f"Unhandled server exception: {exc}", exc_info=True)
        response = Response(
            {
                "success": False,
                "error": {
                    "code": "internal_server_error",
                    "message": "An unexpected internal error occurred. Please try again.",
                    "details": str(exc) if getattr(settings, "DEBUG", False) else None
                }
            },
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )

    return response
