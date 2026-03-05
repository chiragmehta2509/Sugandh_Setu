"""
Database manager for connection pooling and transaction management.
"""

import time
import logging
import threading
from dataclasses import dataclass
from typing import Optional, Any, Dict, List, Tuple
from contextlib import contextmanager
from datetime import datetime, timedelta

import psycopg2
from psycopg2 import pool, extensions
from psycopg2.extras import RealDictCursor

from core_module.database.config import DatabaseConfig
from core_module.database.encryption import EncryptionService


# Configure logging
logger = logging.getLogger(__name__)


# Custom exceptions
class ConnectionTimeoutError(Exception):
    """Raised when connection cannot be acquired within timeout."""
    
    def __init__(self, message: str, error_code: str = "DB-001"):
        """
        Initialize ConnectionTimeoutError.
        
        Args:
            message: Error message
            error_code: Error code (default: DB-001)
        """
        self.error_code = error_code
        super().__init__(f"[{error_code}] {message}")


class TransactionError(Exception):
    """Raised when transaction commit/rollback fails."""
    pass


class QueryExecutionError(Exception):
    """Raised when query execution fails."""
    pass


class ConnectionPoolExhaustedError(Exception):
    """Raised when pool reaches maximum capacity."""
    pass


# Data classes for results
@dataclass
class QueryResult:
    """Result of a database query."""
    rows: List[Dict[str, Any]]
    rowcount: int
    execution_time_ms: float


@dataclass
class HealthStatus:
    """Health status of the connection pool."""
    status: str  # 'healthy', 'degraded', 'unhealthy'
    active_connections: int
    idle_connections: int
    total_connections: int
    pool_utilization: float
    response_time_ms: float
    timestamp: datetime


class Transaction:
    """
    Database transaction with commit/rollback support.
    """
    
    def __init__(self, connection, isolation_level=extensions.ISOLATION_LEVEL_READ_COMMITTED):
        """
        Initialize transaction.
        
        Args:
            connection: Database connection
            isolation_level: Transaction isolation level
        """
        self.connection = connection
        self.isolation_level = isolation_level
        self._savepoints = []
        self._active = False
        
    def __enter__(self):
        """Start transaction context."""
        self.connection.set_isolation_level(self.isolation_level)
        self._active = True
        return self
        
    def __exit__(self, exc_type, exc_val, exc_tb):
        """End transaction context."""
        if exc_type is not None:
            self.rollback()
        else:
            self.commit()
        self._active = False
        return False
    
    def commit(self) -> None:
        """Commit all changes atomically."""
        try:
            if self._active:
                self.connection.commit()
                logger.debug("Transaction committed successfully")
        except Exception as e:
            logger.error(f"Transaction commit failed: {e}")
            raise TransactionError(f"Failed to commit transaction: {e}")
    
    def rollback(self) -> None:
        """Rollback all changes."""
        try:
            if self._active:
                self.connection.rollback()
                logger.debug("Transaction rolled back")
        except Exception as e:
            logger.error(f"Transaction rollback failed: {e}")
            raise TransactionError(f"Failed to rollback transaction: {e}")
    
    def savepoint(self, name: str):
        """
        Create a savepoint for nested transactions.
        
        Args:
            name: Savepoint name
            
        Returns:
            Savepoint object
        """
        cursor = self.connection.cursor()
        cursor.execute(f"SAVEPOINT {name}")
        self._savepoints.append(name)
        return Savepoint(self.connection, name)
    
    def execute(self, query: str, params: dict = None) -> QueryResult:
        """
        Execute query within transaction context.
        
        Args:
            query: SQL query string
            params: Query parameters
            
        Returns:
            QueryResult object
        """
        start_time = time.time()
        cursor = self.connection.cursor(cursor_factory=RealDictCursor)
        
        try:
            cursor.execute(query, params or {})
            rows = cursor.fetchall() if cursor.description else []
            execution_time_ms = (time.time() - start_time) * 1000
            
            # Log slow queries
            if execution_time_ms > 5000:
                logger.warning(f"Slow query detected ({execution_time_ms:.2f}ms): {query[:100]}")
            
            return QueryResult(
                rows=[dict(row) for row in rows],
                rowcount=cursor.rowcount,
                execution_time_ms=execution_time_ms
            )
        except Exception as e:
            logger.error(f"Query execution failed: {e}")
            raise QueryExecutionError(f"Failed to execute query: {e}")
        finally:
            cursor.close()


