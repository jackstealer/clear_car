#!/usr/bin/env python3
"""Check if ClearCar servers are running."""
import requests
import sys

def check_backend():
    """Check if backend is running."""
    try:
        response = requests.get("http://localhost:8000/health", timeout=2)
        if response.status_code == 200:
            print("✅ Backend: Running on http://localhost:8000")
            return True
        else:
            print(f"❌ Backend: Returned status {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print("❌ Backend: Not running on http://localhost:8000")
        return False
    except Exception as e:
        print(f"❌ Backend: Error - {e}")
        return False

def check_frontend():
    """Check if frontend is running."""
    try:
        response = requests.get("http://localhost:3000", timeout=2)
        if response.status_code == 200:
            print("✅ Frontend: Running on http://localhost:3000")
            return True
        else:
            print(f"⚠️  Frontend: Returned status {response.status_code}")
            return True  # Still consider it running
    except requests.exceptions.ConnectionError:
        print("❌ Frontend: Not running on http://localhost:3000")
        return False
    except Exception as e:
        print(f"❌ Frontend: Error - {e}")
        return False

def main():
    """Main function."""
    print("🔍 Checking ClearCar Servers...\n")
    
    backend_ok = check_backend()
    frontend_ok = check_frontend()
    
    print("\n" + "="*50)
    if backend_ok and frontend_ok:
        print("✅ All servers are running!")
        print("\n🌐 Open http://localhost:3000 in your browser")
        print("📚 API Docs: http://localhost:8000/docs")
        sys.exit(0)
    else:
        print("❌ Some servers are not running")
        print("\n💡 To start servers:")
        print("   Backend:  python run_backend.py")
        print("   Frontend: cd frontend && npm run dev")
        sys.exit(1)

if __name__ == "__main__":
    main()
