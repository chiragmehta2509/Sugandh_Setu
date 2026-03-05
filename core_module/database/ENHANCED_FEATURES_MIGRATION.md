# Enhanced User Features & Rewards System - Database Migration

This directory contains the database migration scripts for the Enhanced User Features & Rewards System, which extends the SugandhSetu platform with gamification, rewards, notifications, collection centers, and enhanced features.

## Overview

The migration creates the following database objects:

### Tables (10)
1. **points_transactions** - Tracks all points awarded to users (20 points per kg)
2. **milestones** - Defines reward thresholds (500 points certificate, 1000 points gift hamper)
3. **user_milestones** - Tracks which milestones users have achieved
4. **notifications** - User notifications for rewards and system updates
5. **events** - Calendar events for community engagement
6. **gallery_images** - Photo gallery for platform activities
7. **collection_centers** - Physical waste collection locations with GPS
8. **submissions** - User waste submissions with classification and points
9. **certificates** - Generated PDF certificates for milestone achievements
10. **product_recommendations** - Product suggestions based on waste type

### Views (1)
- **user_points_balance** (materialized) - Fast lookup for user points balance

### Functions (6)
- **get_user_points_balance(user_id)** - Returns current points balance
- **calculate_distance_km(lat1, lon1, lat2, lon2)** - Haversine distance calculation
- **get_nearby_centers(user_lat, user_lon, max_distance)** - Returns sorted collection centers
- **refresh_user_points_balance()** - Refreshes materialized view
- **update_events_updated_at()** - Auto-updates event timestamps
- **update_collection_centers_updated_at()** - Auto-updates center timestamps

### Indexes (14)
Performance-optimized indexes on all foreign keys, timestamps, and frequently queried columns.

### Default Data
- 2 milestone definitions (500 points, 1000 points)
- 5 product recommendations (3 citrus, 2 non-citrus)

## Files

- **enhanced_features_schema.sql** - Complete schema creation script
- **enhanced_features_rollback.sql** - Complete rollback script
- **migrate_enhanced_features.py** - Python migration management script
- **ENHANCED_FEATURES_MIGRATION.md** - This documentation file

## Prerequisites

1. PostgreSQL 14+ database
2. Existing SugandhSetu core schema (users, sessions tables)
3. Python 3.9+ with psycopg2 installed
4. Database credentials configured in `config.py`

## Usage

### Option 1: Using Python Migration Script (Recommended)

The Python script provides interactive migration management with status checking and verification.

#### Check Migration Status
```bash
python core_module/database/migrate_enhanced_features.py status
```

#### Apply Migration
```bash
python core_module/database/migrate_enhanced_features.py apply
```

This will:
- Check current migration status
- Warn if tables already exist
- Execute the schema creation script
- Verify all tables were created
- Display summary

#### Rollback Migration
```bash
python core_module/database/migrate_enhanced_features.py rollback
```

⚠️ **WARNING**: This permanently deletes all data in the Enhanced Features tables!

This will:
- Check current migration status
- Warn about data loss
- Require confirmation
- Execute the rollback script
- Verify all tables were removed

### Option 2: Using SQL Files Directly

If you prefer to run SQL files directly:

#### Apply Migration
```bash
psql -h localhost -U your_user -d sugandhsetu -f core_module/database/enhanced_features_schema.sql
```

#### Rollback Migration
```bash
psql -h localhost -U your_user -d sugandhsetu -f core_module/database/enhanced_features_rollback.sql
```

### Verification

After applying the migration, verify it was successful:

```bash
python verify_enhanced_features_migration.py
```

This verification script checks:
- ✓ All 10 tables exist
- ✓ All 14 indexes exist
- ✓ All 6 functions exist and work correctly
- ✓ Materialized view exists
- ✓ Default data is inserted (2 milestones, 5 recommendations)
- ✓ Constraints are enforced (positive points, India GPS bounds, etc.)

## Database Schema Details

### Points System

**Points Calculation**: 20 points per kilogram of waste submitted

**Milestones**:
- 500 points → Certificate of Achievement (PDF generated)
- 1000 points → Gift Hamper eligibility (notification sent)

**Points Transactions**:
- Atomic with submission completion
- Prevents duplicate awards (unique constraint on submission_id)
- Tracks running balance after each transaction
- Indexed for fast user history queries

### Collection Centers

**GPS Validation**:
- Latitude: 8.0 to 37.0 (India bounds)
- Longitude: 68.0 to 97.0 (India bounds)
- Enforced by CHECK constraint

**Distance Calculation**:
- Uses Haversine formula
- Earth radius: 6371 km
- Returns distance in kilometers with high precision

### Waste Classification

**Types**:
- `citrus_fruit` - Citrus fruits (oranges, lemons, etc.)
- `non_citrus_fruit` - Non-citrus fruits

**Confidence Scoring**:
- Range: 0.0 to 1.0 (0% to 100%)
- Threshold: 0.70 (70%)
- Below threshold → flagged for manual review

**Product Recommendations**:
- Citrus: Essential Oil Extraction, Scented Candles, Aroma Perfume
- Non-Citrus: Organic Compost, Bio-Fertilizer

### Notifications

