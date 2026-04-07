"""Known faults model for car models."""
from sqlalchemy import Column, String, Integer, Text
import uuid
from database import Base


class KnownFault(Base):
    """Known issues for specific car models."""
    
    __tablename__ = "known_faults"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    make = Column(String(50), index=True)
    model = Column(String(100), index=True)
    year_from = Column(Integer, index=True)
    year_to = Column(Integer, index=True)
    fault_description = Column(Text)
    avg_fix_cost_inr = Column(Integer)
    severity = Column(String(10))  # minor / moderate / severe
    source_url = Column(Text)
