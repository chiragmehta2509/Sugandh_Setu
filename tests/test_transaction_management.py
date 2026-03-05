"""
Comprehensive tests for transaction management functionality.
Tests for Task 2.7: Implement transaction management
"""

import pytest
import time
from unittest.mock import Mock, patch, MagicMock, call
from psycopg2 import extensions

from core_module.database import (
    DatabaseManager,
    DatabaseConfig,
    Transaction,
    TransactionError,
    QueryExecutionError,
    QueryResult
)


class TestTransactionManagement:
    """Comprehensive tests for transaction management."""
    
    @pytest.fixture
    def config(self):
        """Create test database configuration."""
        return DatabaseConfig(
            host="localhost",
            port=5432,
            database="testdb",
            username="testuser",
            password="testpass",
            min_connections=2,
            max_connections=5,
            health_check_interval_seconds=60
        )
    
    @patch('core_module.database.manager.pool.ThreadedConnectionPool')
    def test_transaction_class_initialization(self, mock_pool_class, config):
        """Test Transaction class initialization with READ_COMMITTED isolation."""
        mock_pool = Mock()
        mock_conn = Mock()
        mock_pool.getconn.return_value = mock_conn
        mock_pool_class.return_value = mock_pool
        
        manager = DatabaseManager(config)
        manager._stop_health_check.set()
        
        # Create transaction
        txn = Transaction(mock_conn, extensions.ISOLATION_LEVEL_READ_COMMITTED)
        
        assert txn.connection == mock_conn
        assert txn.isolation_level == extensions.ISOLATION_LEVEL_READ_COMMITTED
        assert txn._savepoints == []
        assert txn._active == False
        
        manager.close()
    
    @patch('core_module.database.manager.pool.ThreadedConnectionPool')
    def test_begin_transaction_with_read_committed_isolation(self, mock_pool_class, config):
        """Test begin_transaction() creates transaction with READ_COMMITTED isolation."""
        mock_pool = Mock()
        mock_conn = Mock()
        mock_pool.getconn.return_value = mock_conn
        mock_pool_class.return_value = mock_pool
        
        manager = DatabaseManager(config)
        manager._stop_health_check.set()
        
        # Begin transaction
        txn = manager.begin_transaction()
        
        assert isinstance(txn, Transaction)
        assert txn.isolation_level == extensions.ISOLATION_LEVEL_READ_COMMITTED
        assert txn.connection == mock_conn
        
        manager.close()
    
    @patch('core_module.database.manager.pool.ThreadedConnectionPool')
    def test_transaction_commit_method(self, mock_pool_class, config):
        """Test Transaction.commit() method commits changes atomically."""
        mock_pool = Mock()
        mock_conn = Mock()
        mock_pool.getconn.return_value = mock_conn
        mock_pool_class.return_value = mock_pool
        
        manager = DatabaseManager(config)
        manager._stop_health_check.set()
        
        # Create and use transaction
        with manager.begin_transaction() as txn:
            assert txn._active == True
            # Transaction should commit on exit
        
        # Verify commit was called
        mock_conn.commit.assert_called_once()
        
        manager.close()
    
    @patch('core_module.database.manager.pool.ThreadedConnectionPool')
    def test_transaction_rollback_method(self, mock_pool_class, config):
        """Test Transaction.rollback() method rolls back changes."""
        mock_pool = Mock()
        mock_conn = Mock()
        mock_pool.getconn.return_value = mock_conn
        mock_pool_class.return_value = mock_pool
        
        manager = DatabaseManager(config)
        manager._stop_health_check.set()
        
        # Create transaction and force rollback
        try:
            with manager.begin_transaction() as txn:
                assert txn._active == True
                raise ValueError("Force rollback")
        except ValueError:
            pass
        
        # Verify rollback was called
        mock_conn.rollback.assert_called_once()
        
        manager.close()
    
    @patch('core_module.database.manager.pool.ThreadedConnectionPool')
    def test_transaction_savepoint_method(self, mock_pool_class, config):
        """Test Transaction.savepoint() creates savepoints for nested transactions."""
        mock_pool = Mock()
        mock_conn = Mock()
        mock_cursor = Mock()
        mock_conn.cursor.return_value = mock_cursor
        mock_pool.getconn.return_value = mock_conn
        mock_pool_class.return_value = mock_pool
        
        manager = DatabaseManager(config)
        manager._stop_health_check.set()
        
        with manager.begin_transaction() as txn:
            # Create savepoint
            savepoint = txn.savepoint("sp1")
            
            # Verify savepoint was created
            assert "sp1" in txn._savepoints
            assert savepoint.name == "sp1"
            mock_cursor.execute.assert_called_with("SAVEPOINT sp1")
        
        manager.close()
    
    @patch('core_module.database.manager.pool.ThreadedConnectionPool')
    def test_transaction_execute_method(self, mock_pool_class, config):
        """Test Transaction.execute() executes queries within transaction context."""
        mock_pool = Mock()
        mock_conn = Mock()
        mock_cursor = Mock()
        
        # Setup cursor mock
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
        manager._stop_health_check.set()
        
        with manager.begin_transaction() as txn:
            result = txn.execute("SELECT * FROM test", {'id': 1})
            
            assert isinstance(result, QueryResult)
            assert result.rowcount == 2
            assert len(result.rows) == 2
            assert result.execution_time_ms >= 0
        
        manager.close()
    
    @patch('core_module.database.manager.pool.ThreadedConnectionPool')
    def test_slow_query_logging_in_transaction(self, mock_pool_class, config):
        """Test slow query logging for transactions exceeding 5 seconds."""
        mock_pool = Mock()
        mock_conn = Mock()
        mock_cursor = Mock()
        
        # Setup cursor to simulate slow query
        mock_cursor.description = [('id',)]
        mock_cursor.fetchall.return_value = [{'id': 1}]
        mock_cursor.rowcount = 1
        
        mock_conn.cursor.return_value = mock_cursor
        mock_pool.getconn.return_value = mock_conn
        mock_pool_class.return_value = mock_pool
        
        manager = DatabaseManager(config)
        manager._stop_health_check.set()
        
        with patch('core_module.database.manager.logger') as mock_logger:
            with manager.begin_transaction() as txn:
                # Mock time to simulate slow query (6 second difference)
                with patch('core_module.database.manager.time.time', side_effect=[0, 6]):
                    result = txn.execute("SELECT * FROM test")
                    
                    # Verify slow query was logged
                    assert any('Slow query detected' in str(call) for call in mock_logger.warning.call_args_list)
        
        manager.close()
    
    @patch('core_module.database.manager.pool.ThreadedConnectionPool')
    def test_savepoint_rollback_to(self, mock_pool_class, config):
        """Test Savepoint.rollback_to() rolls back to savepoint."""
        mock_pool = Mock()
        mock_conn = Mock()
        mock_cursor = Mock()
        mock_conn.cursor.return_value = mock_cursor
        mock_pool.getconn.return_value = mock_conn
        mock_pool_class.return_value = mock_pool
        
        manager = DatabaseManager(config)
        manager._stop_health_check.set()
        
        with manager.begin_transaction() as txn:
            savepoint = txn.savepoint("sp1")
            
            # Rollback to savepoint
            savepoint.rollback_to()
            
            # Verify rollback command was executed
            calls = mock_cursor.execute.call_args_list
            assert any("ROLLBACK TO SAVEPOINT sp1" in str(call) for call in calls)
        
        manager.close()
    
    @patch('core_module.database.manager.pool.ThreadedConnectionPool')
    def test_savepoint_release(self, mock_pool_class, config):
        """Test Savepoint.release() releases savepoint."""
        mock_pool = Mock()
        mock_conn = Mock()
        mock_cursor = Mock()
        mock_conn.cursor.return_value = mock_cursor
        mock_pool.getconn.return_value = mock_conn
        mock_pool_class.return_value = mock_pool
        
        manager = DatabaseManager(config)
        manager._stop_health_check.set()
        
        with manager.begin_transaction() as txn:
            savepoint = txn.savepoint("sp1")
            
            # Release savepoint
            savepoint.release()
            
            # Verify release command was executed
            calls = mock_cursor.execute.call_args_list
            assert any("RELEASE SAVEPOINT sp1" in str(call) for call in calls)
        
        manager.close()
    
    @patch('core_module.database.manager.pool.ThreadedConnectionPool')
    def test_transaction_context_manager_sets_isolation_level(self, mock_pool_class, config):
        """Test transaction context manager sets isolation level."""
        mock_pool = Mock()
        mock_conn = Mock()
        mock_pool.getconn.return_value = mock_conn
        mock_pool_class.return_value = mock_pool
        
        manager = DatabaseManager(config)
        manager._stop_health_check.set()
        
        with manager.begin_transaction() as txn:
            # Verify isolation level was set
            mock_conn.set_isolation_level.assert_called_with(extensions.ISOLATION_LEVEL_READ_COMMITTED)
        
        manager.close()
    
    @patch('core_module.database.manager.pool.ThreadedConnectionPool')
    def test_transaction_commit_failure_raises_error(self, mock_pool_class, config):
        """Test transaction commit failure raises TransactionError."""
        mock_pool = Mock()
        mock_conn = Mock()
        mock_conn.commit.side_effect = Exception("Commit failed")
        mock_pool.getconn.return_value = mock_conn
        mock_pool_class.return_value = mock_pool
        
        manager = DatabaseManager(config)
        manager._stop_health_check.set()
        
        with pytest.raises(TransactionError, match="Failed to commit transaction"):
            with manager.begin_transaction() as txn:
                pass  # Transaction will try to commit on exit
        
        manager.close()
    
    @patch('core_module.database.manager.pool.ThreadedConnectionPool')
    def test_transaction_execute_failure_raises_error(self, mock_pool_class, config):
        """Test transaction execute failure raises QueryExecutionError."""
        mock_pool = Mock()
        mock_conn = Mock()
        mock_cursor = Mock()
        mock_cursor.execute.side_effect = Exception("Query failed")
        mock_conn.cursor.return_value = mock_cursor
        mock_pool.getconn.return_value = mock_conn
        mock_pool_class.return_value = mock_pool
        
        manager = DatabaseManager(config)
        manager._stop_health_check.set()
        
        with pytest.raises(QueryExecutionError, match="Failed to execute query"):
            with manager.begin_transaction() as txn:
                txn.execute("SELECT * FROM test")
        
        manager.close()
    
    @patch('core_module.database.manager.pool.ThreadedConnectionPool')
    def test_multiple_savepoints_in_transaction(self, mock_pool_class, config):
        """Test creating multiple savepoints in a single transaction."""
        mock_pool = Mock()
        mock_conn = Mock()
        mock_cursor = Mock()
        mock_conn.cursor.return_value = mock_cursor
        mock_pool.getconn.return_value = mock_conn
        mock_pool_class.return_value = mock_pool
        
        manager = DatabaseManager(config)
        manager._stop_health_check.set()
        
        with manager.begin_transaction() as txn:
            sp1 = txn.savepoint("sp1")
            sp2 = txn.savepoint("sp2")
            sp3 = txn.savepoint("sp3")
            
            assert len(txn._savepoints) == 3
            assert "sp1" in txn._savepoints
            assert "sp2" in txn._savepoints
            assert "sp3" in txn._savepoints
        
        manager.close()
    
    @patch('core_module.database.manager.pool.ThreadedConnectionPool')
    def test_transaction_active_flag(self, mock_pool_class, config):
        """Test transaction _active flag is properly managed."""
        mock_pool = Mock()
        mock_conn = Mock()
        mock_pool.getconn.return_value = mock_conn
        mock_pool_class.return_value = mock_pool
        
        manager = DatabaseManager(config)
        manager._stop_health_check.set()
        
        txn = manager.begin_transaction()
        
        # Before entering context
        assert txn._active == False
        
        # Inside context
        with txn:
            assert txn._active == True
        
        # After exiting context
        assert txn._active == False
        
        manager.close()


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
