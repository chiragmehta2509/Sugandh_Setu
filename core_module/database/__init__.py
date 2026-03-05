"""
Database module for connection management and transaction handling.
"""

from core_module.database.manager import (
    DatabaseManager,
    Transaction,
    Savepoint,
    ConnectionTimeoutError,
    TransactionError,
    QueryExecutionError,
    ConnectionPoolExhaustedError,
    QueryResult,
    HealthStatus
)
from core_module.database.config import DatabaseConfig
from core_module.database.encryption import EncryptionService

__all__ = [
    "DatabaseManager",
    "DatabaseConfig",
    "EncryptionService",
    "Transaction",
    "Savepoint",
    "ConnectionTimeoutError",
    "TransactionError",
    "QueryExecutionError",
    "ConnectionPoolExhaustedError",
    "QueryResult",
    "HealthStatus"
]
