"""Install all ClearCar dependencies."""
import subprocess
import sys

print("=" * 60)
print("ClearCar Complete Installation")
print("=" * 60)

print("\n📦 Step 1: Installing Backend Dependencies...")
try:
    subprocess.run([sys.executable, "install_backend.py"], check=True)
except:
    print("❌ Backend installation failed")
    sys.exit(1)

print("\n📦 Step 2: Installing Frontend Dependencies...")
try:
    subprocess.run([sys.executable, "install_frontend.py"], check=True)
except:
    print("❌ Frontend installation failed")
    sys.exit(1)

print("\n" + "=" * 60)
print("✅ Installation Complete!")
print("=" * 60)

print("\n🚀 To start ClearCar:")
print("\n1. Start PostgreSQL and Redis")
print("   Check with: python check_status.py")
print("\n2. Initialize database:")
print("   cd backend")
print("   python init_db.py")
print("\n3. Start backend (Terminal 1):")
print("   python run_backend.py")
print("\n4. Start frontend (Terminal 2):")
print("   python run_frontend.py")
print("\n5. Visit: http://localhost:3000")
print("\n" + "=" * 60)
