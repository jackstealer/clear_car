"""Test if all imports work."""
import sys

print("Testing imports...")

try:
    print("1. Testing config...")
    from config import settings
    print("   ✓ Config OK")
except Exception as e:
    print(f"   ✗ Config failed: {e}")
    sys.exit(1)

try:
    print("2. Testing database...")
    from database import Base, engine
    print("   ✓ Database OK")
except Exception as e:
    print(f"   ✗ Database failed: {e}")
    sys.exit(1)

try:
    print("3. Testing models...")
    from models import Vehicle, Report, ListingCache, KnownFault
    print("   ✓ Models OK")
except Exception as e:
    print(f"   ✗ Models failed: {e}")
    sys.exit(1)

try:
    print("4. Testing schemas...")
    from schemas import ReportCreate, ReportResponse
    print("   ✓ Schemas OK")
except Exception as e:
    print(f"   ✗ Schemas failed: {e}")
    sys.exit(1)

try:
    print("5. Testing routers...")
    from routers import reports, vehicle, damage, price, negotiate, upload
    print("   ✓ Routers OK")
except Exception as e:
    print(f"   ✗ Routers failed: {e}")
    sys.exit(1)

try:
    print("6. Testing main app...")
    from main import app
    print("   ✓ Main app OK")
except Exception as e:
    print(f"   ✗ Main app failed: {e}")
    sys.exit(1)

print("\n✅ All imports successful!")
print("Backend is ready to run.")
