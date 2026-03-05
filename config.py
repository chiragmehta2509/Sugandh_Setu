"""
Application configuration for SugandhSetu Core Module.

This module provides environment-based configuration management for the application.
Configuration is loaded from environment variables for security and flexibility.

Supported Environments:
    - development: Local development with debug enabled
    - staging: Pre-production environment for testing
    - production: Production environment with security hardened
    - testing: Test environment with isolated database

Environment Variables:
    See .env.example for a complete list of required environment variables.
"""

import os
from dataclasses import dataclass
from typing import List, Optional


@dataclass
class Config:
    """
    Base configuration class with common settings.
    
    All sensitive configuration values should be loaded from environment variables.
    Default values are provided for development convenience but should be overridden
    in production environments.
    """
    
    # Flask settings
    DEBUG: bool = False
    TESTING: bool = False
    
    def __post_init__(self):
        """Initialize configuration from environment variables."""
        # Flask settings
        self.SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-key-change-in-production")
        
        # Database settings
        self.DB_HOST = os.getenv("DB_HOST", "localhost")
        self.DB_PORT = int(os.getenv("DB_PORT", "5432"))
        self.DB_NAME = os.getenv("DB_NAME", "sugandhsetu")
        self.DB_USER = os.getenv("DB_USER", "postgres")
        self.DB_PASSWORD = os.getenv("DB_PASSWORD", "")
        
        # Database connection pool settings
        self.DB_MIN_CONNECTIONS = int(os.getenv("DB_MIN_CONNECTIONS", str(getattr(self, '_default_min_conn', 100))))
        self.DB_MAX_CONNECTIONS = int(os.getenv("DB_MAX_CONNECTIONS", str(getattr(self, '_default_max_conn', 500))))
        self.DB_CONNECTION_TIMEOUT_MS = int(os.getenv("DB_CONNECTION_TIMEOUT_MS", "50"))
        self.DB_QUERY_TIMEOUT_MS = int(os.getenv("DB_QUERY_TIMEOUT_MS", "50"))
        self.DB_IDLE_TEST_INTERVAL_SEC = int(os.getenv("DB_IDLE_TEST_INTERVAL_SEC", "30"))
        self.DB_MAX_LIFETIME_MIN = int(os.getenv("DB_MAX_LIFETIME_MIN", "30"))
        self.DB_POOL_WARNING_THRESHOLD = float(os.getenv("DB_POOL_WARNING_THRESHOLD", "0.8"))
        
        # Database URL (alternative to individual settings)
        self.DATABASE_URL = os.getenv("DATABASE_URL")
        
        # Redis settings
        self.REDIS_HOST = os.getenv("REDIS_HOST", "localhost")
        self.REDIS_PORT = int(os.getenv("REDIS_PORT", "6379"))
        self.REDIS_DB = int(os.getenv("REDIS_DB", "0"))
        self.REDIS_PASSWORD = os.getenv("REDIS_PASSWORD", "")
        self.REDIS_MAX_CONNECTIONS = int(os.getenv("REDIS_MAX_CONNECTIONS", "50"))
        self.REDIS_SOCKET_TIMEOUT_SEC = int(os.getenv("REDIS_SOCKET_TIMEOUT_SEC", "5"))
        self.REDIS_SOCKET_CONNECT_TIMEOUT_SEC = int(os.getenv("REDIS_SOCKET_CONNECT_TIMEOUT_SEC", "5"))
        
        # Redis URL (alternative to individual settings)
        self.REDIS_URL = os.getenv("REDIS_URL")
        
        # Security settings
        self.ENCRYPTION_KEY = os.getenv("ENCRYPTION_KEY", "")
        self.JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", os.getenv("SECRET_KEY", "dev-jwt-secret"))
        self.BCRYPT_WORK_FACTOR = int(os.getenv("BCRYPT_WORK_FACTOR", str(getattr(self, '_default_bcrypt', 12))))
        
        # Session settings
        self.SESSION_TTL_HOURS = int(os.getenv("SESSION_TTL_HOURS", "24"))
        self.SESSION_TOKEN_LENGTH = int(os.getenv("SESSION_TOKEN_LENGTH", "32"))
        self.SESSION_COOKIE_SECURE = os.getenv("SESSION_COOKIE_SECURE", str(getattr(self, '_default_secure_cookie', False))).lower() == "true"
        self.SESSION_COOKIE_HTTPONLY = True
        self.SESSION_COOKIE_SAMESITE = os.getenv("SESSION_COOKIE_SAMESITE", "Strict")
        
        # Authentication settings
        self.MAX_LOGIN_ATTEMPTS = int(os.getenv("MAX_LOGIN_ATTEMPTS", "5"))
        self.LOCKOUT_DURATION_MINUTES = int(os.getenv("LOCKOUT_DURATION_MINUTES", "30"))
        self.LOCKOUT_WINDOW_MINUTES = int(os.getenv("LOCKOUT_WINDOW_MINUTES", "15"))
        self.AUTH_FAILURE_DELAY_MS = int(os.getenv("AUTH_FAILURE_DELAY_MS", "100"))
        
        # Performance settings
        self.CONNECTION_TIMEOUT_MS = int(os.getenv("CONNECTION_TIMEOUT_MS", "50"))
        self.QUERY_TIMEOUT_MS = int(os.getenv("QUERY_TIMEOUT_MS", "50"))
        self.REPORT_GENERATION_TIMEOUT_MS = int(os.getenv("REPORT_GENERATION_TIMEOUT_MS", "500"))
        
        # Rate limiting settings
        self.RATE_LIMIT_AUTH_ATTEMPTS = int(os.getenv("RATE_LIMIT_AUTH_ATTEMPTS", str(getattr(self, '_default_auth_rate', 5))))
        self.RATE_LIMIT_AUTH_WINDOW_MIN = int(os.getenv("RATE_LIMIT_AUTH_WINDOW_MIN", "15"))
        self.RATE_LIMIT_API_REQUESTS = int(os.getenv("RATE_LIMIT_API_REQUESTS", str(getattr(self, '_default_api_rate', 1000))))
        self.RATE_LIMIT_API_WINDOW_HOURS = int(os.getenv("RATE_LIMIT_API_WINDOW_HOURS", "1"))
        self.RATE_LIMIT_REPORTS = int(os.getenv("RATE_LIMIT_REPORTS", "10"))
        self.RATE_LIMIT_REPORTS_WINDOW_HOURS = int(os.getenv("RATE_LIMIT_REPORTS_WINDOW_HOURS", "1"))
        
        # Report settings
        self.MAX_REPORT_SIZE_KB = int(os.getenv("MAX_REPORT_SIZE_KB", "500"))
        self.COMPRESSION_LEVEL = int(os.getenv("COMPRESSION_LEVEL", "6"))
        self.REPORT_CACHE_TTL_SEC = int(os.getenv("REPORT_CACHE_TTL_SEC", "3600"))
        self.MAX_REPORT_RECORDS_PER_PAGE = int(os.getenv("MAX_REPORT_RECORDS_PER_PAGE", "1000"))
        
        # Supported languages for reports
        self.SUPPORTED_LANGUAGES = [
            "en", "hi", "ta", "te", "bn", "mr", "gu", "kn", "ml", "pa"
        ]
        
        # Logging settings
        self.LOG_LEVEL = os.getenv("LOG_LEVEL", getattr(self, '_default_log_level', "INFO"))
        self.LOG_FORMAT = os.getenv("LOG_FORMAT", getattr(self, '_default_log_format', "json"))
        self.LOG_FILE = os.getenv("LOG_FILE")
        
        # CORS settings
        cors_origins_str = os.getenv("CORS_ORIGINS", getattr(self, '_default_cors', "*"))
        self.CORS_ORIGINS = cors_origins_str.split(",") if cors_origins_str else []
        self.CORS_ALLOW_CREDENTIALS = os.getenv("CORS_ALLOW_CREDENTIALS", "True").lower() == "true"
        
        # Health check settings
        self.HEALTH_CHECK_TIMEOUT_MS = int(os.getenv("HEALTH_CHECK_TIMEOUT_MS", "100"))
        
        # Data retention settings (GDPR compliance)
        self.DATA_RETENTION_DAYS = int(os.getenv("DATA_RETENTION_DAYS", "90"))
        
        # TLS/SSL settings
        self.TLS_ENABLED = os.getenv("TLS_ENABLED", str(getattr(self, '_default_tls', False))).lower() == "true"
        self.TLS_CERT_FILE = os.getenv("TLS_CERT_FILE")
        self.TLS_KEY_FILE = os.getenv("TLS_KEY_FILE")
    
    def get_database_url(self) -> str:
        """
        Get database connection URL.
        
        Returns:
            Database URL string for connection
        """
        if self.DATABASE_URL:
            return self.DATABASE_URL
        
        password_part = f":{self.DB_PASSWORD}" if self.DB_PASSWORD else ""
        return f"postgresql://{self.DB_USER}{password_part}@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"
    
    def get_redis_url(self) -> str:
        """
        Get Redis connection URL.
        
        Returns:
            Redis URL string for connection
        """
        if self.REDIS_URL:
            return self.REDIS_URL
        
        password_part = f":{self.REDIS_PASSWORD}@" if self.REDIS_PASSWORD else ""
        return f"redis://{password_part}{self.REDIS_HOST}:{self.REDIS_PORT}/{self.REDIS_DB}"
    
    def validate(self) -> List[str]:
        """
        Validate configuration and return list of errors.
        
        Returns:
            List of validation error messages (empty if valid)
        """
        errors = []
        
        # Check required encryption key in production
        if not self.TESTING and not self.DEBUG and not self.ENCRYPTION_KEY:
            errors.append("ENCRYPTION_KEY must be set in production environment")
        
        # Check secret key is not default in production
        if not self.TESTING and not self.DEBUG:
            if self.SECRET_KEY == "dev-secret-key-change-in-production":
                errors.append("SECRET_KEY must be changed from default in production")
        
        # Validate connection pool settings
        if self.DB_MIN_CONNECTIONS > self.DB_MAX_CONNECTIONS:
            errors.append("DB_MIN_CONNECTIONS cannot exceed DB_MAX_CONNECTIONS")
        
        if self.DB_MIN_CONNECTIONS < 1:
            errors.append("DB_MIN_CONNECTIONS must be at least 1")
        
        # Validate bcrypt work factor
        if self.BCRYPT_WORK_FACTOR < 10 or self.BCRYPT_WORK_FACTOR > 31:
            errors.append("BCRYPT_WORK_FACTOR must be between 10 and 31")
        
        # Validate session settings
        if self.SESSION_TTL_HOURS < 1:
            errors.append("SESSION_TTL_HOURS must be at least 1")
        
        # Validate rate limiting
        if self.MAX_LOGIN_ATTEMPTS < 1:
            errors.append("MAX_LOGIN_ATTEMPTS must be at least 1")
        
        return errors


