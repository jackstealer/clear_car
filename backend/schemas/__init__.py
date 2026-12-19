"""Pydantic schemas for request/response validation."""
from .report import ReportCreate, VehicleNumber
from .common import SuccessResponse

__all__ = ["ReportCreate", "VehicleNumber", "SuccessResponse"]
