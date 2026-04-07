"""Run frontend server."""
import subprocess
import os

# Change to frontend directory
os.chdir('frontend')

print("🚀 Starting ClearCar Frontend...")
print("   Visit: http://localhost:3000\n")

# Run npm dev
try:
    subprocess.run(["npm", "run", "dev"])
except KeyboardInterrupt:
    print("\n\n✓ Frontend stopped")
