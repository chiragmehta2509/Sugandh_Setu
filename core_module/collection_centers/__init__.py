"""
Collection Centers module for managing physical waste collection locations.

This module provides:
- CollectionCenterManager for CRUD operations and proximity-based discovery
- GPS validation within India boundaries
- Haversine distance calculations
- Redis caching with 5-minute TTL
"""

from core_module.collection_centers.manager import (
    CollectionCenterManager,
    CollectionCenter,
    CollectionCenterWithDistance,
    CollectionCenterData
)

__all__ = [
    'CollectionCenterManager',
    'CollectionCenter',
    'CollectionCenterWithDistance',
    'CollectionCenterData'
]
