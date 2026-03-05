"""
Verification script for configuration management.

This script verifies that the configuration system works correctly
by testing different environments and validation.
"""

import os
import sys


def test_config_import():
    """Test that config module can be imported."""
    try:
        from config import (
            Config,
            DevelopmentConfig,
            StagingConfig,
            ProductionConfig,
            TestingConfig,
            get_config,
        )
        print("✓ Config module imported successfully")
        return True
    except Exception as e:
        print(f"✗ Failed to import config module: {e}")
        return False


def test_development_config():
    """Test development configuration."""
    try:
        from config import get_config
        
        config = get_config("development")
        
        assert config.DEBUG is True, "Development config should have DEBUG=True"
        assert config.DB_MIN_CONNECTIONS == 10, "Development should use small pool"
        assert config.DB_MAX_CONNECTIONS == 50, "Development should use small pool"
        assert config.LOG_LEVEL == "DEBUG", "Development should use DEBUG logging"
        
        print("✓ Development config works correctly")
        return True
    except Exception as e:
        print(f"✗ Development config failed: {e}")
        return False


def test_testing_config():
    """Test testing configuration."""
    try:
        from config import get_config
        
        config = get_config("testing")
        
        assert config.TESTING is True, "Testing config should have TESTING=True"
        assert config.DB_NAME == "sugandhsetu_test", "Testing should use test database"
        assert config.BCRYPT_WORK_FACTOR == 10, "Testing should use minimum bcrypt (10)"
        
        print("✓ Testing config works correctly")
        return True
    except Exception as e:
        print(f"✗ Testing config failed: {e}")
        return False


def test_staging_config():
    """Test staging configuration."""
    try:
        from config import get_config
        
        # Set required environment variables for staging
        os.environ["SECRET_KEY"] = "test-staging-secret-key"
        os.environ["ENCRYPTION_KEY"] = "test-staging-encryption-key"
        
        config = get_config("staging")
        
        assert config.DEBUG is False, "Staging config should have DEBUG=False"
        assert config.SESSION_COOKIE_SECURE is True, "Staging should use secure cookies"
        assert config.TLS_ENABLED is True, "Staging should have TLS enabled"
        
        # Clean up
        del os.environ["SECRET_KEY"]
        del os.environ["ENCRYPTION_KEY"]
        
        print("✓ Staging config works correctly")
        return True
    except Exception as e:
        print(f"✗ Staging config failed: {e}")
        # Clean up on error
        if "SECRET_KEY" in os.environ:
            del os.environ["SECRET_KEY"]
        if "ENCRYPTION_KEY" in os.environ:
            del os.environ["ENCRYPTION_KEY"]
        return False


def test_production_config():
    """Test production configuration."""
    try:
        from config import get_config
        
        # Set required environment variables for production
        os.environ["SECRET_KEY"] = "test-production-secret-key"
        os.environ["ENCRYPTION_KEY"] = "test-production-encryption-key"
        os.environ["CORS_ORIGINS"] = "https://example.com,https://app.example.com"
        
        config = get_config("production")
        
        assert config.DEBUG is False, "Production config should have DEBUG=False"
        assert config.SESSION_COOKIE_SECURE is True, "Production should use secure cookies"
        assert config.TLS_ENABLED is True, "Production should have TLS enabled"
        assert config.DB_MIN_CONNECTIONS == 100, "Production should use full pool"
        assert config.DB_MAX_CONNECTIONS == 500, "Production should use full pool"
        assert config.BCRYPT_WORK_FACTOR == 13, "Production should use higher bcrypt"
        
        # Clean up
        del os.environ["SECRET_KEY"]
        del os.environ["ENCRYPTION_KEY"]
        del os.environ["CORS_ORIGINS"]
        
        print("✓ Production config works correctly")
        return True
    except Exception as e:
        print(f"✗ Production config failed: {e}")
        # Clean up on error
        if "SECRET_KEY" in os.environ:
            del os.environ["SECRET_KEY"]
        if "ENCRYPTION_KEY" in os.environ:
            del os.environ["ENCRYPTION_KEY"]
        if "CORS_ORIGINS" in os.environ:
            del os.environ["CORS_ORIGINS"]
        return False


