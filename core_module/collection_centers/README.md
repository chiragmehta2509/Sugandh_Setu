# Collection Center Manager

The Collection Center Manager handles physical waste collection locations with GPS-based proximity discovery.

## Features

- **CRUD Operations**: Create, read, update, and delete collection centers (admin only)
- **GPS Validation**: Validates coordinates within India boundaries (lat 8-37, lon 68-97)
- **Distance Calculation**: Uses Haversine formula with Earth radius 6371 km
- **Proximity Sorting**: Sorts centers by distance from user location
- **Alphabetical Fallback**: Provides alphabetical sorting when GPS unavailable
- **Redis Caching**: Caches results for 5 minutes to reduce database load
- **Reference Checking**: Prevents deletion of centers referenced in submissions

## Usage

### Initialize Manager

```python
from core_module.database.manager import DatabaseManager
from core_module.collection_centers import CollectionCenterManager, CollectionCenterData

# Initialize with database manager
db_manager = DatabaseManager(config)
center_manager = CollectionCenterManager(db_manager)
```

### Create Collection Center (Admin)

```python
center_data = CollectionCenterData(
    name="Mumbai Collection Center",
    address="123 Main Street, Mumbai, Maharashtra",
    contact_number="+91-22-12345678",
    latitude=19.0760,
    longitude=72.8777,
    operating_hours="Mon-Sat: 9:00 AM - 6:00 PM"
)

center = center_manager.create_center(center_data)
print(f"Created center: {center.name} (ID: {center.center_id})")
```

### Get Nearby Centers

```python
# User location (e.g., from GPS)
user_lat = 19.0896
user_lon = 72.8656

# Get centers sorted by distance
nearby_centers = center_manager.get_nearby_centers(user_lat, user_lon)

for item in nearby_centers:
    print(f"{item.center.name}: {item.distance_km:.2f} km away")
```

### Get All Centers (Alphabetical)

```python
# Fallback when GPS unavailable
all_centers = center_manager.get_all_centers()

for center in all_centers:
    print(f"{center.name} - {center.address}")
```

### Update Collection Center (Admin)

```python
updated_data = CollectionCenterData(
    name="Mumbai Collection Center - Updated",
    address="456 New Street, Mumbai, Maharashtra",
    contact_number="+91-22-87654321",
    latitude=19.0760,
    longitude=72.8777,
    operating_hours="Mon-Sun: 8:00 AM - 8:00 PM"
)

updated_center = center_manager.update_center(center_id, updated_data)
```

### Delete Collection Center (Admin)

```python
try:
    center_manager.delete_center(center_id)
    print("Center deleted successfully")
except ValueError as e:
    print(f"Cannot delete: {e}")
```

### Calculate Distance

```python
# Calculate distance between two points
distance = center_manager.calculate_distance(
    lat1=19.0760,  # Mumbai
    lon1=72.8777,
    lat2=28.6139,  # Delhi
    lon2=77.2090
)
print(f"Distance: {distance:.2f} km")
```

## GPS Validation

The manager validates GPS coordinates within India boundaries:

- **Latitude**: 8.0 to 37.0 degrees
- **Longitude**: 68.0 to 97.0 degrees

Coordinates outside these bounds will raise a `ValueError`.

## Distance Calculation

The Haversine formula is used to calculate great-circle distances:

```
a = sin²(Δlat/2) + cos(lat1) × cos(lat2) × sin²(Δlon/2)
c = 2 × atan2(√a, √(1-a))
distance = R × c
```

Where:
- R = Earth radius (6371 km)
- Δlat = lat2 - lat1
- Δlon = lon2 - lon1

## Caching

Results are cached for 5 minutes (300 seconds) to improve performance:

- **Nearby centers**: Cached by user location and max distance
- **All centers**: Cached for alphabetical listing

Cache is automatically cleared when centers are created, updated, or deleted.

## Database Schema

The manager uses the `collection_centers` table:

```sql
CREATE TABLE collection_centers (
    center_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(255) NOT NULL,
    address TEXT NOT NULL,
    contact_number VARCHAR(20) NOT NULL,
    latitude DECIMAL(10, 8) NOT NULL,
    longitude DECIMAL(11, 8) NOT NULL,
    operating_hours VARCHAR(255) NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    CONSTRAINT india_bounds CHECK (
        latitude BETWEEN 8.0 AND 37.0 AND
        longitude BETWEEN 68.0 AND 97.0
    )
);
```

## Database Functions

The manager leverages PostgreSQL functions for efficient queries:

### calculate_distance_km

Calculates distance using Haversine formula:

```sql
SELECT calculate_distance_km(19.0760, 72.8777, 28.6139, 77.2090);
-- Returns: 1138.xx km
```

### get_nearby_centers

Returns centers sorted by distance:

```sql
SELECT * FROM get_nearby_centers(19.0760, 72.8777, 50.0);
-- Returns centers within 50 km, sorted by distance
```

## Error Handling

The manager raises specific exceptions:

- **ValueError**: Invalid GPS coordinates or outside India bounds
- **QueryExecutionError**: Database operation failures
- **Exception**: General errors (e.g., center not found)

## Performance

- **Caching**: 5-minute TTL reduces database queries
- **Database Functions**: Haversine calculation in PostgreSQL for efficiency
- **Indexed Queries**: Location-based indexes for fast proximity searches

## Requirements

- PostgreSQL 14+ with PostGIS or custom Haversine function
- Redis (optional, for production caching)
- Python 3.9+

## Related Components

- **DatabaseManager**: Connection pooling and transaction management
- **CacheService**: Redis caching (or in-memory fallback)
- **Admin API**: REST endpoints for CRUD operations
- **User API**: REST endpoints for proximity discovery
