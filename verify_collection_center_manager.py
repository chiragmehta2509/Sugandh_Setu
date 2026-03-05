#!/usr/bin/env python3
"""
Verification script for CollectionCenterManager.

This script tests:
- GPS validation within India boundaries
- Distance calculation using Haversine formula
- CRUD operations for collection centers
- Proximity-based sorting
- Alphabetical fallback sorting
- Caching functionality
"""

import sys
import logging
from datetime import datetime

from config import get_database_config
from core_module.database.manager import DatabaseManager
from core_module.collection_centers import (
    CollectionCenterManager,
    CollectionCenterData
)


# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def test_gps_validation(manager: CollectionCenterManager):
    """Test GPS coordinate validation."""
    logger.info("\n=== Testing GPS Validation ===")
    
    # Valid coordinates (Mumbai)
    try:
        manager._validate_gps_coordinates(19.0760, 72.8777)
        logger.info("✓ Valid coordinates accepted (Mumbai)")
    except ValueError as e:
        logger.error(f"✗ Valid coordinates rejected: {e}")
        return False
    
    # Invalid latitude (outside India)
    try:
        manager._validate_gps_coordinates(50.0, 72.8777)
        logger.error("✗ Invalid latitude accepted (should reject)")
        return False
    except ValueError:
        logger.info("✓ Invalid latitude rejected (outside India bounds)")
    
    # Invalid longitude (outside India)
    try:
        manager._validate_gps_coordinates(19.0760, 100.0)
        logger.error("✗ Invalid longitude accepted (should reject)")
        return False
    except ValueError:
        logger.info("✓ Invalid longitude rejected (outside India bounds)")
    
    # Invalid latitude (out of range)
    try:
        manager._validate_gps_coordinates(100.0, 72.8777)
        logger.error("✗ Invalid latitude accepted (should reject)")
        return False
    except ValueError:
        logger.info("✓ Invalid latitude rejected (out of range)")
    
    return True


def test_distance_calculation(manager: CollectionCenterManager):
    """Test Haversine distance calculation."""
    logger.info("\n=== Testing Distance Calculation ===")
    
    # Mumbai to Delhi (known distance ~1138 km)
    mumbai_lat, mumbai_lon = 19.0760, 72.8777
    delhi_lat, delhi_lon = 28.6139, 77.2090
    
    distance = manager.calculate_distance(mumbai_lat, mumbai_lon, delhi_lat, delhi_lon)
    logger.info(f"Mumbai to Delhi: {distance:.2f} km")
    
    # Check if distance is reasonable (1100-1200 km)
    if 1100 <= distance <= 1200:
        logger.info("✓ Distance calculation accurate")
    else:
        logger.error(f"✗ Distance calculation inaccurate (expected ~1138 km, got {distance:.2f} km)")
        return False
    
    # Test symmetry: distance(A, B) = distance(B, A)
    reverse_distance = manager.calculate_distance(delhi_lat, delhi_lon, mumbai_lat, mumbai_lon)
    if abs(distance - reverse_distance) < 0.01:
        logger.info("✓ Distance calculation is symmetric")
    else:
        logger.error(f"✗ Distance calculation not symmetric: {distance:.2f} vs {reverse_distance:.2f}")
        return False
    
    # Test same point (distance should be 0)
    same_distance = manager.calculate_distance(mumbai_lat, mumbai_lon, mumbai_lat, mumbai_lon)
    if same_distance < 0.01:
        logger.info("✓ Same point distance is zero")
    else:
        logger.error(f"✗ Same point distance not zero: {same_distance:.2f} km")
        return False
    
    return True


