#!/usr/bin/env python3
"""
Demo script for CollectionCenterManager.

This script demonstrates:
- Creating collection centers
- Finding nearby centers based on GPS location
- Getting all centers alphabetically
- Calculating distances between locations
"""

import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import get_database_config
from core_module.database.manager import DatabaseManager
from core_module.collection_centers import (
    CollectionCenterManager,
    CollectionCenterData
)


def main():
    """Run collection center manager demo."""
    print("="*60)
    print("Collection Center Manager Demo")
    print("="*60)
    
    # Initialize database manager
    print("\n1. Initializing database connection...")
    config = get_database_config()
    db_manager = DatabaseManager(config)
    print("   ✓ Database connected")
    
    # Initialize collection center manager
    print("\n2. Initializing collection center manager...")
    center_manager = CollectionCenterManager(db_manager)
    print("   ✓ Manager initialized")
    
    # Create sample collection centers
    print("\n3. Creating sample collection centers...")
    
    centers_data = [
        CollectionCenterData(
            name="Mumbai Central Collection Center",
            address="Dr. DN Road, Fort, Mumbai, Maharashtra 400001",
            contact_number="+91-22-22071234",
            latitude=18.9647,
            longitude=72.8258,
            operating_hours="Monday-Saturday: 9:00 AM - 6:00 PM"
        ),
        CollectionCenterData(
            name="Pune Shivajinagar Collection Center",
            address="JM Road, Shivajinagar, Pune, Maharashtra 411005",
            contact_number="+91-20-25533456",
            latitude=18.5304,
            longitude=73.8567,
            operating_hours="Monday-Saturday: 9:00 AM - 6:00 PM"
        ),
        CollectionCenterData(
            name="Nashik Road Collection Center",
            address="Mumbai-Agra Road, Nashik, Maharashtra 422101",
            contact_number="+91-253-2571234",
            latitude=19.9975,
            longitude=73.7898,
            operating_hours="Monday-Saturday: 9:00 AM - 5:00 PM"
        ),
        CollectionCenterData(
            name="Thane Ghodbunder Collection Center",
            address="Ghodbunder Road, Thane, Maharashtra 400607",
            contact_number="+91-22-25831234",
            latitude=19.2183,
            longitude=72.9781,
            operating_hours="Monday-Saturday: 9:00 AM - 6:00 PM"
        )
    ]
    
    created_centers = []
    for center_data in centers_data:
        try:
            center = center_manager.create_center(center_data)
            created_centers.append(center)
            print(f"   ✓ Created: {center.name}")
        except Exception as e:
            print(f"   ✗ Failed to create {center_data.name}: {e}")
    
    # Find nearby centers from a user location
    print("\n4. Finding nearby centers from user location...")
    user_lat = 19.0760  # Mumbai (Bandra area)
    user_lon = 72.8777
    print(f"   User location: ({user_lat}, {user_lon})")
    
    try:
        nearby_centers = center_manager.get_nearby_centers(user_lat, user_lon)
        print(f"\n   Found {len(nearby_centers)} centers:")
        print("   " + "-"*56)
        print(f"   {'Center Name':<35} {'Distance':<10}")
        print("   " + "-"*56)
        
        for item in nearby_centers:
            print(f"   {item.center.name:<35} {item.distance_km:>6.2f} km")
        
        print("   " + "-"*56)
        
    except Exception as e:
        print(f"   ✗ Failed to get nearby centers: {e}")
    
    # Get all centers alphabetically
    print("\n5. Getting all centers (alphabetical order)...")
    
    try:
        all_centers = center_manager.get_all_centers()
        print(f"\n   Found {len(all_centers)} centers:")
        print("   " + "-"*56)
        
        for center in all_centers:
            print(f"   • {center.name}")
            print(f"     Address: {center.address}")
            print(f"     Contact: {center.contact_number}")
            print(f"     Hours: {center.operating_hours}")
            print()
        
    except Exception as e:
        print(f"   ✗ Failed to get all centers: {e}")
    
    # Calculate distances between major cities
    print("\n6. Calculating distances between major cities...")
    
    cities = [
        ("Mumbai", 19.0760, 72.8777),
        ("Pune", 18.5204, 73.8567),
        ("Delhi", 28.6139, 77.2090),
        ("Bangalore", 12.9716, 77.5946)
    ]
    
    print("   " + "-"*56)
    print(f"   {'From':<15} {'To':<15} {'Distance':<15}")
    print("   " + "-"*56)
    
    for i, (city1, lat1, lon1) in enumerate(cities):
        for city2, lat2, lon2 in cities[i+1:]:
            distance = center_manager.calculate_distance(lat1, lon1, lat2, lon2)
            print(f"   {city1:<15} {city2:<15} {distance:>10.2f} km")
    
    print("   " + "-"*56)
    
    # Demonstrate GPS validation
    print("\n7. Demonstrating GPS validation...")
    
    test_coordinates = [
        ("Valid (Mumbai)", 19.0760, 72.8777, True),
        ("Valid (Delhi)", 28.6139, 77.2090, True),
        ("Invalid (Outside India - North)", 50.0, 72.8777, False),
        ("Invalid (Outside India - East)", 19.0760, 100.0, False),
        ("Invalid (Out of range)", 100.0, 200.0, False)
    ]
    
    for desc, lat, lon, should_pass in test_coordinates:
        try:
            center_manager._validate_gps_coordinates(lat, lon)
            if should_pass:
                print(f"   ✓ {desc}: ({lat}, {lon}) - Valid")
            else:
                print(f"   ✗ {desc}: ({lat}, {lon}) - Should have failed!")
        except ValueError as e:
            if not should_pass:
                print(f"   ✓ {desc}: ({lat}, {lon}) - Correctly rejected")
            else:
                print(f"   ✗ {desc}: ({lat}, {lon}) - Should have passed! Error: {e}")
    
    # Cleanup: delete created centers
    print("\n8. Cleaning up (deleting created centers)...")
    for center in created_centers:
        try:
            center_manager.delete_center(center.center_id)
            print(f"   ✓ Deleted: {center.name}")
        except Exception as e:
            print(f"   ✗ Failed to delete {center.name}: {e}")
    
    # Close database connection
    print("\n9. Closing database connection...")
    db_manager.close()
    print("   ✓ Connection closed")
    
    print("\n" + "="*60)
    print("Demo completed successfully!")
    print("="*60)


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"\n✗ Demo failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
