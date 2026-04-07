"""Vehicle model."""
from sqlalchemy import Column, String, Integer, Boolean, Date, DateTime, JSON
from sqlalchemy.sql import func
import uuid
from database import Base


class Vehicle(Base):
    """Vehicle information from RTO."""
    
    __tablename__ = "vehicles"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    vehicle_number = Column(String(20), unique=True, nullable=False, index=True)
    make = Column(String(50))
    model = Column(String(100))
    year = Column(Integer)
    fuel_type = Column(String(20))
    color = Column(String(30))
    rto_data = Column(JSON)
    owner_count = Column(Integer)
    insurance_expiry = Column(Date)
    hypothecation = Column(Boolean, default=False)
    challan_count = Column(Integer, default=0)
    fitness_upto = Column(Date)
    blacklist_status = Column(Boolean, default=False)
    last_fetched_at = Column(DateTime(timezone=True))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
