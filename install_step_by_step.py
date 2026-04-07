"""Step-by-step installation with error checking."""
import subprocess
import sys
import os

def run_command(cmd, description):
    """Run a command and check for errors."""
    print(f"\n{'='*60}")
    print(f"Step: {description}")
    print(f"{'='*60}")
    try:
        result = subprocess.run(cmd, check=True, capture_output=True, text=True, shell=True)
        print(result.stdout)
        print(f"✓ {description} - SUCCESS")
        return True
    except subprocess.CalledProcessError as e:
        print(f"✗ {description} - FAILED")
        print(f"Error: {e.stderr}")
        return False

print("ClearCar Step-by-Step Installation")
print("="*60)

# Step 1: Check Python
print("\nStep 1: Checking Python...")
try:
    import sys
    print(f"✓ Python {sys.version}")
except:
    print("✗ Python not found")
    sys.exit(1)

# Step 2: Upgrade pip
if not run_command(
    f"{sys.executable} -m pip install --upgrade pip",
    "Upgrading pip"
):
    print("Warning: pip upgrade failed, continuing...")

# Step 3: Install minimal backend requirements
os.chdir('backend')
if not run_command(
    f"{sys.executable} -m pip install -r requirements-minimal.txt",
    "Installing minimal backend requirements"
):
    print("\n❌ Failed to install minimal requirements")
    print("Try manually:")
    print(f"  {sys.executable} -m pip install fastapi uvicorn pydantic pydantic-settings sqlalchemy python-dotenv")
    sys.exit(1)

# Step 4: Test basic imports
if not run_command(
    f"{sys.executable} test_basic.py",
    "Testing basic imports"
):
    print("\n❌ Basic imports failed")
    sys.exit(1)

# Step 5: Install full requirements
print("\nStep 5: Installing full backend requirements...")
print("This may take several minutes...")
if not run_command(
    f"{sys.executable} -m pip install -r requirements.txt",
    "Installing full backend requirements"
):
    print("\n⚠️  Full installation had issues")
    print("But minimal requirements are installed.")
    print("You can try running the backend with limited features.")

# Step 6: Test all imports
if not run_command(
    f"{sys.executable} test_imports.py",
    "Testing all imports"
):
    print("\n⚠️  Some imports failed")
    print("But core functionality should work.")

os.chdir('..')

# Step 7: Frontend
print("\nStep 7: Installing frontend dependencies...")
os.chdir('frontend')
if not run_command(
    "npm install",
    "Installing frontend dependencies"
):
    print("\n⚠️  Frontend installation had issues")
    print("Check if Node.js and npm are installed:")
    print("  node --version")
    print("  npm --version")

os.chdir('..')

print("\n" + "="*60)
print("Installation Complete!")
print("="*60)
print("\nNext steps:")
print("1. Start PostgreSQL and Redis")
print("2. cd backend && python init_db.py")
print("3. python run_backend.py")
print("4. python run_frontend.py")
