from typing import Any, Dict, Optional, List
from rest_framework.response import Response
from rest_framework import status

class APIResponse:
    """Standardized API Response helper for consistent JSON payloads."""

    @staticmethod
    def success(
        data: Any = None,
        message: Optional[str] = None,
        status_code: int = status.HTTP_200_OK,
        meta: Optional[Dict[str, Any]] = None
    ) -> Response:
        payload = {
            "success": True,
            "data": data,
        }
        if message:
            payload["message"] = message
        if meta:
            payload["meta"] = meta
        return Response(payload, status=status_code)

    @staticmethod
    def error(
        message: str,
        code: str = "bad_request",
        status_code: int = status.HTTP_400_BAD_REQUEST,
        details: Any = None
    ) -> Response:
        payload = {
            "success": False,
            "error": {
                "code": code,
                "message": message,
                "details": details
            }
        }
        return Response(payload, status=status_code)

    @staticmethod
    def paginated(
        data: List[Any],
        total: int,
        page: int = 1,
        page_size: int = 20,
        extra_meta: Optional[Dict[str, Any]] = None
    ) -> Response:
        total_pages = (total + page_size - 1) // page_size if page_size > 0 else 1
        meta = {
            "total": total,
            "page": page,
            "page_size": page_size,
            "total_pages": total_pages,
            "has_next": page < total_pages,
            "has_prev": page > 1,
        }
        if extra_meta:
            meta.update(extra_meta)

        return Response({
            "success": True,
            "data": data,
            "meta": meta
        }, status=status.HTTP_200_OK)
