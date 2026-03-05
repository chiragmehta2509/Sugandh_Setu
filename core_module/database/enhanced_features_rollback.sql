-- Enhanced User Features & Rewards System Rollback Script
-- PostgreSQL rollback script to remove all tables, views, functions, and triggers
-- WARNING: This will permanently delete all data in these tables

-- ============================================================================
-- DROP TRIGGERS
-- ============================================================================

DROP TRIGGER IF EXISTS refresh_points_balance_trigger ON points_transactions;
DROP TRIGGER IF EXISTS update_events_updated_at_trigger ON events;
DROP TRIGGER IF EXISTS update_collection_centers_updated_at_trigger ON collection_centers;

-- ============================================================================
-- DROP FUNCTIONS
-- ============================================================================

DROP FUNCTION IF EXISTS get_user_points_balance(UUID);
DROP FUNCTION IF EXISTS calculate_distance_km(DECIMAL, DECIMAL, DECIMAL, DECIMAL);
DROP FUNCTION IF EXISTS get_nearby_centers(DECIMAL, DECIMAL, DECIMAL);
DROP FUNCTION IF EXISTS refresh_user_points_balance();
DROP FUNCTION IF EXISTS update_events_updated_at();
DROP FUNCTION IF EXISTS update_collection_centers_updated_at();

-- ============================================================================
-- DROP MATERIALIZED VIEW
-- ============================================================================

DROP MATERIALIZED VIEW IF EXISTS user_points_balance;

-- ============================================================================
-- DROP TABLES (in reverse dependency order)
-- ============================================================================

-- Drop tables with foreign key dependencies first
DROP TABLE IF EXISTS certificates CASCADE;
DROP TABLE IF EXISTS user_milestones CASCADE;
DROP TABLE IF EXISTS notifications CASCADE;
DROP TABLE IF EXISTS points_transactions CASCADE;

-- Drop independent tables
DROP TABLE IF EXISTS product_recommendations CASCADE;
DROP TABLE IF EXISTS submissions CASCADE;
DROP TABLE IF EXISTS collection_centers CASCADE;
DROP TABLE IF EXISTS gallery_images CASCADE;
DROP TABLE IF EXISTS events CASCADE;
DROP TABLE IF EXISTS milestones CASCADE;

-- ============================================================================
-- VERIFICATION
-- ============================================================================

DO $$
DECLARE
    remaining_tables TEXT[];
    check_tables TEXT[] := ARRAY[
        'points_transactions',
        'milestones',
        'user_milestones',
        'notifications',
        'events',
        'gallery_images',
        'collection_centers',
        'submissions',
        'certificates',
        'product_recommendations'
    ];
    tbl TEXT;
BEGIN
    FOREACH tbl IN ARRAY check_tables
    LOOP
        IF EXISTS (SELECT 1 FROM information_schema.tables WHERE table_name = tbl) THEN
            remaining_tables := array_append(remaining_tables, tbl);
        END IF;
    END LOOP;
    
    IF array_length(remaining_tables, 1) > 0 THEN
        RAISE WARNING 'Failed to drop tables: %', array_to_string(remaining_tables, ', ');
    ELSE
        RAISE NOTICE 'All Enhanced Features tables successfully dropped';
    END IF;
END $$;
