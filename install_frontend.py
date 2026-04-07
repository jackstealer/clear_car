"""Install frontend dependencies."""
import subprocess
import sys
import os

os.chdir('frontend')

print("🔧 Installing ClearCar Frontend Dependencies...")
print("This may take a few minutes...\n")

try:
    # Install npm packages
    print("Installing npm packages...")
    subprocess.run(["npm", "install"], check=True, shell=True)
    
    print("\n✅ Frontend dependencies installed successfully!")
    print("\nNext steps:")
    print("1. Make sure backend is running on port 8000")
    print("2. Run: python ../run_frontend.py")
    print("3. Visit: http://localhost:3000")
    
except subprocess.CalledProcessError as e:
    print(f"\n❌ Installation failed: {e}")
    print("\nTroubleshooting:")
    print("- Make sure Node.js and npm are installed")
    print("- Try: npm cache clean --force")
    print("- Try: rm -rf node_modules package-lock.json && npm install")
    sys.exit(1)
except Exception as e:
    print(f"\n❌ Unexpected error: {e}")
    sys.exit(1)
