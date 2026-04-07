"""Install backend dependencies."""
import subprocess
import sys
import os

os.chdir('backend')

print("🔧 Installing ClearCar Backend Dependencies...")
print("This may take a few minutes...\n")

try:
    # Upgrade pip first
    print("Upgrading pip...")
    subprocess.run([sys.executable, "-m", "pip", "install", "--upgrade", "pip"], check=True)
    
    # Install requirements
    print("\nInstalling requirements...")
    subprocess.run([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"], check=True)
    
    print("\n✅ Backend dependencies installed successfully!")
    print("\nNext steps:")
    print("1. Make sure PostgreSQL and Redis are running")
    print("2. Run: python test_imports.py")
    print("3. Run: python init_db.py")
    print("4. Run: python ../run_backend.py")
    
except subprocess.CalledProcessError as e:
    print(f"\n❌ Installation failed: {e}")
    sys.exit(1)
except Exception as e:
    print(f"\n❌ Unexpected error: {e}")
    sys.exit(1)
