"""Vehicle schemas."""
from pydantic import BaseModel, Field
from typing import Optional
from datetime import date, datetime


class VehicleBase(BaseModel):
    """Base vehicle information."""
    vehicle_number: str = Field(..., pattern=r'^[A-Z]{2}[0-9]{2}[A-Z]{1,2}[0-9]{4}$')
    make: Optional[str] = None
    model: Optional[str] = None
    year: Optional[int] = None
    fuel_type: Optional[str] = None
    color: Optional[str] = None


class VehicleHistory(BaseModel):
    """Complete vehicle history from RTO."""
    vehicle_number: str
    make: str
    model: str
    year: int
    fuel_type: str
    color: Optional[str] = None
    owner_count: int
    registration_date: date
    insurance_expiry: date
    hypothecation: bool
    challan_count: int
    challan_amount: int = 0
    blacklist_status: bool
    fitness_upto: date
    vehicle_class: str
    rto_location: str
    last_fetched_at: datetime
    
    class Config:
        from_attributes = True