@dataclass
class DevelopmentConfig(Config):
    """
    Development configuration.
    
    Optimized for local development with debug enabled and relaxed security.
    Uses smaller connection pools and shorter timeouts for faster feedback.
    """
    DEBUG: bool = True
    TESTING: bool = False
    
    # Set defaults for development
    _default_min_conn: int = 10
    _default_max_conn: int = 50
    _default_log_level: str = "DEBUG"
    _default_log_format: str = "text"
    _default_cors: str = "*"


@dataclass
class StagingConfig(Config):
    """
    Staging configuration.
    
    Pre-production environment for testing with production-like settings.
    Uses moderate connection pools and security settings similar to production.
    """
    DEBUG: bool = False
    TESTING: bool = False
    
    # Set defaults for staging
    _default_min_conn: int = 50
    _default_max_conn: int = 200
    _default_secure_cookie: bool = True
    _default_tls: bool = True
    _default_log_level: str = "INFO"
    _default_log_format: str = "json"


@dataclass
class ProductionConfig(Config):
    """
    Production configuration.
    
    Optimized for production with maximum security and performance.
    Requires all sensitive values to be set via environment variables.
    """
    DEBUG: bool = False
    TESTING: bool = False
    
    # Set defaults for production
    _default_min_conn: int = 100
    _default_max_conn: int = 500
    _default_secure_cookie: bool = True
    _default_tls: bool = True
    _default_log_level: str = "WARNING"
    _default_log_format: str = "json"
    _default_bcrypt: int = 13
    _default_cors: str = ""


