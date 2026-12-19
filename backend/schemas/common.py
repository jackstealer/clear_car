"""Common schemas."""
from pydantic import BaseModel
from typing import Any, Optional


class SuccessResponse(BaseModel):
    """Standard success response envelope."""
    success: bool = True
    data: Any
    error: Optional[str] = None