class Savepoint:
    """Savepoint for nested transactions."""
    
    def __init__(self, connection, name: str):
        self.connection = connection
        self.name = name
    
    def rollback_to(self):
        """Rollback to this savepoint."""
        cursor = self.connection.cursor()
        cursor.execute(f"ROLLBACK TO SAVEPOINT {self.name}")
        cursor.close()
    
    def release(self):
        """Release this savepoint."""
        cursor = self.connection.cursor()
        cursor.execute(f"RELEASE SAVEPOINT {self.name}")
        cursor.close()


class DatabaseManager:
    """
    Manages database connections and transactions.
    
    Provides connection pooling, automatic retry logic, health monitoring,
    and transaction management with READ_COMMITTED isolation.
    """
    
    def __init__(self, config: DatabaseConfig):
        """
        Initialize database manager with configuration.
        
        Args:
            config: DatabaseConfig instance with connection settings
        """
        self.config = config
        self._pool = None
        self._health_check_thread = None
        self._stop_health_check = threading.Event()
        self._lock = threading.Lock()
        self._encryption_service = None
        self._active_connections = 0  # Track active connections
        self._connection_lock = threading.Lock()  # Lock for connection tracking
        self._initialize_pool()
        self._start_health_monitoring()
        
        logger.info(f"DatabaseManager initialized with pool size {config.min_connections}-{config.max_connections}")
    
    def _initialize_pool(self):
        """Initialize the connection pool."""
        try:
            self._pool = pool.ThreadedConnectionPool(
                minconn=self.config.min_connections,
                maxconn=self.config.max_connections,
                host=self.config.host,
                port=self.config.port,
                database=self.config.database,
                user=self.config.username,
                password=self.config.password,
                connect_timeout=self.config.connection_timeout_ms // 1000 or 1,
                options=f'-c statement_timeout={self.config.connection_timeout_ms}'
            )
            logger.info("Connection pool initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize connection pool: {e}")
            raise
    
    def _start_health_monitoring(self):
        """Start background health check thread."""
        self._health_check_thread = threading.Thread(
            target=self._health_check_loop,
            daemon=True
        )
        self._health_check_thread.start()
        logger.info("Health monitoring started")
    
    def _health_check_loop(self):
        """Background loop for health checks."""
        while not self._stop_health_check.is_set():
            try:
                health = self.health_check()
                
                # Log warning if pool utilization exceeds threshold
                if health.pool_utilization > self.config.pool_utilization_warning_threshold:
                    logger.warning(
                        f"Pool utilization warning: {health.pool_utilization:.2%} "
                        f"(threshold: {self.config.pool_utilization_warning_threshold:.2%}), "
                        f"active={health.active_connections}, "
                        f"idle={health.idle_connections}, "
                        f"total={health.total_connections}, "
                        f"response_time={health.response_time_ms:.2f}ms"
                    )
                
                # Log pool metrics at INFO level periodically
                logger.info(
                    f"Pool metrics: utilization={health.pool_utilization:.2%}, "
                    f"active={health.active_connections}, "
                    f"idle={health.idle_connections}, "
                    f"status={health.status}"
                )
                
                # Test idle connections
                self._test_idle_connections()
                
            except Exception as e:
                logger.error(f"Health check failed: {e}")
            
            # Wait for next interval
            self._stop_health_check.wait(self.config.health_check_interval_seconds)
    
    def _test_idle_connections(self):
        """Test idle connections to ensure they're still valid."""
        # This is a simplified implementation
        # In production, you might want to track connection ages and test them
        pass
    
    def get_connection(self, timeout_ms: int = 50):
        """
        Acquire a connection from the pool.
        
        Args:
            timeout_ms: Maximum time to wait for connection
            
        Returns:
            Database connection object
            
        Raises:
            ConnectionTimeoutError: If connection cannot be acquired within timeout
            ConnectionPoolExhaustedError: If pool is exhausted
        """
        timeout_seconds = timeout_ms / 1000.0
        start_time = time.time()
        last_exception = None
        
        for attempt in range(self.config.retry_attempts):
            try:
                # Try to get connection from pool
                conn = self._pool.getconn()
                
                if conn is None:
                    raise ConnectionPoolExhaustedError("Connection pool exhausted")
                
                # Check if we're within timeout
                elapsed = (time.time() - start_time) * 1000
                if elapsed > timeout_ms:
                    self._pool.putconn(conn)
                    raise ConnectionTimeoutError(
                        f"Connection acquisition exceeded timeout ({elapsed:.2f}ms > {timeout_ms}ms)"
                    )
                
                # Track active connection only after successful acquisition
                with self._connection_lock:
                    self._active_connections += 1
                
                logger.debug(f"Connection acquired (active: {self._active_connections}/{self.config.max_connections})")
                return conn
                
            except Exception as e:
                last_exception = e
                
                # If not the last attempt, wait with exponential backoff
                if attempt < self.config.retry_attempts - 1:
                    backoff_ms = self.config.retry_backoff_ms[attempt]
                    time.sleep(backoff_ms / 1000.0)
                    logger.debug(f"Connection attempt {attempt + 1} failed, retrying after {backoff_ms}ms")
        
        # All retries exhausted
        logger.error(f"Failed to acquire connection after {self.config.retry_attempts} attempts")
        raise ConnectionTimeoutError(f"Failed to acquire connection: {last_exception}")
    
    def return_connection(self, conn):
        """
        Return a connection to the pool.
        
        Args:
            conn: Connection to return
        """
        if conn:
            self._pool.putconn(conn)
            # Track connection return
            with self._connection_lock:
                self._active_connections = max(0, self._active_connections - 1)
            logger.debug(f"Connection returned (active: {self._active_connections}/{self.config.max_connections})")
    
    @contextmanager
    def connection(self, timeout_ms: int = 50):
        """
        Context manager for connection handling.
        
        Args:
            timeout_ms: Connection timeout in milliseconds
            
        Yields:
            Database connection
        """
        conn = self.get_connection(timeout_ms)
        try:
            yield conn
        finally:
            self.return_connection(conn)
    
    def begin_transaction(self, isolation_level=extensions.ISOLATION_LEVEL_READ_COMMITTED) -> Transaction:
        """
        Start a new database transaction.
        
        Args:
            isolation_level: Transaction isolation level (default: READ_COMMITTED)
            
        Returns:
            Transaction object
        """
        conn = self.get_connection()
        return Transaction(conn, isolation_level)
    
    def execute_query(self, query: str, params: dict = None, timeout_ms: int = 50) -> QueryResult:
        """
        Execute a query with parameters.
        
        Args:
            query: SQL query string
            params: Query parameters
            timeout_ms: Query timeout in milliseconds
            
        Returns:
            Query result object
            
        Raises:
            QueryExecutionError: If query execution fails
        """
        start_time = time.time()
        
        with self.connection(timeout_ms) as conn:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            
            try:
                cursor.execute(query, params or {})
                conn.commit()
                
                rows = cursor.fetchall() if cursor.description else []
                execution_time_ms = (time.time() - start_time) * 1000
                
                # Log slow queries
                if execution_time_ms > 5000:
                    logger.warning(f"Slow query detected ({execution_time_ms:.2f}ms): {query[:100]}")
                
                return QueryResult(
                    rows=[dict(row) for row in rows],
                    rowcount=cursor.rowcount,
                    execution_time_ms=execution_time_ms
                )
            except Exception as e:
                conn.rollback()
                logger.error(f"Query execution failed: {e}")
                raise QueryExecutionError(f"Failed to execute query: {e}")
            finally:
                cursor.close()
    
    def health_check(self) -> HealthStatus:
        """
        Check connection pool health.
        
        Returns:
            HealthStatus object with pool metrics
        """
        start_time = time.time()
        
        try:
            # Test connection by executing simple query
            with self.connection(timeout_ms=100) as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT 1")
                cursor.close()
            
            response_time_ms = (time.time() - start_time) * 1000
            
            # Get pool statistics with accurate tracking
            with self._connection_lock:
                active_connections = self._active_connections
            
            total_connections = self.config.max_connections
            idle_connections = total_connections - active_connections
            pool_utilization = active_connections / total_connections if total_connections > 0 else 0.0
            
            # Determine health status
            status = 'healthy'
            if pool_utilization > 0.9:
                status = 'degraded'
                logger.warning(f"Pool utilization critical: {pool_utilization:.2%}")
            elif pool_utilization >= self.config.pool_utilization_warning_threshold:
                status = 'degraded'
                logger.warning(f"Pool utilization high: {pool_utilization:.2%}")
            elif response_time_ms > 100:
                status = 'degraded'
                logger.warning(f"Health check response time high: {response_time_ms:.2f}ms")
            
            health_status = HealthStatus(
                status=status,
                active_connections=active_connections,
                idle_connections=idle_connections,
                total_connections=total_connections,
                pool_utilization=pool_utilization,
                response_time_ms=response_time_ms,
                timestamp=datetime.utcnow()
            )
            
            logger.info(
                f"Health check: status={status}, "
                f"utilization={pool_utilization:.2%} ({active_connections}/{total_connections}), "
                f"response_time={response_time_ms:.2f}ms"
            )
            
            return health_status
            
        except Exception as e:
            logger.error(f"Health check failed: {e}")
            return HealthStatus(
                status='unhealthy',
                active_connections=0,
                idle_connections=0,
                total_connections=self.config.max_connections,
                pool_utilization=0.0,
                response_time_ms=-1,
                timestamp=datetime.utcnow()
            )
    
    def close(self):
        """Gracefully close all connections in the pool."""
        logger.info("Closing database connection pool")
        
        # Stop health check thread
        self._stop_health_check.set()
        if self._health_check_thread:
            self._health_check_thread.join(timeout=5)
        
        # Close all connections
        if self._pool:
            self._pool.closeall()
            logger.info("All connections closed")
    
    def set_encryption_key(self, key: bytes):
        """
        Set the encryption key for data at rest encryption.
        
        Args:
            key: 32-byte (256-bit) encryption key
            
        Raises:
            ValueError: If key is not 32 bytes
        """
        self._encryption_service = EncryptionService(key)
        logger.info("Encryption service configured for data at rest")
    
    def encrypt_data(self, plaintext: bytes) -> Tuple[bytes, bytes]:
        """
        Encrypt sensitive data for storage.
        
        Args:
            plaintext: Data to encrypt
            
        Returns:
            Tuple of (nonce, ciphertext)
            
        Raises:
            RuntimeError: If encryption service is not configured
        """
        if self._encryption_service is None:
            raise RuntimeError("Encryption service not configured. Call set_encryption_key() first.")
        
        return self._encryption_service.encrypt(plaintext)
    
    def decrypt_data(self, nonce: bytes, ciphertext: bytes) -> bytes:
        """
        Decrypt sensitive data from storage.
        
        Args:
            nonce: 12-byte nonce used during encryption
            ciphertext: Encrypted data
            
        Returns:
            Decrypted plaintext data
            
        Raises:
            RuntimeError: If encryption service is not configured
        """
        if self._encryption_service is None:
            raise RuntimeError("Encryption service not configured. Call set_encryption_key() first.")
        
        return self._encryption_service.decrypt(nonce, ciphertext)
    
    def __enter__(self):
        """Context manager entry."""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.close()
        return False