**Types**:
- `milestone_achieved` - User reached a milestone
- `certificate_ready` - Certificate PDF is available
- `gift_hamper_eligible` - User can claim gift hamper
- `system_update` - Platform announcements
- `event_reminder` - Upcoming event notifications

**Features**:
- Read/unread tracking
- Metadata stored as JSONB for flexibility
- Indexed for fast unread queries
- Reverse chronological ordering

## Performance Considerations

### Materialized View
The `user_points_balance` materialized view provides O(1) lookup for user points balance instead of aggregating transactions on every query.

**Refresh Strategy**:
- Automatically refreshed after each points transaction (trigger)
- Uses CONCURRENTLY to avoid blocking reads
- Unique index on user_id for fast lookups

### Indexes
All foreign keys, timestamps, and frequently queried columns are indexed:
- User lookups: O(log n) instead of O(n)
- Date range queries: Efficient with DESC indexes
- Unread notifications: Partial index for efficiency

### Caching Recommendations
- Collection centers: Cache for 5 minutes (data rarely changes)
- User statistics: Cache for 5 minutes
- Platform statistics: Cache for 1 minute (admin dashboard)

## Data Integrity

### Constraints
- **Positive Points**: `points_awarded >= 0` and `balance_after >= 0`
- **Positive Weight**: `weight_kg > 0`
- **Valid GPS**: Latitude [-90, 90], Longitude [-180, 180]
- **India Bounds**: Lat [8, 37], Lon [68, 97]
- **Unique Submission Points**: Prevents duplicate point awards
- **Unique User Milestones**: User can achieve each milestone only once

### Foreign Keys
All foreign keys use `ON DELETE CASCADE` to maintain referential integrity:
- Deleting a user removes their points, notifications, submissions, etc.
- Deleting a milestone removes user achievements of that milestone

### Transactions
The Points Engine uses database transactions to ensure atomicity:
- Points awarded and submission completion are atomic
- Rollback on failure prevents inconsistent state

## Troubleshooting

### Migration Fails with "relation already exists"
The schema uses `IF NOT EXISTS` clauses, so this shouldn't happen. If it does:
1. Check migration status: `python migrate_enhanced_features.py status`
2. If partially applied, you can safely re-run the migration
3. Or rollback and re-apply: `rollback` then `apply`

### Function Tests Fail
If distance calculation test fails:
- Verify PostGIS is not interfering with trigonometric functions
- Check that `radians()`, `sin()`, `cos()`, `atan2()`, `sqrt()` are available
- Test manually: `SELECT calculate_distance_km(19.0760, 72.8777, 28.7041, 77.1025);`
- Expected result: ~1150 km (Mumbai to Delhi)

### Materialized View Not Refreshing
If the materialized view doesn't update after transactions:
1. Check trigger exists: `\d points_transactions` in psql
2. Manually refresh: `REFRESH MATERIALIZED VIEW CONCURRENTLY user_points_balance;`
3. Check for errors in PostgreSQL logs

### Constraint Violations
If you encounter constraint violations during normal operation:
- **Negative points**: Check Points Engine calculation logic
- **GPS out of bounds**: Validate coordinates before insertion
- **Duplicate submission points**: Check for race conditions in submission processing

## Rollback Considerations

⚠️ **WARNING**: Rollback permanently deletes all data!

Before rolling back:
1. **Backup your data**: `pg_dump` the database
2. **Export important data**: Points history, certificates, etc.
3. **Notify users**: If in production, inform users of downtime

The rollback script:
- Drops all triggers first (prevents errors)
- Drops all functions
- Drops materialized view
- Drops tables in reverse dependency order (CASCADE)
- Verifies all objects are removed

## Integration with Existing Schema

This migration extends the existing SugandhSetu schema:

**Depends On**:
- `users` table (for foreign keys)
- `sessions` table (for authentication)

**Does Not Modify**:
- Existing tables remain unchanged
- No data migration required
- Backward compatible with existing code

**New Relationships**:
- `points_transactions.user_id` → `users.user_id`
- `user_milestones.user_id` → `users.user_id`
- `notifications.user_id` → `users.user_id`
- `submissions.user_id` → `users.user_id`
- `certificates.user_id` → `users.user_id`

## Next Steps

After successful migration:

1. **Verify Migration**: Run `python verify_enhanced_features_migration.py`
2. **Test Functions**: Test distance calculation and points balance functions
3. **Implement Backend**: Create Points Engine, Notification Service, etc.
4. **Create API Endpoints**: Implement REST API for new features
5. **Update Frontend**: Build UI components for rewards, notifications, etc.

## Support

For issues or questions:
1. Check verification output for specific errors
2. Review PostgreSQL logs for detailed error messages
3. Ensure database user has CREATE privileges
4. Verify PostgreSQL version is 14+

## References

- **Requirements**: `.kiro/specs/enhanced-user-features-rewards/requirements.md`
- **Design**: `.kiro/specs/enhanced-user-features-rewards/design.md`
- **Tasks**: `.kiro/specs/enhanced-user-features-rewards/tasks.md`
- **Haversine Formula**: https://en.wikipedia.org/wiki/Haversine_formula
- **PostgreSQL Materialized Views**: https://www.postgresql.org/docs/current/sql-creatematerializedview.html
