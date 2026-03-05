-- Enhanced User Features & Rewards System Schema
-- PostgreSQL schema for points, rewards, notifications, collection centers, and enhanced features
-- This schema extends the existing SugandhSetu database

-- ============================================================================
-- POINTS AND REWARDS TABLES
-- ============================================================================

-- Points transactions table
CREATE TABLE IF NOT EXISTS points_transactions (
    transaction_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
    submission_id UUID NOT NULL,
    points_awarded INTEGER NOT NULL CHECK (points_awarded >= 0),
    balance_after INTEGER NOT NULL CHECK (balance_after >= 0),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    CONSTRAINT unique_submission_points UNIQUE (submission_id)
);

CREATE INDEX IF NOT EXISTS idx_points_user_id ON points_transactions(user_id);
CREATE INDEX IF NOT EXISTS idx_points_created_at ON points_transactions(created_at DESC);

COMMENT ON TABLE points_transactions IS 'Tracks all points awarded to users for waste submissions';
COMMENT ON COLUMN points_transactions.points_awarded IS 'Points awarded at 20 points per kilogram';
COMMENT ON COLUMN points_transactions.balance_after IS 'User total points balance after this transaction';

-- Milestones table
CREATE TABLE IF NOT EXISTS milestones (
    milestone_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    points_threshold INTEGER NOT NULL UNIQUE,
    reward_type VARCHAR(50) NOT NULL,
    description TEXT NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

COMMENT ON TABLE milestones IS 'Defines reward thresholds and types (certificate, gift hamper)';

-- User milestone achievements table
CREATE TABLE IF NOT EXISTS user_milestones (
    achievement_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
    milestone_id UUID NOT NULL REFERENCES milestones(milestone_id),
    achieved_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    CONSTRAINT unique_user_milestone UNIQUE (user_id, milestone_id)
);

CREATE INDEX IF NOT EXISTS idx_user_milestones_user_id ON user_milestones(user_id);

COMMENT ON TABLE user_milestones IS 'Tracks which milestones each user has achieved';

-- ============================================================================
-- NOTIFICATIONS TABLE
-- ============================================================================

CREATE TABLE IF NOT EXISTS notifications (
    notification_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
    notification_type VARCHAR(50) NOT NULL,
    message TEXT NOT NULL,
    metadata JSONB,
    is_read BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    read_at TIMESTAMP WITH TIME ZONE
);

CREATE INDEX IF NOT EXISTS idx_notifications_user_id ON notifications(user_id);
CREATE INDEX IF NOT EXISTS idx_notifications_created_at ON notifications(created_at DESC);
CREATE INDEX IF NOT EXISTS idx_notifications_unread ON notifications(user_id, is_read) WHERE is_read = FALSE;

COMMENT ON TABLE notifications IS 'User notifications for rewards, milestones, and system updates';
COMMENT ON COLUMN notifications.notification_type IS 'Type: milestone_achieved, certificate_ready, gift_hamper_eligible, system_update, event_reminder';

-- ============================================================================
-- EVENTS TABLE
-- ============================================================================

CREATE TABLE IF NOT EXISTS events (
    event_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    title VARCHAR(255) NOT NULL,
    description TEXT NOT NULL,
    event_date DATE NOT NULL,
    contact_info TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_events_date ON events(event_date);

COMMENT ON TABLE events IS 'Calendar events for community engagement and activities';

-- ============================================================================
-- GALLERY IMAGES TABLE
-- ============================================================================

CREATE TABLE IF NOT EXISTS gallery_images (
    image_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    image_path VARCHAR(500) NOT NULL,
    caption TEXT,
    display_order INTEGER DEFAULT 0,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_gallery_display_order ON gallery_images(display_order);

COMMENT ON TABLE gallery_images IS 'Photo gallery for platform activities and success stories';

-- ============================================================================
-- COLLECTION CENTERS TABLE
-- ============================================================================

CREATE TABLE IF NOT EXISTS collection_centers (
    center_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(255) NOT NULL,
    address TEXT NOT NULL,
    contact_number VARCHAR(20) NOT NULL,
    latitude DECIMAL(10, 8) NOT NULL,
    longitude DECIMAL(11, 8) NOT NULL,
    operating_hours VARCHAR(255) NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    CONSTRAINT valid_latitude CHECK (latitude BETWEEN -90 AND 90),
    CONSTRAINT valid_longitude CHECK (longitude BETWEEN -180 AND 180),
    CONSTRAINT india_bounds CHECK (
        latitude BETWEEN 8.0 AND 37.0 AND
        longitude BETWEEN 68.0 AND 97.0
    )
);

CREATE INDEX IF NOT EXISTS idx_collection_centers_location ON collection_centers(latitude, longitude);

COMMENT ON TABLE collection_centers IS 'Physical locations where users can drop off agro-waste';
COMMENT ON CONSTRAINT india_bounds ON collection_centers IS 'Ensures GPS coordinates are within India boundaries';

-- ============================================================================
-- SUBMISSIONS TABLE (extends existing with new fields)
-- ============================================================================

CREATE TABLE IF NOT EXISTS submissions (
    submission_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
    image_path VARCHAR(500) NOT NULL,
    weight_kg DECIMAL(10, 2) NOT NULL CHECK (weight_kg > 0),
    latitude DECIMAL(10, 8),
    longitude DECIMAL(11, 8),
    waste_type VARCHAR(50),
    classification_confidence DECIMAL(5, 4),
    needs_review BOOLEAN DEFAULT FALSE,
    points_awarded INTEGER,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_submissions_user_id ON submissions(user_id);
CREATE INDEX IF NOT EXISTS idx_submissions_created_at ON submissions(created_at DESC);
CREATE INDEX IF NOT EXISTS idx_submissions_needs_review ON submissions(needs_review) WHERE needs_review = TRUE;

COMMENT ON TABLE submissions IS 'User waste submissions with classification and points';
COMMENT ON COLUMN submissions.waste_type IS 'Classification: citrus_fruit or non_citrus_fruit';
COMMENT ON COLUMN submissions.classification_confidence IS 'ML model confidence score (0.0 to 1.0)';
COMMENT ON COLUMN submissions.needs_review IS 'Flagged for manual review if confidence < 0.70';

-- ============================================================================
-- CERTIFICATES TABLE
-- ============================================================================

CREATE TABLE IF NOT EXISTS certificates (
    certificate_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
    milestone_points INTEGER NOT NULL,
    achievement_date TIMESTAMP WITH TIME ZONE NOT NULL,
    pdf_path VARCHAR(500) NOT NULL,
    generated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_certificates_user_id ON certificates(user_id);

COMMENT ON TABLE certificates IS 'Generated PDF certificates for milestone achievements';

-- ============================================================================
-- PRODUCT RECOMMENDATIONS TABLE (static data)
-- ============================================================================

CREATE TABLE IF NOT EXISTS product_recommendations (
    recommendation_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    waste_type VARCHAR(50) NOT NULL,
    product_name VARCHAR(255) NOT NULL,
    description TEXT NOT NULL,
    economic_value_inr DECIMAL(10, 2),
    processing_method TEXT
);

COMMENT ON TABLE product_recommendations IS 'Product recommendations based on waste classification';

-- ============================================================================
-- MATERIALIZED VIEW FOR USER POINTS BALANCE
-- ============================================================================

CREATE MATERIALIZED VIEW IF NOT EXISTS user_points_balance AS
SELECT 
    user_id,
    COALESCE(SUM(points_awarded), 0) as total_points,
    COUNT(*) as transaction_count,
    MAX(created_at) as last_transaction_at
FROM points_transactions
GROUP BY user_id;

CREATE UNIQUE INDEX IF NOT EXISTS idx_user_points_balance_user_id ON user_points_balance(user_id);

COMMENT ON MATERIALIZED VIEW user_points_balance IS 'Fast lookup for user points balance (refreshed after transactions)';

-- ============================================================================
-- DATABASE FUNCTIONS
-- ============================================================================

-- Function to get user points balance efficiently
CREATE OR REPLACE FUNCTION get_user_points_balance(p_user_id UUID)
RETURNS INTEGER AS $$
DECLARE
    balance INTEGER;
BEGIN
    SELECT total_points INTO balance
    FROM user_points_balance
    WHERE user_id = p_user_id;
    
    RETURN COALESCE(balance, 0);
END;
$$ LANGUAGE plpgsql;

COMMENT ON FUNCTION get_user_points_balance IS 'Returns current points balance for a user from materialized view';

-- Function to calculate distance using Haversine formula
CREATE OR REPLACE FUNCTION calculate_distance_km(
    lat1 DECIMAL, lon1 DECIMAL,
    lat2 DECIMAL, lon2 DECIMAL
)
RETURNS DECIMAL AS $$
DECLARE
    earth_radius CONSTANT DECIMAL := 6371.0;
    dlat DECIMAL;
    dlon DECIMAL;
    a DECIMAL;
    c DECIMAL;
BEGIN
    dlat := radians(lat2 - lat1);
    dlon := radians(lon2 - lon1);
    
    a := sin(dlat/2) * sin(dlat/2) + 
         cos(radians(lat1)) * cos(radians(lat2)) * 
         sin(dlon/2) * sin(dlon/2);
    
    c := 2 * atan2(sqrt(a), sqrt(1-a));
    
    RETURN earth_radius * c;
END;
$$ LANGUAGE plpgsql IMMUTABLE;

COMMENT ON FUNCTION calculate_distance_km IS 'Calculates distance in kilometers using Haversine formula (Earth radius 6371 km)';

-- Function to get nearby collection centers
CREATE OR REPLACE FUNCTION get_nearby_centers(
    user_lat DECIMAL,
    user_lon DECIMAL,
    max_distance_km DECIMAL DEFAULT NULL
)
RETURNS TABLE (
    center_id UUID,
    name VARCHAR,
    address TEXT,
    contact_number VARCHAR,
    latitude DECIMAL,
    longitude DECIMAL,
    operating_hours VARCHAR,
    distance_km DECIMAL
) AS $$
BEGIN
    RETURN QUERY
    SELECT 
        cc.center_id,
        cc.name,
        cc.address,
        cc.contact_number,
        cc.latitude,
        cc.longitude,
        cc.operating_hours,
        calculate_distance_km(user_lat, user_lon, cc.latitude, cc.longitude) as distance_km
    FROM collection_centers cc
    WHERE max_distance_km IS NULL 
       OR calculate_distance_km(user_lat, user_lon, cc.latitude, cc.longitude) <= max_distance_km
    ORDER BY distance_km;
END;
$$ LANGUAGE plpgsql;

COMMENT ON FUNCTION get_nearby_centers IS 'Returns collection centers sorted by distance from user location';

-- Function to refresh user points balance materialized view
CREATE OR REPLACE FUNCTION refresh_user_points_balance()
RETURNS TRIGGER AS $$
BEGIN
    REFRESH MATERIALIZED VIEW CONCURRENTLY user_points_balance;
    RETURN NULL;
END;
$$ LANGUAGE plpgsql;

-- Trigger to refresh points balance after transactions
DROP TRIGGER IF EXISTS refresh_points_balance_trigger ON points_transactions;
CREATE TRIGGER refresh_points_balance_trigger
AFTER INSERT ON points_transactions
FOR EACH STATEMENT
EXECUTE FUNCTION refresh_user_points_balance();

COMMENT ON TRIGGER refresh_points_balance_trigger ON points_transactions IS 'Automatically refreshes user_points_balance materialized view after points transactions';

-- Function to automatically update updated_at timestamp for events
CREATE OR REPLACE FUNCTION update_events_updated_at()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS update_events_updated_at_trigger ON events;
CREATE TRIGGER update_events_updated_at_trigger
    BEFORE UPDATE ON events
    FOR EACH ROW
    EXECUTE FUNCTION update_events_updated_at();

-- Function to automatically update updated_at timestamp for collection centers
CREATE OR REPLACE FUNCTION update_collection_centers_updated_at()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS update_collection_centers_updated_at_trigger ON collection_centers;
CREATE TRIGGER update_collection_centers_updated_at_trigger
    BEFORE UPDATE ON collection_centers
    FOR EACH ROW
    EXECUTE FUNCTION update_collection_centers_updated_at();

-- ============================================================================
-- DEFAULT DATA INSERTION
-- ============================================================================

-- Insert default milestones (500 points certificate, 1000 points gift hamper)
INSERT INTO milestones (points_threshold, reward_type, description) VALUES
    (500, 'certificate', 'Certificate of Achievement for 500 points'),
    (1000, 'gift_hamper', 'Gift Hamper eligibility for 1000 points')
ON CONFLICT (points_threshold) DO NOTHING;

-- Insert default product recommendations for citrus fruit
INSERT INTO product_recommendations (waste_type, product_name, description, economic_value_inr, processing_method) VALUES
    ('citrus_fruit', 'Essential Oil Extraction', 'Extract aromatic oils from citrus peels for perfumes and aromatherapy', 150.00, 'Steam distillation or cold pressing'),
    ('citrus_fruit', 'Scented Candles', 'Create natural scented candles using citrus peel wax and oils', 80.00, 'Wax extraction and molding'),
    ('citrus_fruit', 'Aroma Perfume', 'Produce natural perfumes and air fresheners from citrus essence', 200.00, 'Essence extraction and blending')
ON CONFLICT DO NOTHING;

-- Insert default product recommendations for non-citrus fruit
INSERT INTO product_recommendations (waste_type, product_name, description, economic_value_inr, processing_method) VALUES
    ('non_citrus_fruit', 'Organic Compost', 'Convert fruit waste into nutrient-rich compost for agriculture', 50.00, 'Aerobic decomposition'),
    ('non_citrus_fruit', 'Bio-Fertilizer', 'Produce organic bio-fertilizer for sustainable farming', 75.00, 'Microbial fermentation')
ON CONFLICT DO NOTHING;

-- ============================================================================
-- SCHEMA VERIFICATION QUERIES
-- ============================================================================

-- Verify all tables exist
DO $$
DECLARE
    missing_tables TEXT[];
    required_tables TEXT[] := ARRAY[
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
    FOREACH tbl IN ARRAY required_tables
    LOOP
        IF NOT EXISTS (SELECT 1 FROM information_schema.tables WHERE table_name = tbl) THEN
            missing_tables := array_append(missing_tables, tbl);
        END IF;
    END LOOP;
    
    IF array_length(missing_tables, 1) > 0 THEN
        RAISE NOTICE 'Missing tables: %', array_to_string(missing_tables, ', ');
    ELSE
        RAISE NOTICE 'All required tables created successfully';
    END IF;
END $$;
