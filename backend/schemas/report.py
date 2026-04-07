"""Report schemas."""
from pydantic import BaseModel, Field, UUID4
from typing import Optional, List, Dict, Any
from datetime import datetime


class ReportCreate(BaseModel):
    """Request to create a new report."""
    vehicle_number: str = Field(..., pattern=r'^[A-Z]{2}[0-9]{2}[A-Z]{1,2}[0-9]{4}$')
    listing_url: Optional[str] = None
    photo_urls: Optional[List[str]] = None


class ReportStatus(BaseModel):
    """Report processing status."""
    report_id: UUID4
    status: str  # processing, completed, failed
    progress: int = 0  # 0-100
    current_step: Optional[str] = None


class TrustScore(BaseModel):
    """Trust score breakdown."""
    grade: str  # A, B+, B, C, D, F
    numeric_score: int  # 0-100
    rto_score: int
    price_score: int
    damage_score: int
    maintenance_score: int


class DamageItem(BaseModel):
    """Single damage detection."""
    class_name: str
    confidence: float
    bbox: List[float]  # [x1, y1, x2, y2]
    severity: str  # minor, moderate, severe
    repair_cost_min: int
    repair_cost_max: int


class DamageAnalysis(BaseModel):
    """Complete damage analysis."""
    overall_damage_score: int  # 0-100
    total_repair_estimate_min: int
    total_repair_estimate_max: int
    detections_per_photo: List[List[DamageItem]]
    annotated_photo_urls: List[str]


class PriceCheck(BaseModel):
    """Price analysis."""
    fair_price_inr: int
    asking_price_inr: Optional[int] = None
    asking_vs_market_pct: Optional[float] = None
    market_percentile: int
    similar_listings: List[Dict[str, Any]]
    price_trend_6m: List[Dict[str, Any]]
    verdict: str  # overpriced, fair, underpriced


class MaintenanceCost(BaseModel):
    """3-year maintenance prediction."""
    yr1_cost: int
    yr2_cost: int
    yr3_cost: int
    total_3yr_cost: int
    known_faults: List[Dict[str, Any]]


class NegotiationScript(BaseModel):
    """AI-generated negotiation script."""
    whatsapp_message: str
    negotiation_points: List[str]
    offer_price: int
    max_price: int
    potential_savings: int


class ReportResponse(BaseModel):
    """Complete report response."""
    report_id: UUID4
    vehicle_number: str
    status: str
    trust_score: Optional[TrustScore] = None
    rto_data: Optional[Dict[str, Any]] = None
    damage_data: Optional[DamageAnalysis] = None
    price_data: Optional[PriceCheck] = None
    maintenance_data: Optional[MaintenanceCost] = None
    negotiation_script: Optional[NegotiationScript] = None
    processing_started_at: Optional[datetime] = None
    processing_completed_at: Optional[datetime] = None
    created_at: datetime
    share_token: Optional[str] = None
    
    class Config:
        from_attributes = True
