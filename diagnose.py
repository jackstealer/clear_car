"""Diagnose all issues with the ClearCar installation."""
import sys
import os
import subprocess

def check_python_version():
    """Check Python version."""
    print("\n1. Python Version:")
    print(f"   {sys.version}")
    major, minor = sys.version_info[:2]
    if major >= 3 and minor >= 11:
        print("   ✓ Python version OK (3.11+)")
        return True
    else:
        print(f"   ✗ Python {major}.{minor} is too old. Need 3.11+")
        return False

def check_pip():
    """Check if pip is available."""
    print("\n2. Pip:")
    try:
        result = subprocess.run([sys.executable, "-m", "pip", "--version"], 
                              capture_output=True, text=True)
        print(f"   {result.stdout.strip()}")
        print("   ✓ Pip is available")
        return True
    except:
        print("   ✗ Pip not found")
        return False

def check_node():
    """Check Node.js."""
    print("\n3. Node.js:")
    try:
        result = subprocess.run(["node", "--version"], 
                              capture_output=True, text=True, shell=True)
        print(f"   {result.stdout.strip()}")
        print("   ✓ Node.js is installed")
        return True
    except:
        print("   ✗ Node.js not found")
        print("   Install from: https://nodejs.org/")
        return False

def check_npm():
    """Check npm."""
    print("\n4. npm:")
    try:
        result = subprocess.run(["npm", "--version"], 
                              capture_output=True, text=True, shell=True)
        print(f"   {result.stdout.strip()}")
        print("   ✓ npm is installed")
        return True
    except:
        print("   ✗ npm not found")
        return False

def check_backend_files():
    """Check if backend files exist."""
    print("\n5. Backend Files:")
    files = [
        'backend/main.py',
        'backend/config.py',
        'backend/database.py',
        'backend/requirements.txt',
        'backend/.env'
    ]
    all_exist = True
    for file in files:
        if os.path.exists(file):
            print(f"   ✓ {file}")
        else:
            print(f"   ✗ {file} MISSING")
            all_exist = False
    return all_exist

def check_frontend_files():
    """Check if frontend files exist."""
    print("\n6. Frontend Files:")
    files = [
        'frontend/package.json',
        'frontend/next.config.js',
        'frontend/tailwind.config.ts',
        'frontend/.env.local'
    ]
    all_exist = True
    for file in files:
        if os.path.exists(file):
            print(f"   ✓ {file}")
        else:
            print(f"   ✗ {file} MISSING")
            all_exist = False
    return all_exist

def check_backend_packages():
    """Check if backend packages are installed."""
    print("\n7. Backend Packages:")
    packages = ['fastapi', 'uvicorn', 'pydantic', 'pydantic_settings', 'sqlalchemy']
    all_installed = True
    for package in packages:
        try:
            __import__(package)
            print(f"   ✓ {package}")
        except ImportError:
            print(f"   ✗ {package} NOT INSTALLED")
            all_installed = False
    return all_installed

def check_services():
    """Check if PostgreSQL and Redis are running."""
    print("\n8. Services:")
    import socket
    
    # Check PostgreSQL
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(2)
        result = sock.connect_ex(('localhost', 5432))
        sock.close()
        if result == 0:
            print("   ✓ PostgreSQL is running (port 5432)")
        else:
            print("   ✗ PostgreSQL is NOT running (port 5432)")
    except:
        print("   ✗ PostgreSQL check failed")
    
    # Check Redis
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(2)
        result = sock.connect_ex(('localhost', 6379))
        sock.close()
        if result == 0:
            print("   ✓ Redis is running (port 6379)")
        else:
            print("   ✗ Redis is NOT running (port 6379)")
    except:
        print("   ✗ Redis check failed")

print("="*60)
print("ClearCar Installation Diagnosis")
print("="*60)

check_python_version()
check_pip()
check_node()
check_npm()
check_backend_files()
check_frontend_files()
check_backend_packages()
check_services()

print("\n" + "="*60)
print("Diagnosis Complete")
print("="*60)

print("\nRecommended Actions:")
print("\n1. If backend packages are missing:")
print("   python install_step_by_step.py")
print("\n2. If services are not running:")
print("   Start PostgreSQL and Redis")
print("\n3. If files are missing:")
print("   Check if you're in the clearcar directory")
print("\n4. After fixing issues:")
print("   python run_backend.py")
print("   python run_frontend.py")
