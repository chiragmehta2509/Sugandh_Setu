"""
Database configuration module.
"""

from dataclasses import dataclass
from typing import Optional


@dataclass
class DatabaseConfig:
    """Configuration for database connection pool."""
    
    host: str
    port: int
    database: str
    username: str
    password: str
    min_connections: int = 100
    max_connections: int = 500
    connection_timeout_ms: int = 50
    max_connection_lifetime_minutes: int = 30
    health_check_interval_seconds: int = 30
    pool_utilization_warning_threshold: float = 0.8
    retry_attempts: int = 3
    retry_backoff_ms: list = None
    
    def __post_init__(self):
        """Initialize default retry backoff delays."""
        if self.retry_backoff_ms is None:
            self.retry_backoff_ms = [100, 200, 400]
