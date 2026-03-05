"""
Tests for configuration management.

This module tests the configuration loading and validation for different environments.
"""

import os
import pytest
from config import (
    Config,
    DevelopmentConfig,
    StagingConfig,
    ProductionConfig,
    TestingConfig,
    get_config,
)


class TestConfigBase:
    """Test base Config class."""
    
    def test_config_defaults(self):
        """Test that Config has sensible defaults."""
        config = Config()
        
        # Database defaults
        assert config.DB_HOST == "localhost"
        assert config.DB_PORT == 5432
        assert config.DB_NAME == "sugandhsetu"
        assert config.DB_USER == "postgres"
        
        # Redis defaults
        assert config.REDIS_HOST == "localhost"
        assert config.REDIS_PORT == 6379
        assert config.REDIS_DB == 0
        
        # Security defaults
        assert config.BCRYPT_WORK_FACTOR == 12
        assert config.SESSION_TTL_HOURS == 24
        
        # Authentication defaults
        assert config.MAX_LOGIN_ATTEMPTS == 5
        assert config.LOCKOUT_DURATION_MINUTES == 30
        assert config.LOCKOUT_WINDOW_MINUTES == 15
    
    def test_config_database_url(self):
        """Test database URL generation."""
        config = Config()
        config.DB_USER = "testuser"
        config.DB_PASSWORD = "testpass"
        config.DB_HOST = "testhost"
        config.DB_PORT = 5432
        config.DB_NAME = "testdb"
        
        url = config.get_database_url()
        assert url == "postgresql://testuser:testpass@testhost:5432/testdb"
    
    def test_config_database_url_no_password(self):
        """Test database URL generation without password."""
        config = Config()
        config.DB_USER = "testuser"
        config.DB_PASSWORD = ""
        config.DB_HOST = "testhost"
        config.DB_PORT = 5432
        config.DB_NAME = "testdb"
        
        url = config.get_database_url()
        assert url == "postgresql://testuser@testhost:5432/testdb"
    
    def test_config_database_url_override(self):
        """Test that DATABASE_URL overrides individual settings."""
        config = Config()
        config.DATABASE_URL = "postgresql://override:pass@override:5432/override"
        
        url = config.get_database_url()
        assert url == "postgresql://override:pass@override:5432/override"
    
    def test_config_redis_url(self):
        """Test Redis URL generation."""
        config = Config()
        config.REDIS_HOST = "testhost"
        config.REDIS_PORT = 6379
        config.REDIS_DB = 1
        config.REDIS_PASSWORD = "testpass"
        
        url = config.get_redis_url()
        assert url == "redis://:testpass@testhost:6379/1"
    
    def test_config_redis_url_no_password(self):
        """Test Redis URL generation without password."""
        config = Config()
        config.REDIS_HOST = "testhost"
        config.REDIS_PORT = 6379
        config.REDIS_DB = 0
        config.REDIS_PASSWORD = ""
        
        url = config.get_redis_url()
        assert url == "redis://testhost:6379/0"
    
    def test_config_redis_url_override(self):
        """Test that REDIS_URL overrides individual settings."""
        config = Config()
        config.REDIS_URL = "redis://:pass@override:6379/2"
        
        url = config.get_redis_url()
        assert url == "redis://:pass@override:6379/2"
    
    def test_config_supported_languages(self):
        """Test that supported languages are properly set."""
        config = Config()
        
        expected_languages = ["en", "hi", "ta", "te", "bn", "mr", "gu", "kn", "ml", "pa"]
        assert config.SUPPORTED_LANGUAGES == expected_languages
    
    def test_config_validation_success(self):
        """Test that valid configuration passes validation."""
        config = Config()
        config.DEBUG = True  # Allow default secret key in debug mode
        config.ENCRYPTION_KEY = "test-key"
        
        errors = config.validate()
        assert errors == []
    
    def test_config_validation_missing_encryption_key(self):
        """Test that production config requires encryption key."""
        config = Config()
        config.DEBUG = False
        config.TESTING = False
        config.ENCRYPTION_KEY = ""
        config.SECRET_KEY = "production-secret"
        
        errors = config.validate()
        assert any("ENCRYPTION_KEY" in err for err in errors)
    
    def test_config_validation_default_secret_key(self):
        """Test that production config rejects default secret key."""
        config = Config()
        config.DEBUG = False
        config.TESTING = False
        config.SECRET_KEY = "dev-secret-key-change-in-production"
        config.ENCRYPTION_KEY = "test-key"
        
        errors = config.validate()
        assert any("SECRET_KEY" in err for err in errors)
    
    def test_config_validation_invalid_pool_settings(self):
        """Test that invalid connection pool settings are caught."""
        config = Config()
        config.DEBUG = True
        config.DB_MIN_CONNECTIONS = 100
        config.DB_MAX_CONNECTIONS = 50
        
        errors = config.validate()
        assert any("DB_MIN_CONNECTIONS" in err and "DB_MAX_CONNECTIONS" in err for err in errors)
    
    def test_config_validation_invalid_bcrypt_work_factor(self):
        """Test that invalid bcrypt work factor is caught."""
        config = Config()
        config.DEBUG = True
        config.BCRYPT_WORK_FACTOR = 5
        
        errors = config.validate()
        assert any("BCRYPT_WORK_FACTOR" in err for err in errors)


