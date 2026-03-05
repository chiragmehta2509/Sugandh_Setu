"""
Unit tests for PointsEngine points calculation.

Tests the calculate_points method which doesn't require database connection.
"""

import pytest
from unittest.mock import Mock
from decimal import Decimal

from core_module.rewards.points_engine import PointsEngine


class TestPointsCalculation:
    """Test points calculation logic."""
    
    def setup_method(self):
        """Set up test fixtures."""
        # Create mock database manager (not used for calculation)
        self.mock_db = Mock()
        self.engine = PointsEngine(self.mock_db)
    
    def test_calculate_points_basic(self):
        """Test basic points calculation at 20 points per kg."""
        # 1 kg = 20 points
        assert self.engine.calculate_points(1.0) == 20
        
        # 2 kg = 40 points
        assert self.engine.calculate_points(2.0) == 40
        
        # 10 kg = 200 points
        assert self.engine.calculate_points(10.0) == 200
    
    def test_calculate_points_decimal_precision(self):
        """Test points calculation with 2 decimal precision."""
        # 2.5 kg = 50 points (2.50 * 20 = 50.00)
        assert self.engine.calculate_points(2.5) == 50
        
        # 1.25 kg = 25 points (1.25 * 20 = 25.00)
        assert self.engine.calculate_points(1.25) == 25
        
        # 0.5 kg = 10 points (0.50 * 20 = 10.00)
        assert self.engine.calculate_points(0.5) == 10
    
    def test_calculate_points_rounding(self):
        """Test points calculation with rounding."""
        # 1.234 kg -> 1.23 kg (rounded) -> 24.6 points -> 25 points (rounded)
        assert self.engine.calculate_points(1.234) == 25
        
        # 1.235 kg -> 1.24 kg (rounded) -> 24.8 points -> 25 points (rounded)
        assert self.engine.calculate_points(1.235) == 25
        
        # 0.123 kg -> 0.12 kg (rounded) -> 2.4 points -> 2 points (rounded)
        assert self.engine.calculate_points(0.123) == 2
        
        # 0.126 kg -> 0.13 kg (rounded) -> 2.6 points -> 3 points (rounded)
        assert self.engine.calculate_points(0.126) == 3
    
    def test_calculate_points_small_weights(self):
        """Test points calculation for small weights."""
        # 0.01 kg = 0.2 points -> 0 points (rounded)
        assert self.engine.calculate_points(0.01) == 0
        
        # 0.03 kg = 0.6 points -> 1 point (rounded)
        assert self.engine.calculate_points(0.03) == 1
        
        # 0.05 kg = 1.0 points
        assert self.engine.calculate_points(0.05) == 1
    
    def test_calculate_points_large_weights(self):
        """Test points calculation for large weights."""
        # 25.5 kg = 510 points
        assert self.engine.calculate_points(25.5) == 510
        
        # 100 kg = 2000 points
        assert self.engine.calculate_points(100.0) == 2000
        
        # 1000 kg = 20000 points
        assert self.engine.calculate_points(1000.0) == 20000
    
    def test_calculate_points_negative_weight(self):
        """Test that negative weights raise ValueError."""
        with pytest.raises(ValueError, match="Weight must be positive"):
            self.engine.calculate_points(-1.0)
        
        with pytest.raises(ValueError, match="Weight must be positive"):
            self.engine.calculate_points(-0.5)
    
    def test_calculate_points_zero_weight(self):
        """Test that zero weight raises ValueError."""
        with pytest.raises(ValueError, match="Weight must be positive"):
            self.engine.calculate_points(0.0)
    
    def test_calculate_points_deterministic(self):
        """Test that calculation is deterministic (same input = same output)."""
        weight = 3.456
        result1 = self.engine.calculate_points(weight)
        result2 = self.engine.calculate_points(weight)
        result3 = self.engine.calculate_points(weight)
        
        assert result1 == result2 == result3
    
    def test_calculate_points_edge_cases(self):
        """Test edge cases for points calculation."""
        # Very small weight
        assert self.engine.calculate_points(0.001) == 0
        
        # Weight that rounds to exactly 0.5 points
        assert self.engine.calculate_points(0.025) == 1  # 0.03 * 20 = 0.5 -> 1
        
        # Weight with many decimal places
        assert self.engine.calculate_points(1.23456789) == 25  # 1.23 * 20 = 24.6 -> 25


class TestPointsEngineInitialization:
    """Test PointsEngine initialization."""
    
    def test_initialization_with_db_manager(self):
        """Test that PointsEngine initializes with database manager."""
        mock_db = Mock()
        engine = PointsEngine(mock_db)
        
        assert engine.db_manager is mock_db
        assert engine.POINTS_PER_KG == 20
        assert engine.MILESTONE_THRESHOLDS == [500, 1000]
    
    def test_points_per_kg_constant(self):
        """Test that POINTS_PER_KG is set correctly."""
        mock_db = Mock()
        engine = PointsEngine(mock_db)
        
        assert engine.POINTS_PER_KG == 20
    
    def test_milestone_thresholds_constant(self):
        """Test that MILESTONE_THRESHOLDS are set correctly."""
        mock_db = Mock()
        engine = PointsEngine(mock_db)
        
        assert engine.MILESTONE_THRESHOLDS == [500, 1000]
        assert len(engine.MILESTONE_THRESHOLDS) == 2


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
