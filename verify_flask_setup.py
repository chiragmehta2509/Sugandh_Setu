"""
Verification script for Flask application setup.

This script verifies that the Flask application structure is correctly set up
without requiring external dependencies to be installed.
"""

import os
import sys


def check_file_exists(filepath, description):
    """Check if a file exists."""
    if os.path.exists(filepath):
        print(f"✓ {description}: {filepath}")
        return True
    else:
        print(f"✗ {description} NOT FOUND: {filepath}")
        return False


def check_directory_exists(dirpath, description):
    """Check if a directory exists."""
    if os.path.isdir(dirpath):
        print(f"✓ {description}: {dirpath}")
        return True
    else:
        print(f"✗ {description} NOT FOUND: {dirpath}")
        return False


def verify_imports(filepath):
    """Verify that a Python file can be parsed (basic syntax check)."""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
            compile(content, filepath, 'exec')
        return True
    except SyntaxError as e:
        print(f"  ✗ Syntax error in {filepath}: {e}")
        return False
    except Exception as e:
        print(f"  ✗ Error reading {filepath}: {e}")
        return False


def main():
    """Main verification function."""
    print("=" * 70)
    print("Flask Application Setup Verification")
    print("=" * 70)
    print()
    
    all_checks_passed = True
    
    # Check API directory structure
    print("Checking API directory structure...")
    checks = [
        ("core_module/api", "API directory"),
        ("core_module/api/blueprints", "Blueprints directory"),
    ]
    
    for path, desc in checks:
        if not check_directory_exists(path, desc):
            all_checks_passed = False
    print()
    
    # Check core API files
    print("Checking core API files...")
    files = [
        ("core_module/api/__init__.py", "API module init"),
        ("core_module/api/middleware.py", "Middleware module"),
        ("core_module/api/blueprints/__init__.py", "Blueprints init"),
        ("core_module/api/blueprints/auth.py", "Auth blueprint"),
        ("core_module/api/blueprints/reports.py", "Reports blueprint"),
        ("core_module/api/blueprints/validation.py", "Validation blueprint"),
        ("core_module/api/blueprints/health.py", "Health blueprint"),
        ("app.py", "Application entry point"),
    ]
    
    for filepath, desc in files:
        if not check_file_exists(filepath, desc):
            all_checks_passed = False
    print()
    
    # Check syntax of Python files
    print("Checking Python file syntax...")
    for filepath, desc in files:
        if os.path.exists(filepath):
            if verify_imports(filepath):
                print(f"  ✓ {desc} syntax OK")
            else:
                all_checks_passed = False
    print()
    
    # Check test file
    print("Checking test files...")
    test_file = "tests/test_flask_app.py"
    if check_file_exists(test_file, "Flask app tests"):
        if verify_imports(test_file):
            print(f"  ✓ Test file syntax OK")
        else:
            all_checks_passed = False
    else:
        all_checks_passed = False
    print()
    
    # Check requirements
    print("Checking requirements.txt...")
    if check_file_exists("requirements.txt", "Requirements file"):
        with open("requirements.txt", 'r') as f:
            content = f.read()
            required_packages = ['flask', 'flask-cors']
            for package in required_packages:
                if package in content.lower():
                    print(f"  ✓ {package} in requirements")
                else:
                    print(f"  ✗ {package} NOT in requirements")
                    all_checks_passed = False
    else:
        all_checks_passed = False
    print()
    
    # Summary
    print("=" * 70)
    if all_checks_passed:
        print("✓ All checks passed! Flask application structure is set up correctly.")
        print()
        print("Next steps:")
        print("1. Install dependencies: pip install -r requirements.txt")
        print("2. Run the application: python app.py")
        print("3. Run tests: pytest tests/test_flask_app.py -v")
        return 0
    else:
        print("✗ Some checks failed. Please review the errors above.")
        return 1


if __name__ == '__main__':
    sys.exit(main())
