#!/usr/bin/env python3
"""
Setup verification script for SugandhSetu
Checks if all prerequisites are met and services are running
"""

import sys
import subprocess
import socket
from pathlib import Path

def print_header(text):
    print("\n" + "="*60)
    print(f"  {text}")
    print("="*60)

def print_check(name, status, message=""):
    symbol = "✓" if status else "✗"
    color = "\033[92m" if status else "\033[91m"
    reset = "\033[0m"
    print(f"{color}{symbol}{reset} {name}")
    if message:
        print(f"  → {message}")

def check_python():
    """Check Python version"""
    version = sys.version_info
    is_valid = version.major == 3 and version.minor >= 8
    print_check(
        "Python 3.8+",
        is_valid,
        f"Found Python {version.major}.{version.minor}.{version.micro}"
    )
    return is_valid

def check_node():
    """Check Node.js installation"""
    try:
        result = subprocess.run(
            ["node", "--version"],
            capture_output=True,
            text=True,
            timeout=5
        )
        version = result.stdout.strip()
        is_valid = result.returncode == 0
        print_check("Node.js", is_valid, f"Found {version}")
        return is_valid
    except (subprocess.TimeoutExpired, FileNotFoundError):
        print_check("Node.js", False, "Not found - install from https://nodejs.org/")
        return False

def check_npm():
    """Check npm installation"""
    try:
        result = subprocess.run(
            ["npm", "--version"],
            capture_output=True,
            text=True,
            timeout=5
        )
        version = result.stdout.strip()
        is_valid = result.returncode == 0
        print_check("npm", is_valid, f"Found version {version}")
        return is_valid
    except (subprocess.TimeoutExpired, FileNotFoundError):
        print_check("npm", False, "Not found - comes with Node.js")
        return False

def check_port(port, service_name):
    """Check if a port is in use"""
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.settimeout(1)
    try:
        result = sock.connect_ex(('localhost', port))
        is_running = result == 0
        print_check(
            f"{service_name} (port {port})",
            is_running,
            "Running" if is_running else "Not running"
        )
        return is_running
    except socket.error:
        print_check(f"{service_name} (port {port})", False, "Cannot check")
        return False
    finally:
        sock.close()

def check_file(filepath, description):
    """Check if a file exists"""
    path = Path(filepath)
    exists = path.exists()
    print_check(description, exists, str(path) if exists else "Not found")
    return exists

def check_directory(dirpath, description):
    """Check if a directory exists"""
    path = Path(dirpath)
    exists = path.is_dir()
    print_check(description, exists, str(path) if exists else "Not found")
    return exists

def check_python_packages():
    """Check if required Python packages are installed"""
    required = ['flask', 'flask_cors']
    all_installed = True
    
    for package in required:
        try:
            __import__(package)
            print_check(f"Python package: {package}", True, "Installed")
        except ImportError:
            print_check(f"Python package: {package}", False, "Not installed")
            all_installed = False
    
    if not all_installed:
        print("\n  Run: pip install -r requirements.txt")
    
    return all_installed

def check_ui_dependencies():
    """Check if UI dependencies are installed"""
    node_modules = Path("ui/node_modules")
    exists = node_modules.is_dir()
    print_check(
        "UI dependencies",
        exists,
        "Installed" if exists else "Not installed - run 'npm install' in ui/ directory"
    )
    return exists

def main():
    print_header("SugandhSetu Setup Verification")
    
    # Check prerequisites
    print("\n📋 Prerequisites:")
    python_ok = check_python()
    node_ok = check_node()
    npm_ok = check_npm()
    
    # Check Python packages
    print("\n📦 Python Packages:")
    packages_ok = check_python_packages()
    
    # Check project structure
    print("\n📁 Project Structure:")
    check_file("app_mock.py", "Mock backend")
    check_file("requirements.txt", "Python requirements")
    check_directory("ui", "UI directory")
    check_file("ui/package.json", "UI package.json")
    check_file("ui/vite.config.js", "Vite config")
    
    # Check UI dependencies
    print("\n📦 UI Dependencies:")
    ui_deps_ok = check_ui_dependencies()
    
    # Check running services
    print("\n🚀 Running Services:")
    backend_running = check_port(5000, "Backend API")
    frontend_running = check_port(3000, "Frontend Dev Server")
    
    # Summary
    print_header("Summary")
    
    all_prerequisites = python_ok and node_ok and npm_ok and packages_ok
    all_services = backend_running and frontend_running
    
    if all_prerequisites and all_services:
        print("\n✓ Everything is set up and running!")
        print("\n🌐 Open your browser to: http://localhost:3000")
        print("🔑 Login with: farmer1 / password123")
    elif all_prerequisites:
        print("\n⚠️  Prerequisites are met, but services are not running.")
        print("\n📝 To start the services:")
        if not backend_running:
            print("   Terminal 1: python app_mock.py")
        if not frontend_running:
            print("   Terminal 2: cd ui && npm run dev")
    else:
        print("\n⚠️  Some prerequisites are missing.")
        print("\n📝 Next steps:")
        if not python_ok:
            print("   - Install Python 3.8+ from https://www.python.org/")
        if not node_ok or not npm_ok:
            print("   - Install Node.js 18+ from https://nodejs.org/")
        if not packages_ok:
            print("   - Run: pip install -r requirements.txt")
        if not ui_deps_ok:
            print("   - Run: cd ui && npm install")
    
    print("\n" + "="*60 + "\n")

if __name__ == "__main__":
    main()
