"""Test basic imports one by one."""
import sys

print("Testing basic Python imports...")

# Test 1: Standard library
try:
    import os
    import sys
    from pathlib import Path
    print("✓ Standard library OK")
except Exception as e:
    print(f"✗ Standard library failed: {e}")
    sys.exit(1)

# Test 2: Pydantic
try:
    from pydantic import BaseModel
    print("✓ Pydantic OK")
except Exception as e:
    print(f"✗ Pydantic failed: {e}")
    print("  Run: pip install pydantic")
    sys.exit(1)

# Test 3: Pydantic Settings
try:
    from pydantic_settings import BaseSettings
    print("✓ Pydantic Settings OK")
except Exception as e:
    print(f"✗ Pydantic Settings failed: {e}")
    print("  Run: pip install pydantic-settings")
    sys.exit(1)

# Test 4: FastAPI
try:
    from fastapi import FastAPI
    print("✓ FastAPI OK")
except Exception as e:
    print(f"✗ FastAPI failed: {e}")
    print("  Run: pip install fastapi")
    sys.exit(1)

# Test 5: SQLAlchemy
try:
    from sqlalchemy import create_engine
    print("✓ SQLAlchemy OK")
except Exception as e:
    print(f"✗ SQLAlchemy failed: {e}")
    print("  Run: pip install sqlalchemy")
    sys.exit(1)

print("\n✅ All basic imports successful!")
print("Now try: python test_imports.py")
