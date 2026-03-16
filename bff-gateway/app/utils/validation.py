"""
Request Validation Rules + Pydantic Base Classes

Provides:
  - Custom Pydantic validators
  - Reusable validation patterns
  - Request/Response base models with shared settings
"""

from __future__ import annotations

from datetime import datetime
from typing import Any, Generic, TypeVar

from pydantic import BaseModel, ConfigDict, Field, field_validator

T = TypeVar("T")


class QFruitBaseModel(BaseModel):
    """Base model with shared JSON schema config."""

    model_config = ConfigDict(
        json_schema_extra={
            "examples": {},
        },
        str_strip_whitespace=True,
        validate_default=True,
    )


class PaginatedResponse(BaseModel, Generic[T]):
    """Paginated list response wrapper."""

    items: list[T]
    total: int = Field(..., ge=0)
    page: int = Field(..., ge=1)
    page_size: int = Field(..., ge=1, le=1000)
    has_more: bool

    @property
    def total_pages(self) -> int:
        """Calculate total pages."""
        return (self.total + self.page_size - 1) // self.page_size


class SuccessResponse(BaseModel):
    """Standard success response wrapper."""

    success: bool = True
    data: Any
    timestamp: str = Field(default_factory=lambda: datetime.utcnow().isoformat() + "Z")
    request_id: str | None = None


class ErrorResponse(BaseModel):
    """Standard error response wrapper."""

    success: bool = False
    error: dict[str, Any]  # {code, message, details?}
    timestamp: str = Field(default_factory=lambda: datetime.utcnow().isoformat() + "Z")
    request_id: str | None = None


# ─────────────────────────────────────────────────────────────────────────────
# VALIDATORS
# ─────────────────────────────────────────────────────────────────────────────

class StoreIdValidator:
    """Validate store IDs."""

    @staticmethod
    def validate(v: str) -> str:
        """Store IDs: 3-20 chars, lowercase alphanumeric + hyphens."""
        v = v.lower().strip()
        if not (3 <= len(v) <= 20):
            raise ValueError("storeId must be 3-20 characters")
        if not all(c.isalnum() or c == "-" for c in v):
            raise ValueError("storeId must contain only alphanumeric and hyphens")
        return v


class LocationValidator:
    """Validate location metadata."""

    @staticmethod
    def validate(v: dict[str, Any]) -> dict[str, Any]:
        """Location must have zone + section."""
        required = {"zone", "section"}
        if not all(k in v for k in required):
            raise ValueError(f"Location must contain {required}")
        return v


class DateRangeValidator:
    """Validate date range (start <= end)."""

    @staticmethod
    def validate_range(start: datetime, end: datetime) -> bool:
        """Check start <= end."""
        if start > end:
            raise ValueError("start_date must be before or equal to end_date")
        return True


# ─────────────────────────────────────────────────────────────────────────────
# REQUEST MODELS
# ─────────────────────────────────────────────────────────────────────────────

class VideoUploadRequest(QFruitBaseModel):
    """Video upload metadata (form fields, not file itself)."""

    store_id: str = Field(..., alias="storeId", min_length=3, max_length=20)
    location: dict[str, str] = Field(...)  # {zone, section, coordinates}
    timestamp: datetime | None = None

    @field_validator("store_id")
    @classmethod
    def validate_store_id(cls, v: str) -> str:
        return StoreIdValidator.validate(v)

    @field_validator("location")
    @classmethod
    def validate_location(cls, v: dict[str, str]) -> dict[str, str]:
        return LocationValidator.validate(v)


class AlertActionRequest(QFruitBaseModel):
    """Alert action request (acknowledge, resolve, assign, escalate)."""

    action: str = Field(..., pattern="^(acknowledge|resolve|assign|escalate)$")
    assignee: str | None = None
    notes: str | None = Field(None, max_length=500)


class ReportGenerationRequest(QFruitBaseModel):
    """Generate business report request."""

    report_type: str = Field(..., pattern="^(weekly|monthly|quarterly)$")
    period: str | None = None  # e.g., "2026-Q1"
    include_recommendations: bool = True
    export_format: str = Field("pdf", pattern="^(pdf|excel)$")


class FilterRequest(QFruitBaseModel):
    """Generic filter request for list endpoints."""

    severity: str | None = Field(None, pattern="^(critical|high|medium|low)$")
    status: str | None = Field(None, pattern="^(active|resolved|pending)$")
    category: str | None = None
    store_id: str | None = None
    page: int = Field(1, ge=1)
    page_size: int = Field(25, ge=1, le=1000)


# ─────────────────────────────────────────────────────────────────────────────
# RESPONSE MODELS
# ─────────────────────────────────────────────────────────────────────────────

class VideoUploadResponse(QFruitBaseModel):
    """Successful video upload response."""

    video_id: str
    processed_at: datetime
    detections_summary: dict[str, Any] | None = None
    next_review: datetime | None = None


class AlertActionResponse(QFruitBaseModel):
    """Alert action result."""

    success: bool
    alert_id: str
    action: str
    timestamp: datetime
    message: str | None = None


class ReportGenerationResponse(QFruitBaseModel):
    """Report generation initiated response."""

    report_id: str
    status: str = "generating"  # generating, completed, failed
    download_url: str | None = None
    estimated_completion_sec: int | None = 60


# ─────────────────────────────────────────────────────────────────────────────
# DISPLAY MODELS (API responses)
# ─────────────────────────────────────────────────────────────────────────────

class KPIResponse(QFruitBaseModel):
    """KPI value with trend indicator."""

    value: float
    trend: str = Field(..., pattern="^(up|down|stable)$")
    trend_value: float | None = None
    period: str = "24h"


class StoreResponse(QFruitBaseModel):
    """Minimal store info for list endpoints."""

    store_id: str
    name: str
    region: str
    status: str = Field(..., pattern="^(critical|warning|good|excellent)$")
    quality_score: float = Field(..., ge=0, le=100)
    manager: dict[str, str] | None = None


class AlertResponse(QFruitBaseModel):
    """Alert summary for list endpoints."""

    alert_id: str
    severity: str
    title: str
    store_id: str
    store_name: str
    detected_at: datetime
    status: str
    assignee: str | None = None
