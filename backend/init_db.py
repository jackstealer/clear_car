"""Initialize database tables."""
from database import Base, engine
from models import Vehicle, Report, ListingCache, KnownFault

print("Creating database tables...")
Base.metadata.create_all(bind=engine)
print("✓ Database tables created successfully!")
