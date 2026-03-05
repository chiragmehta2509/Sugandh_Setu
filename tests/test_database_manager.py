"""
Unit tests for DatabaseManager and DatabaseConfig.
"""

import pytest
import time
from unittest.mock import Mock, patch, MagicMock
from psycopg2 import extensions

from core_module.database import (
    DatabaseManager,
    DatabaseConfig,
    ConnectionTimeoutError,
    TransactionError,
    QueryExecutionError,
    ConnectionPoolExhaustedError,
    QueryResult,
    HealthStatus
)


class TestDatabaseConfig:
    """Tests for DatabaseConfig dataclass."""
    
    def test_database_config_initialization(self):
        """Test DatabaseConfig initialization with required fields."""
        config = DatabaseConfig(
            host="localhost",
            port=5432,
            database="testdb",
            username="testuser",
            password="testpass"
        )
        
        assert config.host == "localhost"
        assert config.port == 5432
        assert config.database == "testdb"
        assert config.username == "testuser"
        assert config.password == "testpass"
        assert config.min_connections == 100
        assert config.max_connections == 500
        assert config.connection_timeout_ms == 50
        assert config.max_connection_lifetime_minutes == 30
        assert config.health_check_interval_seconds == 30
        assert config.pool_utilization_warning_threshold == 0.8
        assert config.retry_attempts == 3
        assert config.retry_backoff_ms == [100, 200, 400]
    
    def test_database_config_custom_values(self):
        """Test DatabaseConfig with custom values."""
        config = DatabaseConfig(
            host="db.example.com",
            port=5433,
            database="proddb",
            username="admin",
            password="secret",
            min_connections=200,
            max_connections=1000,
            connection_timeout_ms=100,
            retry_attempts=5
        )
        
        assert config.min_connections == 200
        assert config.max_connections == 1000
        assert config.connection_timeout_ms == 100
        assert config.retry_attempts == 5
    
    def test_database_config_retry_backoff_default(self):
        """Test that retry_backoff_ms is initialized with defaults."""
        config = DatabaseConfig(
            host="localhost",
            port=5432,
            database="testdb",
            username="user",
            password="pass"
        )
        
        assert config.retry_backoff_ms == [100, 200, 400]


