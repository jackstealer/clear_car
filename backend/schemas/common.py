"""Common schemas."""
from pydantic import BaseModel
from typing import Any, Optional


class SuccessResponse(BaseModel):
    """Standard success response envelope."""
    success: bool = True
    data: Any
    error: Optional[str] = None


class ErrorResponse(BaseModel):
    """Standard error response envelope."""
    success: bool = False
    data: Optional[Any] = None
    error: str
