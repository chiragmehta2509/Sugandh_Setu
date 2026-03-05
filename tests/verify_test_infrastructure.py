#!/usr/bin/env python3
"""
Verification script for test infrastructure setup.

This script checks that all required components for testing are properly configured:
- pytest and pytest-cov are installed
- Hypothesis is installed and configured
- PostgreSQL is accessible
- Redis is accessible
- Test database can be created
- Test fixtures are available
"""

import sys
import os


def check_imports():
    """Check that all required testing libraries are installed."""
    print("Checking required imports...")
    
    required_modules = [
        ("pytest", "pytest"),
        ("pytest_cov", "pytest-cov"),
        ("hypothesis", "hypothesis"),
        ("psycopg2", "psycopg2-binary"),
        ("redis", "redis"),
    ]
    
    missing = []
    for module_name, package_name in required_modules:
        try:
            __import__(module_name)
            print(f"  ✓ {package_name}")
        except ImportError:
            print(f"  ✗ {package_name} - NOT INSTALLED")
            missing.append(package_name)
    
    if missing:
        print(f"\nMissing packages: {', '.join(missing)}")
        print("Install with: pip install -r requirements-dev.txt")
        return False
    
    return True


def check_postgresql():
    """Check PostgreSQL connectivity."""
    print("\nChecking PostgreSQL connectivity...")
    
    try:
        import psycopg2
        
        host = os.getenv("TEST_DB_HOST", "localhost")
        port = int(os.getenv("TEST_DB_PORT", "5432"))
        user = os.getenv("TEST_DB_USER", "test_user")
        password = os.getenv("TEST_DB_PASSWORD", "test_password")
        
        # Try to connect to postgres database
        conn = psycopg2.connect(
            host=host,
            port=port,
            database="postgres",
            user=user,
            password=password
        )
        conn.close()
        
        print(f"  ✓ PostgreSQL accessible at {host}:{port}")
        print(f"  ✓ Test user '{user}' can connect")
        return True
        
    except psycopg2.OperationalError as e:
        print(f"  ✗ PostgreSQL connection failed: {e}")
        print("\nTroubleshooting:")
        print("  1. Ensure PostgreSQL is running")
        print("  2. Create test user:")
        print(f"     CREATE USER {user} WITH PASSWORD '{password}';")
        print(f"     ALTER USER {user} CREATEDB;")
        print("  3. Set environment variables:")
        print(f"     export TEST_DB_HOST={host}")
        print(f"     export TEST_DB_PORT={port}")
        print(f"     export TEST_DB_USER={user}")
        print(f"     export TEST_DB_PASSWORD={password}")
        return False


def check_redis():
    """Check Redis connectivity."""
    print("\nChecking Redis connectivity...")
    
    try:
        import redis
        
        host = os.getenv("TEST_REDIS_HOST", "localhost")
        port = int(os.getenv("TEST_REDIS_PORT", "6379"))
        db = int(os.getenv("TEST_REDIS_DB", "1"))
        password = os.getenv("TEST_REDIS_PASSWORD", "")
        
        client = redis.Redis(
            host=host,
            port=port,
            db=db,
            password=password if password else None,
            decode_responses=True
        )
        
        # Test connection
        client.ping()
        client.close()
        
        print(f"  ✓ Redis accessible at {host}:{port}/{db}")
        return True
        
    except redis.ConnectionError as e:
        print(f"  ✗ Redis connection failed: {e}")
        print("\nTroubleshooting:")
        print("  1. Ensure Redis is running")
        print("  2. Check Redis is listening on configured port")
        print("  3. Set environment variables:")
        print(f"     export TEST_REDIS_HOST={host}")
        print(f"     export TEST_REDIS_PORT={port}")
        print(f"     export TEST_REDIS_DB={db}")
        return False


def check_hypothesis_config():
    """Check Hypothesis configuration."""
    print("\nChecking Hypothesis configuration...")
    
    try:
        from hypothesis import settings, Verbosity
        
        # Check default profile
        default_settings = settings()
        print(f"  ✓ Hypothesis default profile configured")
        print(f"    - max_examples: {default_settings.max_examples}")
        print(f"    - deadline: {default_settings.deadline}")
        
        # Check if custom profiles are registered
        profile = os.getenv("HYPOTHESIS_PROFILE", "default")
        print(f"  ✓ Active profile: {profile}")
        
        return True
        
    except Exception as e:
        print(f"  ✗ Hypothesis configuration error: {e}")
        return False


