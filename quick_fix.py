"""Quick fix for common ClearCar issues."""
import subprocess
import sys
import os

print("ClearCar Quick Fix")
print("="*60)

# Fix 1: Install minimal Python packages
print("\n1. Installing minimal Python packages...")
try:
    subprocess.run([
        sys.executable, "-m", "pip", "install",
        "fastapi", "uvicorn[standard]", "pydantic", "pydantic-settings",
        "sqlalchemy", "python-dotenv", "psycopg2-binary", "redis"
    ], check=True)
    print("✓ Minimal packages installed")
except:
    print("✗ Failed to install packages")
    print("Try manually:")
    print(f"  {sys.executable} -m pip install fastapi uvicorn pydantic pydantic-settings sqlalchemy python-dotenv")

# Fix 2: Create missing directories
print("\n2. Creating missing directories...")
dirs = [
    'backend/uploads',
    'backend/ml/damage_model',
    'backend/data',
    'backend/tests'
]
for dir_path in dirs:
    os.makedirs(dir_path, exist_ok=True)
    print(f"✓ {dir_path}")

# Fix 3: Check .env file
print("\n3. Checking .env file...")
if not os.path.exists('backend/.env'):
    print("✗ backend/.env missing")
    print("Creating default .env...")
    with open('backend/.env', 'w') as f:
        f.write("""DATABASE_URL=postgresql://clearcar:clearcar123@localhost:5432/clearcar
REDIS_URL=redis://localhost:6379/0
OPENAI_API_KEY=sk-test-key
INVINCIBLE_OCEAN_CLIENT_ID=test
INVINCIBLE_OCEAN_SECRET_KEY=test
CELERY_BROKER_URL=redis://localhost:6379/0
CELERY_RESULT_BACKEND=redis://localhost:6379/0
MAX_PHOTOS_PER_REPORT=6
REPORT_CACHE_TTL_SECONDS=604800
USE_MOCK_RTO=true
USE_MOCK_DAMAGE=false
PRICE_MODEL_PATH=./ml/price_model.json
DAMAGE_MODEL_PATH=./ml/damage_model/best.pt
SECRET_KEY=dev-secret-key
CORS_ORIGINS=http://localhost:3000
MAX_FILE_SIZE_MB=10
UPLOAD_DIR=./uploads
""")
    print("✓ Created backend/.env")
else:
    print("✓ backend/.env exists")

# Fix 4: Check frontend .env
print("\n4. Checking frontend .env...")
if not os.path.exists('frontend/.env.local'):
    print("✗ frontend/.env.local missing")
    print("Creating default .env.local...")
    with open('frontend/.env.local', 'w') as f:
        f.write("NEXT_PUBLIC_API_URL=http://localhost:8000\n")
    print("✓ Created frontend/.env.local")
else:
    print("✓ frontend/.env.local exists")

print("\n" + "="*60)
print("Quick Fix Complete!")
print("="*60)

print("\nNext steps:")
print("1. Run: python diagnose.py")
print("2. If all checks pass:")
print("   cd backend && python init_db.py")
print("   python ../run_backend.py")
