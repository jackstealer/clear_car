"""Run backend server without Docker."""
import subprocess
import sys
import os

# Change to backend directory
os.chdir('backend')

print("🚀 Starting ClearCar Backend...")
print("\n⚠️  Make sure PostgreSQL and Redis are running!")
print("   PostgreSQL: localhost:5432")
print("   Redis: localhost:6379\n")

# Run uvicorn
try:
    subprocess.run([
        sys.executable, "-m", "uvicorn",
        "main:app",
        "--reload",
        "--host", "0.0.0.0",
        "--port", "8000"
    ])
except KeyboardInterrupt:
    print("\n\n✓ Backend stopped")
