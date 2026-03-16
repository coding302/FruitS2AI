"""
Structured Logging Utility

Provides consistent JSON-structured logs with context.

Usage:
    from app.utils.logging import structured_log
    import logging

    logger = logging.getLogger(__name__)
    structured_log(
        logger,
        level="info",
        event="user_login",
        details={"user_id": "uid-123", "store_id": "rabat-cv"},
    )
"""

from __future__ import annotations

import json
import logging
from datetime import datetime
from typing import Any, Literal


def structured_log(
    logger: logging.Logger,
    level: Literal["debug", "info", "warning", "error", "critical"] = "info",
    event: str = "",
    details: dict[str, Any] | None = None,
    user_id: str | None = None,
    store_id: str | None = None,
    request_id: str | None = None,
) -> None:
    """
    Log structured event with JSON serialization.

    Args:
        logger: Python logger instance
        level: Log level
        event: Event name (e.g., "cosmos_query_success")
        details: Event-specific details dict
        user_id: (Optional) User ID for tracing
        store_id: (Optional) Store ID for context
        request_id: (Optional) Request ID for correlation

    Example:
        structured_log(
            logger,
            level="info",
            event="video_upload_completed",
            details={
                "video_id": "vid-123",
                "file_size_mb": 125.5,
                "processing_time_sec": 42.3,
            },
            user_id="usr-456",
            store_id="rabat-cv",
            request_id="req-789",
        )
    """
    log_entry = {
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "event": event,
        "level": level.upper(),
        "details": details or {},
    }

    # Add optional context fields
    if user_id:
        log_entry["user_id"] = user_id
    if store_id:
        log_entry["store_id"] = store_id
    if request_id:
        log_entry["request_id"] = request_id

    # Get log method
    log_method = getattr(logger, level, logger.info)

    # Log as JSON string
    log_method(json.dumps(log_entry, default=str))


def get_logger(name: str) -> logging.Logger:
    """Initialize logger with JSON formatter."""
    logger = logging.getLogger(name)
    
    # Only add handler if not already configured
    if not logger.handlers:
        handler = logging.StreamHandler()
        handler.setFormatter(logging.Formatter("%(message)s"))
        logger.addHandler(handler)
        logger.setLevel(logging.INFO)
    
    return logger
