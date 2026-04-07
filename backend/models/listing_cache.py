"""Listing cache model for scraped car listings."""
from sqlalchemy import Column, String, Integer, Text, DateTime
from sqlalchemy.sql import func
import uuid
from database import Base


class ListingCache(Base):
    """Cached car listings from various platforms."""
    
    __tablename__ = "listings_cache"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    make = Column(String(50), index=True)
    model = Column(String(100), index=True)
    year = Column(Integer, index=True)
    mileage = Column(Integer)
    fuel_type = Column(String(20), index=True)
    transmission = Column(String(20))
    city = Column(String(50), index=True)
    asking_price = Column(Integer, index=True)
    seller_type = Column(String(20))  # dealer / individual
    platform = Column(String(20))  # cars24 / olx / cardekho
    listing_url = Column(Text)
    scraped_at = Column(DateTime(timezone=True), server_default=func.now())