class TestDevelopmentConfig:
    """Test DevelopmentConfig class."""
    
    def test_development_config_debug_enabled(self):
        """Test that development config has debug enabled."""
        config = DevelopmentConfig()
        assert config.DEBUG is True
        assert config.TESTING is False
    
    def test_development_config_smaller_pool(self):
        """Test that development config uses smaller connection pool."""
        config = DevelopmentConfig()
        assert config.DB_MIN_CONNECTIONS == 10
        assert config.DB_MAX_CONNECTIONS == 50
    
    def test_development_config_cors(self):
        """Test that development config allows all CORS origins."""
        config = DevelopmentConfig()
        assert config.CORS_ORIGINS == ["*"]
    
    def test_development_config_logging(self):
        """Test that development config uses debug logging."""
        config = DevelopmentConfig()
        assert config.LOG_LEVEL == "DEBUG"
        assert config.LOG_FORMAT == "text"


class TestStagingConfig:
    """Test StagingConfig class."""
    
    def test_staging_config_debug_disabled(self):
        """Test that staging config has debug disabled."""
        config = StagingConfig()
        assert config.DEBUG is False
        assert config.TESTING is False
    
    def test_staging_config_secure_cookies(self):
        """Test that staging config uses secure cookies."""
        config = StagingConfig()
        assert config.SESSION_COOKIE_SECURE is True
    
    def test_staging_config_tls_enabled(self):
        """Test that staging config has TLS enabled."""
        config = StagingConfig()
        assert config.TLS_ENABLED is True
    
    def test_staging_config_moderate_pool(self):
        """Test that staging config uses moderate connection pool."""
        config = StagingConfig()
        assert config.DB_MIN_CONNECTIONS == 50
        assert config.DB_MAX_CONNECTIONS == 200


class TestProductionConfig:
    """Test ProductionConfig class."""
    
    def test_production_config_debug_disabled(self):
        """Test that production config has debug disabled."""
        config = ProductionConfig()
        assert config.DEBUG is False
        assert config.TESTING is False
    
    def test_production_config_secure_cookies(self):
        """Test that production config uses secure cookies."""
        config = ProductionConfig()
        assert config.SESSION_COOKIE_SECURE is True
    
    def test_production_config_tls_required(self):
        """Test that production config requires TLS."""
        config = ProductionConfig()
        assert config.TLS_ENABLED is True
    
    def test_production_config_full_pool(self):
        """Test that production config uses full connection pool."""
        config = ProductionConfig()
        assert config.DB_MIN_CONNECTIONS == 100
        assert config.DB_MAX_CONNECTIONS == 500
    
    def test_production_config_higher_bcrypt(self):
        """Test that production config uses higher bcrypt work factor."""
        config = ProductionConfig()
        assert config.BCRYPT_WORK_FACTOR == 13
    
    def test_production_config_structured_logging(self):
        """Test that production config uses structured logging."""
        config = ProductionConfig()
        assert config.LOG_FORMAT == "json"


class TestTestingConfig:
    """Test TestingConfig class."""
    
    def test_testing_config_testing_enabled(self):
        """Test that testing config has testing enabled."""
        config = TestingConfig()
        assert config.DEBUG is True
        assert config.TESTING is True
    
    def test_testing_config_test_database(self):
        """Test that testing config uses test database."""
        config = TestingConfig()
        assert config.DB_NAME == "sugandhsetu_test"
    
    def test_testing_config_minimal_pool(self):
        """Test that testing config uses minimal connection pool."""
        config = TestingConfig()
        assert config.DB_MIN_CONNECTIONS == 5
        assert config.DB_MAX_CONNECTIONS == 20
    
    def test_testing_config_fast_bcrypt(self):
        """Test that testing config uses minimum bcrypt for speed."""
        config = TestingConfig()
        assert config.BCRYPT_WORK_FACTOR == 10
    
    def test_testing_config_relaxed_rate_limits(self):
        """Test that testing config has relaxed rate limits."""
        config = TestingConfig()
        assert config.RATE_LIMIT_AUTH_ATTEMPTS == 1000
        assert config.RATE_LIMIT_API_REQUESTS == 10000


