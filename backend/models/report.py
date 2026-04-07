"""Report model."""
from sqlalchemy import Column, String, Integer, Text, DateTime, JSON
from sqlalchemy.sql import func
import uuid
from database import Base


class Report(Base):
    """Complete vehicle intelligence report."""
    
    __tablename__ = "reports"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    vehicle_number = Column(String(20), nullable=False, index=True)
    status = Column(String(20), default='processing')  # processing, completed, failed
    trust_score = Column(String(2))  # A, B+, B, C, D, F
    trust_score_numeric = Column(Integer)  # 0-100
    rto_data = Column(JSON)
    damage_data = Column(JSON)
    price_data = Column(JSON)
    maintenance_data = Column(JSON)
    negotiation_script = Column(Text)
    photo_urls = Column(Text)  # JSON string for SQLite
    annotated_photo_urls = Column(Text)  # JSON string for SQLite
    processing_started_at = Column(DateTime(timezone=True))
    processing_completed_at = Column(DateTime(timezone=True))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    share_token = Column(String(64), unique=True, index=True)