class TestDatabaseManager:
    """Tests for DatabaseManager."""
    
    @pytest.fixture
    def config(self):
        """Create a test database configuration."""
        return DatabaseConfig(
            host="localhost",
            port=5432,
            database="testdb",
            username="testuser",
            password="testpass",
            min_connections=2,
            max_connections=5,
            health_check_interval_seconds=60  # Long interval to avoid interference
        )
    
    @patch('core_module.database.manager.pool.ThreadedConnectionPool')
    def test_database_manager_initialization(self, mock_pool_class, config):
        """Test DatabaseManager initialization."""
        mock_pool = Mock()
        mock_pool_class.return_value = mock_pool
        
        manager = DatabaseManager(config)
        
        # Verify pool was created with correct parameters
        mock_pool_class.assert_called_once()
        call_kwargs = mock_pool_class.call_args[1]
        assert call_kwargs['minconn'] == 2
        assert call_kwargs['maxconn'] == 5
        assert call_kwargs['host'] == "localhost"
        assert call_kwargs['port'] == 5432
        assert call_kwargs['database'] == "testdb"
        assert call_kwargs['user'] == "testuser"
        assert call_kwargs['password'] == "testpass"
        
        # Clean up
        manager._stop_health_check.set()
        manager.close()
    
    @patch('core_module.database.manager.pool.ThreadedConnectionPool')
    def test_get_connection_success(self, mock_pool_class, config):
        """Test successful connection acquisition."""
        mock_pool = Mock()
        mock_conn = Mock()
        mock_pool.getconn.return_value = mock_conn
        mock_pool_class.return_value = mock_pool
        
        manager = DatabaseManager(config)
        
        # Stop health check to avoid interference
        manager._stop_health_check.set()
        
        conn = manager.get_connection(timeout_ms=50)
        
        assert conn == mock_conn
        
        # Clean up
        manager.close()
    
    @patch('core_module.database.manager.pool.ThreadedConnectionPool')
    def test_get_connection_timeout(self, mock_pool_class, config):
        """Test connection timeout error."""
        mock_pool = Mock()
        # Return None to simulate pool exhaustion
        mock_pool.getconn.return_value = None
        mock_pool_class.return_value = mock_pool
        
        manager = DatabaseManager(config)
        
        # Stop health check to avoid interference
        manager._stop_health_check.set()
        
        with pytest.raises((ConnectionPoolExhaustedError, ConnectionTimeoutError)) as exc_info:
            manager.get_connection(timeout_ms=50)
        
        # Verify error code is included if it's ConnectionTimeoutError
        if isinstance(exc_info.value, ConnectionTimeoutError):
            assert exc_info.value.error_code == "DB-001"
            assert "DB-001" in str(exc_info.value)
        
        # Clean up
        manager.close()
    
    @patch('core_module.database.manager.pool.ThreadedConnectionPool')
    @patch('core_module.database.manager.threading.Thread')
    def test_connection_retry_with_exponential_backoff(self, mock_thread_class, mock_pool_class, config):
        """Test connection retry with exponential backoff delays."""
        mock_pool = Mock()
        # Fail all attempts to test retry logic
        mock_pool.getconn.side_effect = Exception("Connection failed")
        mock_pool_class.return_value = mock_pool
        
        # Mock the thread to prevent health check from running
        mock_thread = Mock()
        mock_thread_class.return_value = mock_thread
        
        manager = DatabaseManager(config)
        
        start_time = time.time()
        
        with pytest.raises(ConnectionTimeoutError) as exc_info:
            manager.get_connection(timeout_ms=1000)
        
        elapsed_ms = (time.time() - start_time) * 1000
        
        # Verify error code
        assert exc_info.value.error_code == "DB-001"
        assert "DB-001" in str(exc_info.value)
        
        # Verify 3 attempts were made
        assert mock_pool.getconn.call_count == 3, f"Expected 3 attempts, got {mock_pool.getconn.call_count}"
        
        # Verify exponential backoff delays were applied (100ms + 200ms = 300ms minimum)
        # Allow some tolerance for execution time
        assert elapsed_ms >= 300, f"Expected at least 300ms delay, got {elapsed_ms}ms"
        
        # Clean up
        manager._stop_health_check.set()
        manager.close()
    
    @patch('core_module.database.manager.pool.ThreadedConnectionPool')
    def test_get_connection_with_retry(self, mock_pool_class, config):
        """Test connection acquisition with retry logic."""
        mock_pool = Mock()
        mock_conn = Mock()
        # Fail first two attempts, succeed on third
        mock_pool.getconn.side_effect = [Exception("Connection failed"), Exception("Connection failed"), mock_conn]
        mock_pool_class.return_value = mock_pool
        
        manager = DatabaseManager(config)
        
        # Stop health check to avoid interference
        manager._stop_health_check.set()
        
        conn = manager.get_connection(timeout_ms=1000)
        
        assert conn == mock_conn
        assert mock_pool.getconn.call_count >= 3
        
        # Clean up
        manager.close()
    
    @patch('core_module.database.manager.pool.ThreadedConnectionPool')
    def test_execute_query_success(self, mock_pool_class, config):
        """Test successful query execution."""
        mock_pool = Mock()
        mock_conn = Mock()
        mock_cursor = Mock()
        
        # Setup mock cursor
        mock_cursor.description = [('id',), ('name',)]
        mock_cursor.fetchall.return_value = [
            {'id': 1, 'name': 'Test1'},
            {'id': 2, 'name': 'Test2'}
        ]
        mock_cursor.rowcount = 2
        
        mock_conn.cursor.return_value = mock_cursor
        mock_pool.getconn.return_value = mock_conn
        mock_pool_class.return_value = mock_pool
        
        manager = DatabaseManager(config)
        
        # Stop health check to avoid interference
        manager._stop_health_check.set()
        
        result = manager.execute_query("SELECT * FROM test", params={'id': 1})
        
        assert isinstance(result, QueryResult)
        assert result.rowcount == 2
        assert len(result.rows) == 2
        assert result.execution_time_ms >= 0
        
        mock_conn.commit.assert_called_once()
        
        # Clean up
        manager.close()
    
    @patch('core_module.database.manager.pool.ThreadedConnectionPool')
    def test_execute_query_failure(self, mock_pool_class, config):
        """Test query execution failure."""
        mock_pool = Mock()
        mock_conn = Mock()
        mock_cursor = Mock()
        
        mock_cursor.execute.side_effect = Exception("Query failed")
        mock_conn.cursor.return_value = mock_cursor
        mock_pool.getconn.return_value = mock_conn
        mock_pool_class.return_value = mock_pool
        
        manager = DatabaseManager(config)
        
        with pytest.raises(QueryExecutionError):
            manager.execute_query("SELECT * FROM test")
        
        mock_conn.rollback.assert_called_once()
        
        # Clean up
        manager._stop_health_check.set()
        manager.close()
    
    @patch('core_module.database.manager.pool.ThreadedConnectionPool')
    def test_health_check(self, mock_pool_class, config):
        """Test health check functionality."""
        mock_pool = Mock()
        mock_conn = Mock()
        mock_cursor = Mock()
        
        mock_conn.cursor.return_value = mock_cursor
        mock_pool.getconn.return_value = mock_conn
        mock_pool_class.return_value = mock_pool
        
        manager = DatabaseManager(config)
        
        health = manager.health_check()
        
        assert isinstance(health, HealthStatus)
        assert health.status in ['healthy', 'degraded', 'unhealthy']
        assert health.total_connections == config.max_connections
        assert health.response_time_ms >= 0
        
        # Clean up
        manager._stop_health_check.set()
        manager.close()
    
    @patch('core_module.database.manager.pool.ThreadedConnectionPool')
    def test_context_manager(self, mock_pool_class, config):
        """Test DatabaseManager as context manager."""
        mock_pool = Mock()
        mock_pool_class.return_value = mock_pool
        
        with DatabaseManager(config) as manager:
            assert manager is not None
            assert manager._pool == mock_pool
        
        # Verify close was called
        mock_pool.closeall.assert_called_once()
    
    @patch('core_module.database.manager.pool.ThreadedConnectionPool')
    def test_connection_context_manager(self, mock_pool_class, config):
        """Test connection context manager."""
        mock_pool = Mock()
        mock_conn = Mock()
        mock_pool.getconn.return_value = mock_conn
        mock_pool_class.return_value = mock_pool
        
        manager = DatabaseManager(config)
        
        # Stop health check to avoid interference
        manager._stop_health_check.set()
        
        with manager.connection() as conn:
            assert conn == mock_conn
        
        # Verify connection was returned to pool at least once
        assert mock_pool.putconn.called
        
        # Clean up
        manager.close()