def test_crud_operations(manager: CollectionCenterManager):
    """Test CRUD operations for collection centers."""
    logger.info("\n=== Testing CRUD Operations ===")
    
    # Create test center
    test_center_data = CollectionCenterData(
        name="Test Collection Center",
        address="123 Test Street, Mumbai, Maharashtra",
        contact_number="+91-22-12345678",
        latitude=19.0760,
        longitude=72.8777,
        operating_hours="Mon-Sat: 9:00 AM - 6:00 PM"
    )
    
    try:
        created_center = manager.create_center(test_center_data)
        logger.info(f"✓ Created center: {created_center.name} (ID: {created_center.center_id})")
        center_id = created_center.center_id
    except Exception as e:
        logger.error(f"✗ Failed to create center: {e}")
        return False
    
    # Update center
    updated_data = CollectionCenterData(
        name="Test Collection Center - Updated",
        address="456 Updated Street, Mumbai, Maharashtra",
        contact_number="+91-22-87654321",
        latitude=19.0760,
        longitude=72.8777,
        operating_hours="Mon-Sun: 8:00 AM - 8:00 PM"
    )
    
    try:
        updated_center = manager.update_center(center_id, updated_data)
        logger.info(f"✓ Updated center: {updated_center.name}")
        
        if updated_center.name != updated_data.name:
            logger.error("✗ Center name not updated correctly")
            return False
    except Exception as e:
        logger.error(f"✗ Failed to update center: {e}")
        return False
    
    # Delete center
    try:
        manager.delete_center(center_id)
        logger.info(f"✓ Deleted center: {center_id}")
    except Exception as e:
        logger.error(f"✗ Failed to delete center: {e}")
        return False
    
    return True


def test_proximity_sorting(manager: CollectionCenterManager):
    """Test proximity-based sorting."""
    logger.info("\n=== Testing Proximity Sorting ===")
    
    # Create test centers at different locations
    centers_data = [
        CollectionCenterData(
            name="Mumbai Center",
            address="Mumbai, Maharashtra",
            contact_number="+91-22-11111111",
            latitude=19.0760,
            longitude=72.8777,
            operating_hours="Mon-Sat: 9:00 AM - 6:00 PM"
        ),
        CollectionCenterData(
            name="Pune Center",
            address="Pune, Maharashtra",
            contact_number="+91-20-22222222",
            latitude=18.5204,
            longitude=73.8567,
            operating_hours="Mon-Sat: 9:00 AM - 6:00 PM"
        ),
        CollectionCenterData(
            name="Nashik Center",
            address="Nashik, Maharashtra",
            contact_number="+91-253-3333333",
            latitude=19.9975,
            longitude=73.7898,
            operating_hours="Mon-Sat: 9:00 AM - 6:00 PM"
        )
    ]
    
    created_ids = []
    try:
        for center_data in centers_data:
            center = manager.create_center(center_data)
            created_ids.append(center.center_id)
            logger.info(f"Created: {center.name}")
    except Exception as e:
        logger.error(f"✗ Failed to create test centers: {e}")
        return False
    
    # Get nearby centers from Mumbai location
    user_lat, user_lon = 19.0896, 72.8656  # Near Mumbai
    
    try:
        nearby_centers = manager.get_nearby_centers(user_lat, user_lon)
        logger.info(f"\nCenters near ({user_lat}, {user_lon}):")
        
        for item in nearby_centers:
            logger.info(f"  {item.center.name}: {item.distance_km:.2f} km")
        
        # Verify sorting (distances should be in ascending order)
        distances = [item.distance_km for item in nearby_centers]
        if distances == sorted(distances):
            logger.info("✓ Centers sorted by distance correctly")
        else:
            logger.error("✗ Centers not sorted by distance")
            return False
        
    except Exception as e:
        logger.error(f"✗ Failed to get nearby centers: {e}")
        return False
    finally:
        # Cleanup: delete test centers
        for center_id in created_ids:
            try:
                manager.delete_center(center_id)
            except Exception as e:
                logger.warning(f"Failed to cleanup center {center_id}: {e}")
    
    return True


def test_alphabetical_sorting(manager: CollectionCenterManager):
    """Test alphabetical fallback sorting."""
    logger.info("\n=== Testing Alphabetical Sorting ===")
    
    # Create test centers with names that should sort alphabetically
    centers_data = [
        CollectionCenterData(
            name="Zebra Center",
            address="Test Address",
            contact_number="+91-22-11111111",
            latitude=19.0760,
            longitude=72.8777,
            operating_hours="Mon-Sat: 9:00 AM - 6:00 PM"
        ),
        CollectionCenterData(
            name="Alpha Center",
            address="Test Address",
            contact_number="+91-22-22222222",
            latitude=18.5204,
            longitude=73.8567,
            operating_hours="Mon-Sat: 9:00 AM - 6:00 PM"
        ),
        CollectionCenterData(
            name="Beta Center",
            address="Test Address",
            contact_number="+91-22-33333333",
            latitude=19.9975,
            longitude=73.7898,
            operating_hours="Mon-Sat: 9:00 AM - 6:00 PM"
        )
    ]
    
    created_ids = []
    try:
        for center_data in centers_data:
            center = manager.create_center(center_data)
            created_ids.append(center.center_id)
    except Exception as e:
        logger.error(f"✗ Failed to create test centers: {e}")
        return False
    
    try:
        all_centers = manager.get_all_centers()
        logger.info("\nCenters in alphabetical order:")
        
        for center in all_centers:
            logger.info(f"  {center.name}")
        
        # Verify alphabetical sorting
        names = [center.name for center in all_centers]
        if names == sorted(names):
            logger.info("✓ Centers sorted alphabetically correctly")
        else:
            logger.error("✗ Centers not sorted alphabetically")
            return False
        
    except Exception as e:
        logger.error(f"✗ Failed to get all centers: {e}")
        return False
    finally:
        # Cleanup: delete test centers
        for center_id in created_ids:
            try:
                manager.delete_center(center_id)
            except Exception as e:
                logger.warning(f"Failed to cleanup center {center_id}: {e}")
    
    return True


