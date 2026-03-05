"""
Integration test demonstrating transaction management functionality.
This test shows all features of Task 2.7 working together.
"""

import pytest
from unittest.mock import Mock, patch
from psycopg2 import extensions

from core_module.database import (
    DatabaseManager,
    DatabaseConfig,
    Transaction,
    TransactionError,
    QueryResult
)


class TestTransactionIntegration:
    """Integration tests demonstrating complete transaction management."""
    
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
    def test_complete_transaction_workflow(self, mock_pool_class, config):
        """
        Test complete transaction workflow demonstrating all features:
        - Transaction creation with READ_COMMITTED isolation
        - Query execution within transaction
        - Savepoint creation and management
        - Commit on success
        """
        mock_pool = Mock()
        mock_conn = Mock()
        mock_cursor = Mock()
        
        # Setup cursor for queries
        mock_cursor.description = [('id',), ('name',)]
        mock_cursor.fetchall.return_value = [
            {'id': 1, 'name': 'User1'},
            {'id': 2, 'name': 'User2'}
        ]
        mock_cursor.rowcount = 2
        
        mock_conn.cursor.return_value = mock_cursor
        mock_pool.getconn.return_value = mock_conn
        mock_pool_class.return_value = mock_pool
        
        manager = DatabaseManager(config)
        manager._stop_health_check.set()
        
        # Demonstrate complete transaction workflow
        with manager.begin_transaction() as txn:
            # Verify isolation level is set
            mock_conn.set_isolation_level.assert_called_with(
                extensions.ISOLATION_LEVEL_READ_COMMITTED
            )
            
            # Execute query within transaction
            result1 = txn.execute("INSERT INTO users (name) VALUES (%s)", {'name': 'Alice'})
            assert isinstance(result1, QueryResult)
            
            # Create savepoint for nested transaction
            savepoint = txn.savepoint("before_update")
            assert savepoint.name == "before_update"
            
            # Execute another query
            result2 = txn.execute("UPDATE users SET name = %s WHERE id = %s", 
                                 {'name': 'Bob', 'id': 1})
            assert isinstance(result2, QueryResult)
            
            # Transaction will commit on successful exit
        
        # Verify commit was called
        mock_conn.commit.assert_called()
        
        manager.close()
    
    @patch('core_module.database.manager.pool.ThreadedConnectionPool')
    def test_transaction_with_savepoint_rollback(self, mock_pool_class, config):
        """
        Test transaction with savepoint rollback:
        - Create transaction
        - Execute queries
        - Create savepoint
        - Execute more queries
        - Rollback to savepoint
        - Commit transaction
        """
        mock_pool = Mock()
        mock_conn = Mock()
        mock_cursor = Mock()
        
        mock_cursor.description = [('id',)]
        mock_cursor.fetchall.return_value = [{'id': 1}]
        mock_cursor.rowcount = 1
        
        mock_conn.cursor.return_value = mock_cursor
        mock_pool.getconn.return_value = mock_conn
        mock_pool_class.return_value = mock_pool
        
        manager = DatabaseManager(config)
        manager._stop_health_check.set()
        
        with manager.begin_transaction() as txn:
            # Execute initial query
            txn.execute("INSERT INTO users (name) VALUES (%s)", {'name': 'Alice'})
            
            # Create savepoint
            sp = txn.savepoint("sp1")
            
            # Execute query that we'll rollback
            txn.execute("UPDATE users SET name = %s WHERE id = %s", 
                       {'name': 'BadName', 'id': 1})
            
            # Rollback to savepoint
            sp.rollback_to()
            
            # Verify rollback command was executed
            calls = mock_cursor.execute.call_args_list
            assert any("ROLLBACK TO SAVEPOINT sp1" in str(call) for call in calls)
            
            # Transaction still commits (only the savepoint was rolled back)
        
        mock_conn.commit.assert_called()
        
        manager.close()
    
    @patch('core_module.database.manager.pool.ThreadedConnectionPool')
    def test_transaction_complete_rollback_on_error(self, mock_pool_class, config):
        """
        Test complete transaction rollback on error:
        - Create transaction
        - Execute queries
        - Raise exception
        - Verify entire transaction is rolled back
        """
        mock_pool = Mock()
        mock_conn = Mock()
        mock_cursor = Mock()
        
        mock_cursor.description = [('id',)]
        mock_cursor.fetchall.return_value = [{'id': 1}]
        mock_cursor.rowcount = 1
        
        mock_conn.cursor.return_value = mock_cursor
        mock_pool.getconn.return_value = mock_conn
        mock_pool_class.return_value = mock_pool
        
        manager = DatabaseManager(config)
        manager._stop_health_check.set()
        
        try:
            with manager.begin_transaction() as txn:
                # Execute queries
                txn.execute("INSERT INTO users (name) VALUES (%s)", {'name': 'Alice'})
                txn.execute("INSERT INTO users (name) VALUES (%s)", {'name': 'Bob'})
                
                # Simulate error
                raise ValueError("Something went wrong")
        except ValueError:
            pass
        
        # Verify rollback was called (not commit)
        mock_conn.rollback.assert_called()
        assert not mock_conn.commit.called
        
        manager.close()
    
    @patch('core_module.database.manager.pool.ThreadedConnectionPool')
    def test_nested_savepoints(self, mock_pool_class, config):
        """
        Test nested savepoints for complex transaction scenarios:
        - Create transaction
        - Create multiple nested savepoints
        - Rollback to specific savepoint
        - Release other savepoints
        """
        mock_pool = Mock()
        mock_conn = Mock()
        mock_cursor = Mock()
        
        mock_cursor.description = [('id',)]
        mock_cursor.fetchall.return_value = [{'id': 1}]
        mock_cursor.rowcount = 1
        
        mock_conn.cursor.return_value = mock_cursor
        mock_pool.getconn.return_value = mock_conn
        mock_pool_class.return_value = mock_pool
        
        manager = DatabaseManager(config)
        manager._stop_health_check.set()
        
        with manager.begin_transaction() as txn:
            # Execute initial query
            txn.execute("INSERT INTO users (name) VALUES (%s)", {'name': 'Alice'})
            
            # Create first savepoint
            sp1 = txn.savepoint("sp1")
            txn.execute("UPDATE users SET name = %s WHERE id = %s", 
                       {'name': 'Alice2', 'id': 1})
            
            # Create second savepoint
            sp2 = txn.savepoint("sp2")
            txn.execute("UPDATE users SET name = %s WHERE id = %s", 
                       {'name': 'Alice3', 'id': 1})
            
            # Create third savepoint
            sp3 = txn.savepoint("sp3")
            txn.execute("UPDATE users SET name = %s WHERE id = %s", 
                       {'name': 'Alice4', 'id': 1})
            
            # Rollback to sp2 (undoes sp3)
            sp2.rollback_to()
            
            # Release sp1
            sp1.release()
            
            # Verify all savepoints were created
            assert len(txn._savepoints) == 3
            assert "sp1" in txn._savepoints
            assert "sp2" in txn._savepoints
            assert "sp3" in txn._savepoints
        
        mock_conn.commit.assert_called()
        
        manager.close()


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