class TestGetConfig:
    """Test get_config function."""
    
    def test_get_config_development(self):
        """Test getting development config."""
        config = get_config("development")
        assert isinstance(config, DevelopmentConfig)
        assert config.DEBUG is True
    
    def test_get_config_staging(self):
        """Test getting staging config."""
        # Set required values for staging validation
        os.environ["SECRET_KEY"] = "test-secret-key"
        os.environ["ENCRYPTION_KEY"] = "test-encryption-key"
        
        config = get_config("staging")
        assert isinstance(config, StagingConfig)
        assert config.DEBUG is False
        
        # Clean up
        del os.environ["SECRET_KEY"]
        del os.environ["ENCRYPTION_KEY"]
    
    def test_get_config_production(self):
        """Test getting production config."""
        # Set required values for production validation
        os.environ["SECRET_KEY"] = "test-secret-key"
        os.environ["ENCRYPTION_KEY"] = "test-encryption-key"
        os.environ["CORS_ORIGINS"] = "https://example.com"
        
        config = get_config("production")
        assert isinstance(config, ProductionConfig)
        assert config.DEBUG is False
        
        # Clean up
        del os.environ["SECRET_KEY"]
        del os.environ["ENCRYPTION_KEY"]
        del os.environ["CORS_ORIGINS"]
    
    def test_get_config_testing(self):
        """Test getting testing config."""
        config = get_config("testing")
        assert isinstance(config, TestingConfig)
        assert config.TESTING is True
    
    def test_get_config_default(self):
        """Test that get_config defaults to development."""
        # Clear environment variables
        old_flask_env = os.environ.get("FLASK_ENV")
        old_app_env = os.environ.get("APP_ENV")
        
        if "FLASK_ENV" in os.environ:
            del os.environ["FLASK_ENV"]
        if "APP_ENV" in os.environ:
            del os.environ["APP_ENV"]
        
        config = get_config()
        assert isinstance(config, DevelopmentConfig)
        
        # Restore environment variables
        if old_flask_env:
            os.environ["FLASK_ENV"] = old_flask_env
        if old_app_env:
            os.environ["APP_ENV"] = old_app_env
    
    def test_get_config_from_flask_env(self):
        """Test that get_config reads from FLASK_ENV."""
        os.environ["FLASK_ENV"] = "testing"
        
        config = get_config()
        assert isinstance(config, TestingConfig)
        
        del os.environ["FLASK_ENV"]
    
    def test_get_config_from_app_env(self):
        """Test that get_config reads from APP_ENV."""
        os.environ["APP_ENV"] = "testing"
        
        config = get_config()
        assert isinstance(config, TestingConfig)
        
        del os.environ["APP_ENV"]
    
    def test_get_config_validation_failure(self):
        """Test that get_config raises ValueError on validation failure."""
        os.environ["SECRET_KEY"] = "dev-secret-key-change-in-production"
        os.environ["ENCRYPTION_KEY"] = ""
        
        with pytest.raises(ValueError, match="Configuration validation failed"):
            get_config("production")
        
        del os.environ["SECRET_KEY"]
        del os.environ["ENCRYPTION_KEY"]


class TestConfigEnvironmentVariables:
    """Test that configuration properly reads environment variables."""
    
    def test_config_reads_db_host(self):
        """Test that DB_HOST is read from environment."""
        os.environ["DB_HOST"] = "custom-host"
        
        config = Config()
        assert config.DB_HOST == "custom-host"
        
        del os.environ["DB_HOST"]
    
    def test_config_reads_redis_port(self):
        """Test that REDIS_PORT is read from environment."""
        os.environ["REDIS_PORT"] = "6380"
        
        config = Config()
        assert config.REDIS_PORT == 6380
        
        del os.environ["REDIS_PORT"]
    
    def test_config_reads_session_ttl(self):
        """Test that SESSION_TTL_HOURS is read from environment."""
        os.environ["SESSION_TTL_HOURS"] = "48"
        
        config = Config()
        assert config.SESSION_TTL_HOURS == 48
        
        del os.environ["SESSION_TTL_HOURS"]
    
    def test_config_reads_bcrypt_work_factor(self):
        """Test that BCRYPT_WORK_FACTOR is read from environment."""
        os.environ["BCRYPT_WORK_FACTOR"] = "14"
        
        config = Config()
        assert config.BCRYPT_WORK_FACTOR == 14
        
        del os.environ["BCRYPT_WORK_FACTOR"]