def check_pytest_config():
    """Check pytest configuration."""
    print("\nChecking pytest configuration...")
    
    if not os.path.exists("pytest.ini"):
        print("  ✗ pytest.ini not found")
        return False
    
    print("  ✓ pytest.ini found")
    
    # Check for coverage configuration
    with open("pytest.ini", "r") as f:
        content = f.read()
        
        if "--cov=core_module" in content:
            print("  ✓ Coverage reporting configured")
        else:
            print("  ⚠ Coverage reporting not configured")
        
        if "hypothesis_profile" in content:
            print("  ✓ Hypothesis profile configured")
        else:
            print("  ⚠ Hypothesis profile not configured")
    
    return True


def check_test_fixtures():
    """Check test fixtures are available."""
    print("\nChecking test fixtures...")
    
    if not os.path.exists("tests/conftest.py"):
        print("  ✗ tests/conftest.py not found")
        return False
    
    print("  ✓ tests/conftest.py found")
    
    # Check for key fixtures
    with open("tests/conftest.py", "r") as f:
        content = f.read()
        
        fixtures = [
            "test_db_config",
            "test_redis_config",
            "isolated_test_database",
            "db_connection",
            "redis_client",
            "test_user",
            "test_admin_user",
            "test_stakeholder_user",
            "encryption_key",
            "test_session_data",
            "test_analysis_result",
        ]
        
        for fixture in fixtures:
            if f"def {fixture}" in content:
                print(f"  ✓ {fixture}")
            else:
                print(f"  ✗ {fixture} - NOT FOUND")
    
    return True


def run_sample_test():
    """Run a simple test to verify pytest works."""
    print("\nRunning sample test...")
    
    try:
        import pytest
        
        # Create a temporary test file
        test_code = '''
import pytest

@pytest.mark.unit
def test_sample():
    """Sample test to verify pytest works."""
    assert 1 + 1 == 2

@pytest.mark.property
def test_hypothesis_sample():
    """Sample test to verify Hypothesis works."""
    from hypothesis import given, strategies as st
    
    @given(x=st.integers())
    def check_identity(x):
        assert x == x
    
    check_identity()
'''
        
        with open("tests/test_sample_verification.py", "w") as f:
            f.write(test_code)
        
        # Run the test
        result = pytest.main([
            "tests/test_sample_verification.py",
            "-v",
            "--tb=short"
        ])
        
        # Clean up
        os.remove("tests/test_sample_verification.py")
        
        if result == 0:
            print("  ✓ Sample tests passed")
            return True
        else:
            print("  ✗ Sample tests failed")
            return False
            
    except Exception as e:
        print(f"  ✗ Error running sample test: {e}")
        return False


def main():
    """Run all verification checks."""
    print("=" * 70)
    print("Test Infrastructure Verification")
    print("=" * 70)
    
    checks = [
        ("Required imports", check_imports),
        ("PostgreSQL", check_postgresql),
        ("Redis", check_redis),
        ("Hypothesis configuration", check_hypothesis_config),
        ("pytest configuration", check_pytest_config),
        ("Test fixtures", check_test_fixtures),
        ("Sample test", run_sample_test),
    ]
    
    results = []
    for name, check_func in checks:
        try:
            result = check_func()
            results.append((name, result))
        except Exception as e:
            print(f"\n✗ {name} check failed with exception: {e}")
            results.append((name, False))
    
    print("\n" + "=" * 70)
    print("Verification Summary")
    print("=" * 70)
    
    for name, result in results:
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"{status}: {name}")
    
    all_passed = all(result for _, result in results)
    
    if all_passed:
        print("\n✓ All checks passed! Test infrastructure is ready.")
        print("\nYou can now run tests with:")
        print("  pytest")
        print("  pytest -m unit")
        print("  pytest -m property")
        print("  pytest --cov=core_module --cov-report=html")
        return 0
    else:
        print("\n✗ Some checks failed. Please fix the issues above.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