def test_database_url():
    """Test database URL generation."""
    try:
        from config import Config
        
        config = Config()
        config.DB_USER = "testuser"
        config.DB_PASSWORD = "testpass"
        config.DB_HOST = "testhost"
        config.DB_PORT = 5432
        config.DB_NAME = "testdb"
        
        url = config.get_database_url()
        expected = "postgresql://testuser:testpass@testhost:5432/testdb"
        
        assert url == expected, f"Expected {expected}, got {url}"
        
        print("✓ Database URL generation works correctly")
        return True
    except Exception as e:
        print(f"✗ Database URL generation failed: {e}")
        return False


def test_redis_url():
    """Test Redis URL generation."""
    try:
        from config import Config
        
        config = Config()
        config.REDIS_HOST = "testhost"
        config.REDIS_PORT = 6379
        config.REDIS_DB = 1
        config.REDIS_PASSWORD = "testpass"
        
        url = config.get_redis_url()
        expected = "redis://:testpass@testhost:6379/1"
        
        assert url == expected, f"Expected {expected}, got {url}"
        
        print("✓ Redis URL generation works correctly")
        return True
    except Exception as e:
        print(f"✗ Redis URL generation failed: {e}")
        return False


def test_validation():
    """Test configuration validation."""
    try:
        from config import Config
        
        # Test valid config
        config = Config()
        config.DEBUG = True
        config.ENCRYPTION_KEY = "test-key"
        errors = config.validate()
        assert errors == [], f"Valid config should have no errors, got: {errors}"
        
        # Test invalid pool settings
        config = Config()
        config.DEBUG = True
        config.DB_MIN_CONNECTIONS = 100
        config.DB_MAX_CONNECTIONS = 50
        errors = config.validate()
        assert len(errors) > 0, "Invalid pool settings should produce errors"
        assert any("DB_MIN_CONNECTIONS" in err for err in errors), "Should mention pool settings"
        
        print("✓ Configuration validation works correctly")
        return True
    except Exception as e:
        print(f"✗ Configuration validation failed: {e}")
        return False


def test_environment_variables():
    """Test that environment variables are properly read."""
    try:
        from config import Config
        
        # Set environment variable
        os.environ["DB_HOST"] = "custom-host"
        os.environ["REDIS_PORT"] = "6380"
        os.environ["SESSION_TTL_HOURS"] = "48"
        
        config = Config()
        
        assert config.DB_HOST == "custom-host", "Should read DB_HOST from environment"
        assert config.REDIS_PORT == 6380, "Should read REDIS_PORT from environment"
        assert config.SESSION_TTL_HOURS == 48, "Should read SESSION_TTL_HOURS from environment"
        
        # Clean up
        del os.environ["DB_HOST"]
        del os.environ["REDIS_PORT"]
        del os.environ["SESSION_TTL_HOURS"]
        
        print("✓ Environment variable reading works correctly")
        return True
    except Exception as e:
        print(f"✗ Environment variable reading failed: {e}")
        # Clean up on error
        if "DB_HOST" in os.environ:
            del os.environ["DB_HOST"]
        if "REDIS_PORT" in os.environ:
            del os.environ["REDIS_PORT"]
        if "SESSION_TTL_HOURS" in os.environ:
            del os.environ["SESSION_TTL_HOURS"]
        return False


def main():
    """Run all verification tests."""
    print("=" * 60)
    print("Configuration Management Verification")
    print("=" * 60)
    print()
    
    tests = [
        ("Import", test_config_import),
        ("Development Config", test_development_config),
        ("Testing Config", test_testing_config),
        ("Staging Config", test_staging_config),
        ("Production Config", test_production_config),
        ("Database URL", test_database_url),
        ("Redis URL", test_redis_url),
        ("Validation", test_validation),
        ("Environment Variables", test_environment_variables),
    ]
    
    results = []
    for name, test_func in tests:
        print(f"\nTesting {name}...")
        result = test_func()
        results.append((name, result))
    
    print()
    print("=" * 60)
    print("Summary")
    print("=" * 60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for name, result in results:
        status = "PASS" if result else "FAIL"
        symbol = "✓" if result else "✗"
        print(f"{symbol} {name}: {status}")
    
    print()
    print(f"Total: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n✓ All configuration tests passed!")
        return 0
    else:
        print(f"\n✗ {total - passed} test(s) failed")
        return 1


if __name__ == "__main__":
    sys.exit(main())