def test_caching(manager: CollectionCenterManager):
    """Test caching functionality."""
    logger.info("\n=== Testing Caching ===")
    
    # Create a test center
    test_center_data = CollectionCenterData(
        name="Cache Test Center",
        address="Test Address",
        contact_number="+91-22-12345678",
        latitude=19.0760,
        longitude=72.8777,
        operating_hours="Mon-Sat: 9:00 AM - 6:00 PM"
    )
    
    try:
        created_center = manager.create_center(test_center_data)
        center_id = created_center.center_id
    except Exception as e:
        logger.error(f"✗ Failed to create test center: {e}")
        return False
    
    try:
        # First call (should hit database)
        import time
        start = time.time()
        centers1 = manager.get_all_centers()
        time1 = time.time() - start
        logger.info(f"First call: {time1*1000:.2f}ms")
        
        # Second call (should hit cache)
        start = time.time()
        centers2 = manager.get_all_centers()
        time2 = time.time() - start
        logger.info(f"Second call (cached): {time2*1000:.2f}ms")
        
        # Cache should be faster (though not always guaranteed in tests)
        if len(centers1) == len(centers2):
            logger.info("✓ Cache returns same results")
        else:
            logger.error("✗ Cache returns different results")
            return False
        
        # Clear cache by creating a new center
        manager.create_center(test_center_data)
        
        # This should hit database again
        centers3 = manager.get_all_centers()
        if len(centers3) > len(centers1):
            logger.info("✓ Cache cleared after create operation")
        else:
            logger.error("✗ Cache not cleared after create operation")
            return False
        
    except Exception as e:
        logger.error(f"✗ Caching test failed: {e}")
        return False
    finally:
        # Cleanup
        try:
            manager.delete_center(center_id)
        except:
            pass
    
    return True


def main():
    """Run all verification tests."""
    logger.info("Starting CollectionCenterManager verification...")
    
    # Initialize database manager
    try:
        config = get_database_config()
        db_manager = DatabaseManager(config)
        logger.info("✓ Database manager initialized")
    except Exception as e:
        logger.error(f"✗ Failed to initialize database manager: {e}")
        return 1
    
    # Initialize collection center manager
    try:
        center_manager = CollectionCenterManager(db_manager)
        logger.info("✓ Collection center manager initialized")
    except Exception as e:
        logger.error(f"✗ Failed to initialize collection center manager: {e}")
        return 1
    
    # Run tests
    tests = [
        ("GPS Validation", test_gps_validation),
        ("Distance Calculation", test_distance_calculation),
        ("CRUD Operations", test_crud_operations),
        ("Proximity Sorting", test_proximity_sorting),
        ("Alphabetical Sorting", test_alphabetical_sorting),
        ("Caching", test_caching)
    ]
    
    results = []
    for test_name, test_func in tests:
        try:
            result = test_func(center_manager)
            results.append((test_name, result))
        except Exception as e:
            logger.error(f"✗ {test_name} test crashed: {e}")
            results.append((test_name, False))
    
    # Print summary
    logger.info("\n" + "="*60)
    logger.info("VERIFICATION SUMMARY")
    logger.info("="*60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "✓ PASS" if result else "✗ FAIL"
        logger.info(f"{status}: {test_name}")
    
    logger.info("="*60)
    logger.info(f"Results: {passed}/{total} tests passed")
    logger.info("="*60)
    
    # Cleanup
    db_manager.close()
    
    return 0 if passed == total else 1


if __name__ == "__main__":
    sys.exit(main())