class TestTransaction:
    """Tests for Transaction class."""
    
    @patch('core_module.database.manager.pool.ThreadedConnectionPool')
    def test_transaction_commit(self, mock_pool_class):
        """Test transaction commit."""
        config = DatabaseConfig(
            host="localhost",
            port=5432,
            database="testdb",
            username="user",
            password="pass",
            health_check_interval_seconds=60
        )
        
        mock_pool = Mock()
        mock_conn = Mock()
        mock_pool.getconn.return_value = mock_conn
        mock_pool_class.return_value = mock_pool
        
        manager = DatabaseManager(config)
        
        with manager.begin_transaction() as txn:
            assert txn._active
        
        mock_conn.commit.assert_called_once()
        
        # Clean up
        manager._stop_health_check.set()
        manager.close()
    
    @patch('core_module.database.manager.pool.ThreadedConnectionPool')
    def test_transaction_rollback_on_exception(self, mock_pool_class):
        """Test transaction rollback on exception."""
        config = DatabaseConfig(
            host="localhost",
            port=5432,
            database="testdb",
            username="user",
            password="pass",
            health_check_interval_seconds=60
        )
        
        mock_pool = Mock()
        mock_conn = Mock()
        mock_pool.getconn.return_value = mock_conn
        mock_pool_class.return_value = mock_pool
        
        manager = DatabaseManager(config)
        
        try:
            with manager.begin_transaction() as txn:
                raise ValueError("Test error")
        except ValueError:
            pass
        
        mock_conn.rollback.assert_called_once()
        
        # Clean up
        manager._stop_health_check.set()
        manager.close()


if __name__ == "__main__":
    pytest.main([__file__, "-v"])



