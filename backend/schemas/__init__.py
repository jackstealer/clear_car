"""Pydantic schemas for request/response validation."""
from .vehicle import VehicleHistory, VehicleBase
from .report import (
    ReportCreate,
    ReportResponse,
    ReportStatus,
    TrustScore,
    DamageItem,
    DamageAnalysis,
    PriceCheck,
    MaintenanceCost,
    NegotiationScript
)
from .common import SuccessResponse, ErrorResponse

__all__ = [
    "VehicleHistory",
    "VehicleBase",
    "ReportCreate",
    "ReportResponse",
    "ReportStatus",
    "TrustScore",
    "DamageItem",
    "DamageAnalysis",
    "PriceCheck",
    "MaintenanceCost",
    "NegotiationScript",
    "SuccessResponse",
    "ErrorResponse"
]