@dataclass
class TestingConfig(Config):
    """
    Testing configuration.
    
    Optimized for running tests with isolated database and minimal resources.
    Uses in-memory or test-specific databases to avoid affecting development data.
    """
    DEBUG: bool = True
    TESTING: bool = True
    
    # Set defaults for testing
    _default_min_conn: int = 5
    _default_max_conn: int = 20
    _default_bcrypt: int = 10
    _default_auth_rate: int = 1000
    _default_api_rate: int = 10000
    _default_log_level: str = "DEBUG"
    _default_log_format: str = "text"
    
    def __post_init__(self):
        """Initialize testing config with test database."""
        super().__post_init__()
        # Override database name for testing if not set
        if "DB_NAME" not in os.environ:
            self.DB_NAME = "sugandhsetu_test"
        # Override session TTL for faster tests
        if "SESSION_TTL_HOURS" not in os.environ:
            self.SESSION_TTL_HOURS = 1


# Configuration mapping
config_map = {
    "development": DevelopmentConfig,
    "staging": StagingConfig,
    "production": ProductionConfig,
    "testing": TestingConfig,
}


def get_config(env: str = None) -> Config:
    """
    Get configuration instance based on environment.
    
    The environment is determined by the FLASK_ENV or APP_ENV environment variable.
    If not set, defaults to 'development'.
    
    Args:
        env: Environment name (development, staging, production, testing).
             If None, reads from FLASK_ENV or APP_ENV environment variable.
        
    Returns:
        Configuration instance for the specified environment
        
    Raises:
        ValueError: If configuration validation fails
        
    Example:
        >>> config = get_config('production')
        >>> print(config.DB_HOST)
        'localhost'
    """
    if env is None:
        env = os.getenv("FLASK_ENV") or os.getenv("APP_ENV") or "development"
    
    config_class = config_map.get(env, DevelopmentConfig)
    config = config_class()
    
    # Validate configuration
    errors = config.validate()
    if errors:
        error_msg = "Configuration validation failed:\n" + "\n".join(f"  - {err}" for err in errors)
        raise ValueError(error_msg)
    
    return config
