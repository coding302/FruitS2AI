"""
Custom Exceptions with structured error responses.

All exceptions inherit from QFruitException and include:
  - status_code: HTTP status code
  - error_code: Machine-readable error identifier
  - detail: User-facing error message
  - context: Additional debugging info (dev only)
"""

from __future__ import annotations

from typing import Any, TypedDict


class ErrorResponse(TypedDict):
    """Standard error response structure."""
    success: bool
    error: ErrorDetail
    timestamp: str


class _ErrorDetailOptional(TypedDict, total=False):
    details: dict[str, Any]


class ErrorDetail(_ErrorDetailOptional):
    """Error detail structure. code and message required; details optional."""
    code: str
    message: str


class QFruitException(Exception):
    """Base exception for all QFruit-specific errors."""

    def __init__(
        self,
        status_code: int = 500,
        error_code: str = "INTERNAL_ERROR",
        detail: str = "An internal error occurred",
        context: dict[str, Any] | None = None,
    ):
        self.status_code = status_code
        self.error_code = error_code
        self.detail = detail
        self.context = context or {}
        super().__init__(detail)

    def to_dict(self) -> dict[str, Any]:
        """Convert to JSON-serializable dict."""
        return {
            "code": self.error_code,
            "message": self.detail,
            "details": self.context if self.context else None,
        }


# ── Input Validation Errors ────────────────────────────────────────────────

class ValidationError(QFruitException):
    """Input validation failed."""

    def __init__(
        self,
        field: str,
        detail: str,
        context: dict[str, Any] | None = None,
    ):
        super().__init__(
            status_code=422,
            error_code="VALIDATION_ERROR",
            detail=f"Validation error on field '{field}': {detail}",
            context={"field": field, **(context or {})},
        )


# ── Video Processing Errors ────────────────────────────────────────────────

class VideoProcessingError(QFruitException):
    """Video upload or processing failed."""

    def __init__(
        self,
        detail: str,
        context: dict[str, Any] | None = None,
    ):
        super().__init__(
            status_code=422,
            error_code="VIDEO_PROCESSING_ERROR",
            detail=f"Video processing failed: {detail}",
            context=context or {},
        )


# ── Database Errors ────────────────────────────────────────────────────────

class CosmosQueryError(QFruitException):
    """Cosmos DB query failed."""

    def __init__(
        self,
        detail: str,
        container: str | None = None,
        context: dict[str, Any] | None = None,
    ):
        ctx = {"container": container} if container else {}
        ctx.update(context or {})
        super().__init__(
            status_code=503,
            error_code="COSMOS_QUERY_ERROR",
            detail=f"Database query failed: {detail}",
            context=ctx,
        )


# ── AI Service Errors ──────────────────────────────────────────────────────

class AIServiceError(QFruitException):
    """Azure Vision or OpenAI API failed."""

    def __init__(
        self,
        service: str,  # "vision", "openai", "aisearch"
        detail: str,
        context: dict[str, Any] | None = None,
    ):
        super().__init__(
            status_code=503,
            error_code=f"{service.upper()}_SERVICE_ERROR",
            detail=f"{service} service failed: {detail}",
            context={"service": service, **(context or {})},
        )


# ── Authentication / Authorization ────────────────────────────────────────

class AuthError(QFruitException):
    """Authentication or authorization failed."""

    def __init__(
        self,
        detail: str,
        context: dict[str, Any] | None = None,
    ):
        super().__init__(
            status_code=401,
            error_code="AUTH_ERROR",
            detail=f"Authentication failed: {detail}",
            context=context or {},
        )


class PermissionError(QFruitException):
    """User lacks required permissions."""

    def __init__(
        self,
        detail: str,
        required_role: str | None = None,
        context: dict[str, Any] | None = None,
    ):
        ctx = {"required_role": required_role} if required_role else {}
        ctx.update(context or {})
        super().__init__(
            status_code=403,
            error_code="PERMISSION_DENIED",
            detail=f"Permission denied: {detail}",
            context=ctx,
        )


# ── Not Found Errors ───────────────────────────────────────────────────────

class ResourceNotFoundError(QFruitException):
    """Requested resource does not exist."""

    def __init__(
        self,
        resource_type: str,
        resource_id: str,
        context: dict[str, Any] | None = None,
    ):
        super().__init__(
            status_code=404,
            error_code="RESOURCE_NOT_FOUND",
            detail=f"{resource_type} with ID '{resource_id}' not found",
            context={"resource_type": resource_type, "resource_id": resource_id, **(context or {})},
        )


# ── Rate Limiting ──────────────────────────────────────────────────────────

class RateLimitError(QFruitException):
    """User exceeded rate limit."""

    def __init__(
        self,
        detail: str,
        retry_after_sec: int | None = None,
        context: dict[str, Any] | None = None,
    ):
        ctx = {"retry_after_sec": retry_after_sec} if retry_after_sec else {}
        ctx.update(context or {})
        super().__init__(
            status_code=429,
            error_code="RATE_LIMIT_EXCEEDED",
            detail=f"Rate limit exceeded: {detail}",
            context=ctx,
        )


# ── Timeout Errors ────────────────────────────────────────────────────────

class TimeoutError(QFruitException):
    """Operation timed out."""

    def __init__(
        self,
        operation: str,
        timeout_sec: int,
        context: dict[str, Any] | None = None,
    ):
        super().__init__(
            status_code=504,
            error_code="OPERATION_TIMEOUT",
            detail=f"Operation '{operation}' exceeded {timeout_sec}s timeout",
            context={"operation": operation, "timeout_sec": timeout_sec, **(context or {})},
        )