class TestDatabaseManagerEncryption:
    """Tests for DatabaseManager encryption functionality."""
    
    @pytest.fixture
    def config(self):
        """Create test database configuration."""
        return DatabaseConfig(
            host="localhost",
            port=5432,
            database="testdb",
            username="testuser",
            password="testpass",
            min_connections=10,
            max_connections=50
        )
    
    @patch('core_module.database.manager.pool.ThreadedConnectionPool')
    def test_set_encryption_key(self, mock_pool_class, config):
        """Test setting encryption key."""
        from core_module.database.encryption import EncryptionService
        
        mock_pool = Mock()
        mock_pool_class.return_value = mock_pool
        
        manager = DatabaseManager(config)
        manager._stop_health_check.set()
        
        key = EncryptionService.generate_key()
        manager.set_encryption_key(key)
        
        assert manager._encryption_service is not None
    
    @patch('core_module.database.manager.pool.ThreadedConnectionPool')
    def test_encrypt_data_without_key_raises_error(self, mock_pool_class, config):
        """Test encrypting data without setting key raises error."""
        mock_pool = Mock()
        mock_pool_class.return_value = mock_pool
        
        manager = DatabaseManager(config)
        manager._stop_health_check.set()
        
        with pytest.raises(RuntimeError, match="Encryption service not configured"):
            manager.encrypt_data(b"test data")
    
    @patch('core_module.database.manager.pool.ThreadedConnectionPool')
    def test_decrypt_data_without_key_raises_error(self, mock_pool_class, config):
        """Test decrypting data without setting key raises error."""
        mock_pool = Mock()
        mock_pool_class.return_value = mock_pool
        
        manager = DatabaseManager(config)
        manager._stop_health_check.set()
        
        with pytest.raises(RuntimeError, match="Encryption service not configured"):
            manager.decrypt_data(b"nonce" * 2, b"ciphertext")
    
    @patch('core_module.database.manager.pool.ThreadedConnectionPool')
    def test_encrypt_data_success(self, mock_pool_class, config):
        """Test successful data encryption."""
        from core_module.database.encryption import EncryptionService
        
        mock_pool = Mock()
        mock_pool_class.return_value = mock_pool
        
        manager = DatabaseManager(config)
        manager._stop_health_check.set()
        
        key = EncryptionService.generate_key()
        manager.set_encryption_key(key)
        
        plaintext = b"sensitive data"
        nonce, ciphertext = manager.encrypt_data(plaintext)
        
        assert isinstance(nonce, bytes)
        assert isinstance(ciphertext, bytes)
        assert len(nonce) == 12
        assert len(ciphertext) > len(plaintext)
    
    @patch('core_module.database.manager.pool.ThreadedConnectionPool')
    def test_decrypt_data_success(self, mock_pool_class, config):
        """Test successful data decryption."""
        from core_module.database.encryption import EncryptionService
        
        mock_pool = Mock()
        mock_pool_class.return_value = mock_pool
        
        manager = DatabaseManager(config)
        manager._stop_health_check.set()
        
        key = EncryptionService.generate_key()
        manager.set_encryption_key(key)
        
        plaintext = b"sensitive data"
        nonce, ciphertext = manager.encrypt_data(plaintext)
        decrypted = manager.decrypt_data(nonce, ciphertext)
        
        assert decrypted == plaintext
    
    @patch('core_module.database.manager.pool.ThreadedConnectionPool')
    def test_encrypt_decrypt_round_trip(self, mock_pool_class, config):
        """Test encrypt/decrypt round trip preserves data."""
        from core_module.database.encryption import EncryptionService
        
        mock_pool = Mock()
        mock_pool_class.return_value = mock_pool
        
        manager = DatabaseManager(config)
        manager._stop_health_check.set()
        
        key = EncryptionService.generate_key()
        manager.set_encryption_key(key)
        
        test_data = [
            b"simple text",
            b"",
            b"x" * 1000,
            "Unicode: 世界 🌍".encode('utf-8')
        ]
        
        for plaintext in test_data:
            nonce, ciphertext = manager.encrypt_data(plaintext)
            decrypted = manager.decrypt_data(nonce, ciphertext)
            assert decrypted == plaintext
