"""Check if all dependencies are ready."""
import sys
import subprocess

def check_command(cmd, name):
    """Check if a command exists."""
    try:
        subprocess.run([cmd, "--version"], capture_output=True, check=True)
        print(f"✓ {name} is installed")
        return True
    except:
        print(f"✗ {name} is NOT installed")
        return False

def check_service(host, port, name):
    """Check if a service is running."""
    import socket
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(2)
        result = sock.connect_ex((host, port))
        sock.close()
        if result == 0:
            print(f"✓ {name} is running on {host}:{port}")
            return True
        else:
            print(f"✗ {name} is NOT running on {host}:{port}")
            return False
    except:
        print(f"✗ {name} check failed")
        return False

print("=" * 60)
print("ClearCar System Status Check")
print("=" * 60)

print("\n📦 Required Software:")
python_ok = check_command("python", "Python")
node_ok = check_command("node", "Node.js")
npm_ok = check_command("npm", "npm")

print("\n🔌 Required Services:")
postgres_ok = check_service("localhost", 5432, "PostgreSQL")
redis_ok = check_service("localhost", 6379, "Redis")

print("\n" + "=" * 60)

if not all([python_ok, node_ok, npm_ok]):
    print("\n⚠️  Missing required software. Please install:")
    if not python_ok:
        print("   - Python 3.11+")
    if not node_ok:
        print("   - Node.js 18+")
    if not npm_ok:
        print("   - npm")
    sys.exit(1)

if not all([postgres_ok, redis_ok]):
    print("\n⚠️  Required services are not running.")
    print("\nTo start services:")
    print("   Option 1: Use Docker")
    print("     docker run -d --name clearcar-postgres -e POSTGRES_USER=clearcar -e POSTGRES_PASSWORD=clearcar123 -e POSTGRES_DB=clearcar -p 5432:5432 postgres:15")
    print("     docker run -d --name clearcar-redis -p 6379:6379 redis:7-alpine")
    print("\n   Option 2: Install locally")
    print("     - Install PostgreSQL 15+")
    print("     - Install Redis 7+")
    sys.exit(1)

print("\n✅ All systems ready!")
print("\nNext steps:")
print("   1. Backend: python run_backend.py")
print("   2. Frontend: python run_frontend.py")
print("   3. Visit: http://localhost:3000")
