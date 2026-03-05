"""
Tests for connection pool monitoring and health checks.
"""

import pytest
import time
from unittest.mock import Mock, patch, MagicMock
from datetime import datetime

from core_module.database import (
    DatabaseManager,
    DatabaseConfig,
    HealthStatus
)


class TestPoolMonitoring:
    """Tests for pool monitoring and health checks."""
    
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
            max_connections=50,
            pool_utilization_warning_threshold=0.8,
            health_check_interval_seconds=60  # Long interval to avoid interference
        )
    
    @patch('core_module.database.manager.pool.ThreadedConnectionPool')
    def test_pool_utilization_tracking(self, mock_pool_class, config):
        """Test that pool utilization is tracked correctly."""
        mock_pool = Mock()
        mock_conn = Mock()
        mock_pool.getconn.return_value = mock_conn
        mock_pool_class.return_value = mock_pool
        
        manager = DatabaseManager(config)
        manager._stop_health_check.set()
        
        # Initially, no active connections
        assert manager._active_connections == 0
        
        # Acquire a connection
        conn1 = manager.get_connection()
        assert manager._active_connections == 1
        
        # Acquire another connection
        conn2 = manager.get_connection()
        assert manager._active_connections == 2
        
        # Return a connection
        manager.return_connection(conn1)
        assert manager._active_connections == 1
        
        # Return the other connection
        manager.return_connection(conn2)
        assert manager._active_connections == 0
        
        manager.close()
    
    @patch('core_module.database.manager.pool.ThreadedConnectionPool')
    def test_health_check_returns_accurate_metrics(self, mock_pool_class, config):
        """Test that health_check returns accurate pool metrics."""
        mock_pool = Mock()
        mock_conn = Mock()
        mock_cursor = Mock()
        mock_conn.cursor.return_value = mock_cursor
        mock_pool.getconn.return_value = mock_conn
        mock_pool_class.return_value = mock_pool
        
        manager = DatabaseManager(config)
        manager._stop_health_check.set()
        
        # Simulate some active connections
        manager._active_connections = 40  # 40 out of 50 = 80%
        
        health = manager.health_check()
        
        assert isinstance(health, HealthStatus)
        assert health.status in ['healthy', 'degraded', 'unhealthy']
        assert health.active_connections == 40
        assert health.idle_connections == 10
        assert health.total_connections == 50
        assert health.pool_utilization == 0.8
        assert health.response_time_ms >= 0
        assert isinstance(health.timestamp, datetime)
        
        manager.close()
    
    @patch('core_module.database.manager.pool.ThreadedConnectionPool')
    def test_health_check_warning_threshold(self, mock_pool_class, config):
        """Test that health check detects when utilization exceeds warning threshold."""
        mock_pool = Mock()
        mock_conn = Mock()
        mock_cursor = Mock()
        mock_conn.cursor.return_value = mock_cursor
        mock_pool.getconn.return_value = mock_conn
        mock_pool_class.return_value = mock_pool
        
        manager = DatabaseManager(config)
        manager._stop_health_check.set()
        
        # Set utilization below threshold
        manager._active_connections = 30  # 60%
        health = manager.health_check()
        assert health.status == 'healthy'
        assert health.pool_utilization == 0.6
        
        # Set utilization at threshold
        manager._active_connections = 40  # 80%
        health = manager.health_check()
        assert health.pool_utilization == 0.8
        # Status should be degraded when at or above threshold
        assert health.status == 'degraded'
        
        # Set utilization above threshold
        manager._active_connections = 45  # 90%
        health = manager.health_check()
        assert health.status == 'degraded'
        assert health.pool_utilization == 0.9
        
        manager.close()
    
    @patch('core_module.database.manager.pool.ThreadedConnectionPool')
    @patch('core_module.database.manager.logger')
    def test_structured_logging_for_pool_events(self, mock_logger, mock_pool_class, config):
        """Test that pool events are logged with structured information."""
        mock_pool = Mock()
        mock_conn = Mock()
        mock_cursor = Mock()
        mock_conn.cursor.return_value = mock_cursor
        mock_pool.getconn.return_value = mock_conn
        mock_pool_class.return_value = mock_pool
        
        manager = DatabaseManager(config)
        manager._stop_health_check.set()
        
        # Simulate high utilization
        manager._active_connections = 45  # 90%
        
        health = manager.health_check()
        
        # Verify warning was logged for high utilization
        warning_calls = [call for call in mock_logger.warning.call_args_list 
                        if 'utilization' in str(call).lower()]
        assert len(warning_calls) > 0
        
        # Verify info logging includes metrics
        info_calls = [call for call in mock_logger.info.call_args_list 
                     if 'utilization' in str(call).lower() or 'metrics' in str(call).lower()]
        assert len(info_calls) > 0
        
        manager.close()
    
    @patch('core_module.database.manager.pool.ThreadedConnectionPool')
    def test_health_check_performance(self, mock_pool_class, config):
        """Test that health_check completes within reasonable time."""
        mock_pool = Mock()
        mock_conn = Mock()
        mock_cursor = Mock()
        mock_conn.cursor.return_value = mock_cursor
        mock_pool.getconn.return_value = mock_conn
        mock_pool_class.return_value = mock_pool
        
        manager = DatabaseManager(config)
        manager._stop_health_check.set()
        
        start_time = time.time()
        health = manager.health_check()
        elapsed_ms = (time.time() - start_time) * 1000
        
        # Health check should complete quickly (within 200ms)
        assert elapsed_ms < 200
        assert health.response_time_ms >= 0
        
        manager.close()
    
    @patch('core_module.database.manager.pool.ThreadedConnectionPool')
    def test_connection_tracking_thread_safe(self, mock_pool_class, config):
        """Test that connection tracking is thread-safe."""
        import threading
        
        mock_pool = Mock()
        mock_conn = Mock()
        mock_pool.getconn.return_value = mock_conn
        mock_pool_class.return_value = mock_pool
        
        manager = DatabaseManager(config)
        manager._stop_health_check.set()
        
        # Simulate concurrent connection acquisition and release
        def acquire_and_release():
            for _ in range(10):
                conn = manager.get_connection()
                time.sleep(0.001)  # Small delay
                manager.return_connection(conn)
        
        threads = [threading.Thread(target=acquire_and_release) for _ in range(5)]
        
        for thread in threads:
            thread.start()
        
        for thread in threads:
            thread.join()
        
        # After all threads complete, active connections should be 0
        assert manager._active_connections == 0
        
        manager.close()
    
    @patch('core_module.database.manager.pool.ThreadedConnectionPool')
    def test_health_check_on_failure(self, mock_pool_class, config):
        """Test health check behavior when connection fails."""
        mock_pool = Mock()
        mock_pool.getconn.side_effect = Exception("Connection failed")
        mock_pool_class.return_value = mock_pool
        
        manager = DatabaseManager(config)
        manager._stop_health_check.set()
        
        health = manager.health_check()
        
        assert health.status == 'unhealthy'
        assert health.active_connections == 0
        assert health.idle_connections == 0
        assert health.response_time_ms == -1
        
        manager.close()
    
    @patch('core_module.database.manager.pool.ThreadedConnectionPool')
    def test_pool_metrics_in_health_status(self, mock_pool_class, config):
        """Test that HealthStatus contains all required metrics."""
        mock_pool = Mock()
        mock_conn = Mock()
        mock_cursor = Mock()
        mock_conn.cursor.return_value = mock_cursor
        mock_pool.getconn.return_value = mock_conn
        mock_pool_class.return_value = mock_pool
        
        manager = DatabaseManager(config)
        manager._stop_health_check.set()
        
        manager._active_connections = 25
        
        health = manager.health_check()
        
        # Verify all required fields are present
        assert hasattr(health, 'status')
        assert hasattr(health, 'active_connections')
        assert hasattr(health, 'idle_connections')
        assert hasattr(health, 'total_connections')
        assert hasattr(health, 'pool_utilization')
        assert hasattr(health, 'response_time_ms')
        assert hasattr(health, 'timestamp')
        
        # Verify values are correct
        assert health.active_connections == 25
        assert health.idle_connections == 25
        assert health.total_connections == 50
        assert health.pool_utilization == 0.5
        
        manager.close()
    
    @patch('core_module.database.manager.pool.ThreadedConnectionPool')
    @patch('core_module.database.manager.logger')
    def test_connection_acquisition_logging(self, mock_logger, mock_pool_class, config):
        """Test that connection acquisition is logged."""
        mock_pool = Mock()
        mock_conn = Mock()
        mock_pool.getconn.return_value = mock_conn
        mock_pool_class.return_value = mock_pool
        
        manager = DatabaseManager(config)
        manager._stop_health_check.set()
        
        # Acquire connection
        conn = manager.get_connection()
        
        # Verify debug logging for connection acquisition
        debug_calls = [call for call in mock_logger.debug.call_args_list 
                      if 'acquired' in str(call).lower()]
        assert len(debug_calls) > 0
        
        # Return connection
        manager.return_connection(conn)
        
        # Verify debug logging for connection return
        debug_calls = [call for call in mock_logger.debug.call_args_list 
                      if 'returned' in str(call).lower()]
        assert len(debug_calls) > 0
        
        manager.close()


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
