# Design Document: Enhanced User Features & Rewards System

## Overview

The Enhanced User Features & Rewards System extends the SugandhSetu platform with gamification, improved navigation, collection center discovery, enhanced waste classification, and administrative capabilities. This system builds upon the existing core module infrastructure (React 18 + Vite frontend, Flask backend, PostgreSQL database, Redis caching) to increase user engagement, provide actionable insights, and facilitate waste collection logistics.

### Key Design Goals

- Implement a points-based rewards system with milestone achievements (500 points certificate, 1000 points gift hamper)
- Provide intuitive navigation menu for accessing platform features (About, Notifications, Events, Gallery, Statistics)
- Enable collection center discovery with GPS-based proximity sorting
- Enhance waste classification with citrus/non-citrus categorization and product recommendations
- Generate comprehensive PDF reports with embedded images and complete submission details
- Deliver admin dashboard with real-time statistics and user engagement metrics
- Maintain performance under load (100 concurrent users, 50 concurrent submissions)
- Ensure mobile responsiveness and accessibility compliance
- Protect user privacy with AES-256 encryption and secure admin access

### System Context

This system integrates with existing SugandhSetu components:
- **Authentication Service**: Leverages existing user authentication and RBAC
- **Database Manager**: Uses existing connection pooling and transaction management
- **Validation Framework**: Extends existing input validation for new data types
- **Report Generator**: Enhances existing report generation with new features
- **Frontend Infrastructure**: Builds on React 18 + Vite with existing component patterns

## Architecture

### High-Level Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     React Frontend                           │
│  (Menu, Dashboard, Notifications, Gallery, Admin UI)        │
└─────────────────────────────────────────────────────────────┘
                              │
                              │ HTTPS/REST API
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                     Flask API Gateway                        │
│            (Routing, Auth Middleware, CORS)                  │
└─────────────────────────────────────────────────────────────┘
                              │
        ┌─────────────────────┼─────────────────────┐
        │                     │                     │
        ▼                     ▼                     ▼
┌──────────────┐    ┌──────────────────┐    ┌──────────────┐
│   Points     │    │   Collection     │    │   Enhanced   │
│   Engine     │    │   Center Mgr     │    │   Report Gen │
└──────────────┘    └──────────────────┘    └──────────────┘
        │                     │                     │
        └─────────────────────┼─────────────────────┘
                              ▼
                    ┌──────────────────┐
                    │  Database        │
                    │   Manager        │
                    └──────────────────┘
                              │
        ┌─────────────────────┼─────────────────────┐
        │                     │                     │
        ▼                     ▼                     ▼
┌──────────────┐    ┌──────────────┐    ┌──────────────┐
│  PostgreSQL  │    │    Redis     │    │   Storage    │
│   Database   │    │    Cache     │    │   (S3/Local) │
└──────────────┘    └──────────────┘    └──────────────┘
```

### Component Interaction Flow

1. **Submission Flow**: User submits waste → Waste Classifier → Points Engine → Notification Service → Report Generator
2. **Rewards Flow**: Points Engine checks milestones → Certificate Generator / Notification Service → User Dashboard
3. **Collection Center Flow**: User requests centers → GPS Service → Distance Calculator → Sorted Results
4. **Admin Flow**: Admin Dashboard → Statistics Aggregator → Database Queries → Real-time Metrics Display


### Technology Stack Extensions

Building on existing core module stack:
- **Frontend**: React 18, Vite, React Router v6, Zustand (state management), Chart.js (statistics visualization)
- **Backend**: Flask 2.x, Flask-CORS, Flask-Limiter (rate limiting)
- **Database**: PostgreSQL 14+ (new tables for points, notifications, events, gallery, collection centers)
- **Caching**: Redis (session cache, collection center cache, statistics cache)
- **PDF Generation**: ReportLab or WeasyPrint for enhanced reports with image embedding
- **GPS**: Haversine formula for distance calculations (Earth radius 6371 km)
- **Image Processing**: Pillow for image resizing and optimization in reports

## Components and Interfaces

### 1. Points Engine Component

The Points Engine calculates and awards points for waste submissions, tracks milestones, and triggers rewards.

#### Responsibilities

- Calculate points at 20 points per kilogram with 2 decimal precision
- Award points atomically with submission completion using database transactions
- Track milestone achievements (500 points, 1000 points)
- Trigger certificate generation at 500 points
- Trigger gift hamper notification at 1000 points
- Maintain points transaction history with timestamps and submission references
- Prevent duplicate points awards for same submission
- Calculate points within 1 second of submission completion

#### Public Interface

```python
class PointsEngine:
    def __init__(self, db_manager: DatabaseManager, notification_service: NotificationService):
        """Initialize points engine with dependencies"""
        
    def calculate_points(self, weight_kg: float) -> int:
        """Calculate points for waste weight (20 points per kg, rounded to 2 decimals)"""
        
    def award_points(self, user_id: str, submission_id: str, weight_kg: float) -> PointsTransaction:
        """Award points for submission and check milestones (atomic transaction)"""
        
    def get_user_balance(self, user_id: str) -> int:
        """Get current points balance for user"""
        
    def get_points_history(self, user_id: str, page: int = 1, page_size: int = 50) -> List[PointsTransaction]:
        """Get paginated points transaction history"""
        
    def check_milestone(self, user_id: str, new_balance: int) -> Optional[Milestone]:
        """Check if user reached a milestone with new balance"""
        
    def get_milestone_progress(self, user_id: str) -> MilestoneProgress:
        """Get progress toward next milestone"""
```

#### Data Models

```python
@dataclass
class PointsTransaction:
    transaction_id: str  # UUID
    user_id: str
    submission_id: str
    points_awarded: int
    balance_after: int
    created_at: datetime
    
@dataclass
class Milestone:
    milestone_id: str
    points_threshold: int
    reward_type: str  # 'certificate', 'gift_hamper'
    description: str
    
@dataclass
class MilestoneProgress:
    current_points: int
    next_milestone: int
    points_needed: int
    progress_percentage: float
    achieved_milestones: List[Milestone]
```


### 2. Notification Service Component

The Notification Service manages user notifications for rewards, system updates, and milestone achievements.

#### Responsibilities

- Create notifications for milestone achievements within 10 seconds
- Deliver notifications to Notification Center immediately
- Send email notifications within 5 minutes (if enabled)
- Mark notifications as read/unread
- Support pagination for notification lists (20 per page)
- Retry failed deliveries up to 3 times with exponential backoff
- Store notification metadata (type, timestamp, message content)

#### Public Interface

```python
class NotificationService:
    def __init__(self, db_manager: DatabaseManager, email_service: EmailService):
        """Initialize notification service with dependencies"""
        
    def create_notification(
        self, 
        user_id: str, 
        notification_type: NotificationType, 
        message: str,
        metadata: dict = None
    ) -> Notification:
        """Create and deliver notification"""
        
    def get_user_notifications(
        self, 
        user_id: str, 
        page: int = 1, 
        page_size: int = 20,
        unread_only: bool = False
    ) -> List[Notification]:
        """Get paginated notifications for user"""
        
    def mark_as_read(self, notification_id: str) -> None:
        """Mark notification as read"""
        
    def get_unread_count(self, user_id: str) -> int:
        """Get count of unread notifications"""
```

#### Data Models

```python
class NotificationType(Enum):
    MILESTONE_ACHIEVED = "milestone_achieved"
    CERTIFICATE_READY = "certificate_ready"
    GIFT_HAMPER_ELIGIBLE = "gift_hamper_eligible"
    SYSTEM_UPDATE = "system_update"
    EVENT_REMINDER = "event_reminder"

@dataclass
class Notification:
    notification_id: str  # UUID
    user_id: str
    notification_type: NotificationType
    message: str
    metadata: dict
    is_read: bool
    created_at: datetime
    read_at: Optional[datetime]
```

### 3. Collection Center Manager Component

The Collection Center Manager handles collection center data and provides proximity-based discovery.

#### Responsibilities

- Store and manage collection center data (name, address, contact, GPS, hours)
- Calculate distances using Haversine formula (Earth radius 6371 km)
- Sort centers by distance from user location
- Provide fallback alphabetical sorting when GPS unavailable
- Cache collection center data for 5 minutes
- Validate GPS coordinates within India boundaries
- Support admin CRUD operations for centers
- Prevent deletion of centers referenced in submissions

#### Public Interface

```python
class CollectionCenterManager:
    def __init__(self, db_manager: DatabaseManager, cache_service: CacheService):
        """Initialize collection center manager"""
        
    def create_center(self, center_data: CollectionCenterData) -> CollectionCenter:
        """Create new collection center (admin only)"""
        
    def update_center(self, center_id: str, center_data: CollectionCenterData) -> CollectionCenter:
        """Update collection center (admin only)"""
        
    def delete_center(self, center_id: str) -> None:
        """Delete collection center if not referenced (admin only)"""
        
    def get_nearby_centers(
        self, 
        user_lat: float, 
        user_lon: float,
        max_distance_km: Optional[float] = None
    ) -> List[CollectionCenterWithDistance]:
        """Get centers sorted by distance from user location"""
        
    def get_all_centers(self) -> List[CollectionCenter]:
        """Get all centers in alphabetical order"""
        
    def calculate_distance(self, lat1: float, lon1: float, lat2: float, lon2: float) -> float:
        """Calculate distance in km using Haversine formula"""
```

#### Data Models

```python
@dataclass
class CollectionCenter:
    center_id: str  # UUID
    name: str
    address: str
    contact_number: str
    latitude: float
    longitude: float
    operating_hours: str
    created_at: datetime
    updated_at: datetime
    
@dataclass
class CollectionCenterWithDistance:
    center: CollectionCenter
    distance_km: float
    
@dataclass
class CollectionCenterData:
    name: str
    address: str
    contact_number: str
    latitude: float
    longitude: float
    operating_hours: str
```


### 4. Waste Classifier Component

The Waste Classifier categorizes waste as citrus or non-citrus fruit and provides confidence scores.

#### Responsibilities

- Classify waste images as citrus fruit or non-citrus fruit
- Return classification within 3 seconds of analysis completion
- Provide confidence score (0-100%)
- Flag results with confidence < 70% for manual review
- Store classification result with submission record
- Integrate with existing image analysis pipeline

#### Public Interface

```python
class WasteClassifier:
    def __init__(self, model_service: ModelService):
        """Initialize waste classifier with ML model"""
        
    def classify_waste(self, image_path: str) -> ClassificationResult:
        """Classify waste image as citrus or non-citrus"""
        
    def needs_manual_review(self, confidence: float) -> bool:
        """Check if confidence score requires manual review"""
```

#### Data Models

```python
class WasteType(Enum):
    CITRUS_FRUIT = "citrus_fruit"
    NON_CITRUS_FRUIT = "non_citrus_fruit"

@dataclass
class ClassificationResult:
    waste_type: WasteType
    confidence: float  # 0.0 to 1.0
    needs_review: bool
    classified_at: datetime
```

### 5. Product Recommender Component

The Product Recommender suggests products based on waste classification.

#### Responsibilities

- Recommend oil extraction, candle making, aroma perfume for citrus fruit
- Recommend composting, bio-fertilizer for non-citrus fruit
- Include product descriptions and economic value estimates
- Display recommendations in analysis results

#### Public Interface

```python
class ProductRecommender:
    def get_recommendations(self, waste_type: WasteType) -> List[ProductRecommendation]:
        """Get product recommendations based on waste type"""
```

#### Data Models

```python
@dataclass
class ProductRecommendation:
    product_name: str
    description: str
    economic_value_inr: Optional[float]
    processing_method: str
```

### 6. Enhanced Report Generator Component

The Enhanced Report Generator extends the existing report generator with new features for comprehensive submission reports.

#### Responsibilities

- Embed uploaded waste images in PDF reports
- Include user details (name, contact, location)
- Include waste classification and confidence score
- Include all product recommendations
- Include points earned and total balance
- Include submission timestamp and unique identifier
- Include SugandhSetu logo and branding
- Resize images > 1MB while maintaining aspect ratio
- Generate reports within 5 seconds
- Format for A4 paper size

#### Public Interface

```python
class EnhancedReportGenerator:
    def __init__(
        self, 
        db_manager: DatabaseManager, 
        storage_service: StorageService,
        template_engine: TemplateEngine
    ):
        """Initialize enhanced report generator"""
        
    def generate_submission_report(
        self, 
        submission_id: str,
        include_image: bool = True
    ) -> Report:
        """Generate comprehensive PDF report for submission"""
        
    def embed_image(self, image_path: str, max_size_mb: float = 1.0) -> bytes:
        """Embed and optimize image for PDF"""
```


### 7. Certificate Generator Component

The Certificate Generator creates PDF certificates for milestone achievements.

#### Responsibilities

- Generate PDF certificate at 500 points milestone
- Include user name, achievement date, points milestone
- Include unique certificate identifier for verification
- Make certificate available within 5 seconds
- Store certificate PDF for future access
- Trigger notification about certificate availability

#### Public Interface

```python
class CertificateGenerator:
    def __init__(self, storage_service: StorageService, template_engine: TemplateEngine):
        """Initialize certificate generator"""
        
    def generate_certificate(
        self, 
        user_id: str, 
        milestone: Milestone,
        achievement_date: datetime
    ) -> Certificate:
        """Generate PDF certificate for milestone achievement"""
        
    def get_certificate(self, certificate_id: str) -> Certificate:
        """Retrieve existing certificate"""
```

#### Data Models

```python
@dataclass
class Certificate:
    certificate_id: str  # UUID
    user_id: str
    milestone_points: int
    achievement_date: datetime
    pdf_path: str
    generated_at: datetime
```

### 8. Statistics Aggregator Component

The Statistics Aggregator calculates user and platform statistics for dashboards.

#### Responsibilities

- Calculate user statistics (total waste, points, submissions, timeline)
- Calculate platform statistics (total users, waste collected, points distributed)
- Calculate user engagement metrics (DAU, retention rate, submission frequency)
- Cache statistics with appropriate TTL (user: 5 min, platform: 1 min)
- Support date range filtering
- Generate timeline charts for 12-month submission history

#### Public Interface

```python
class StatisticsAggregator:
    def __init__(self, db_manager: DatabaseManager, cache_service: CacheService):
        """Initialize statistics aggregator"""
        
    def get_user_statistics(self, user_id: str) -> UserStatistics:
        """Get comprehensive statistics for user"""
        
    def get_platform_statistics(self) -> PlatformStatistics:
        """Get platform-wide statistics (admin only)"""
        
    def get_engagement_metrics(self, days: int = 30) -> EngagementMetrics:
        """Get user engagement metrics (admin only)"""
        
    def get_submission_timeline(self, user_id: str, months: int = 12) -> List[TimelinePoint]:
        """Get submission timeline for chart"""
```

#### Data Models

```python
@dataclass
class UserStatistics:
    total_waste_kg: float
    total_points: int
    total_submissions: int
    current_milestone_progress: MilestoneProgress
    submission_timeline: List[TimelinePoint]
    
@dataclass
class PlatformStatistics:
    total_users: int
    total_waste_kg: float
    total_points_distributed: int
    active_collection_centers: int
    recent_submissions: List[RecentSubmission]
    daily_active_users: int
    
@dataclass
class EngagementMetrics:
    daily_active_users: List[DailyMetric]
    avg_submissions_per_user: float
    retention_rate: float
    avg_time_between_submissions_days: float
    users_by_points_tier: Dict[str, int]
    
@dataclass
class TimelinePoint:
    date: str  # YYYY-MM format
    submission_count: int
    total_weight_kg: float
    
@dataclass
class RecentSubmission:
    submission_id: str
    username: str
    weight_kg: float
    submitted_at: datetime
```


## Data Models

### Database Schema Extensions

The following tables extend the existing schema to support new features:

```sql
-- Points transactions table
CREATE TABLE points_transactions (
    transaction_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
    submission_id UUID NOT NULL,
    points_awarded INTEGER NOT NULL CHECK (points_awarded >= 0),
    balance_after INTEGER NOT NULL CHECK (balance_after >= 0),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    CONSTRAINT unique_submission_points UNIQUE (submission_id)
);

CREATE INDEX idx_points_user_id ON points_transactions(user_id);
CREATE INDEX idx_points_created_at ON points_transactions(created_at DESC);

-- Milestones table
CREATE TABLE milestones (
    milestone_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    points_threshold INTEGER NOT NULL UNIQUE,
    reward_type VARCHAR(50) NOT NULL,
    description TEXT NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Insert default milestones
INSERT INTO milestones (points_threshold, reward_type, description) VALUES
    (500, 'certificate', 'Certificate of Achievement for 500 points'),
    (1000, 'gift_hamper', 'Gift Hamper eligibility for 1000 points');

-- User milestone achievements table
CREATE TABLE user_milestones (
    achievement_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
    milestone_id UUID NOT NULL REFERENCES milestones(milestone_id),
    achieved_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    CONSTRAINT unique_user_milestone UNIQUE (user_id, milestone_id)
);

CREATE INDEX idx_user_milestones_user_id ON user_milestones(user_id);

-- Notifications table
CREATE TABLE notifications (
    notification_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
    notification_type VARCHAR(50) NOT NULL,
    message TEXT NOT NULL,
    metadata JSONB,
    is_read BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    read_at TIMESTAMP WITH TIME ZONE
);

CREATE INDEX idx_notifications_user_id ON notifications(user_id);
CREATE INDEX idx_notifications_created_at ON notifications(created_at DESC);
CREATE INDEX idx_notifications_unread ON notifications(user_id, is_read) WHERE is_read = FALSE;

-- Events table
CREATE TABLE events (
    event_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    title VARCHAR(255) NOT NULL,
    description TEXT NOT NULL,
    event_date DATE NOT NULL,
    contact_info TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_events_date ON events(event_date);

-- Gallery images table
CREATE TABLE gallery_images (
    image_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    image_path VARCHAR(500) NOT NULL,
    caption TEXT,
    display_order INTEGER DEFAULT 0,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_gallery_display_order ON gallery_images(display_order);

-- Collection centers table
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
    CONSTRAINT valid_latitude CHECK (latitude BETWEEN -90 AND 90),
    CONSTRAINT valid_longitude CHECK (longitude BETWEEN -180 AND 180),
    CONSTRAINT india_bounds CHECK (
        latitude BETWEEN 8.0 AND 37.0 AND
        longitude BETWEEN 68.0 AND 97.0
    )
);

CREATE INDEX idx_collection_centers_location ON collection_centers(latitude, longitude);

-- Submissions table (extends existing with new fields)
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

CREATE INDEX idx_submissions_user_id ON submissions(user_id);
CREATE INDEX idx_submissions_created_at ON submissions(created_at DESC);
CREATE INDEX idx_submissions_needs_review ON submissions(needs_review) WHERE needs_review = TRUE;

-- Certificates table
CREATE TABLE certificates (
    certificate_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
    milestone_points INTEGER NOT NULL,
    achievement_date TIMESTAMP WITH TIME ZONE NOT NULL,
    pdf_path VARCHAR(500) NOT NULL,
    generated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_certificates_user_id ON certificates(user_id);

-- Product recommendations table (static data)
CREATE TABLE product_recommendations (
    recommendation_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    waste_type VARCHAR(50) NOT NULL,
    product_name VARCHAR(255) NOT NULL,
    description TEXT NOT NULL,
    economic_value_inr DECIMAL(10, 2),
    processing_method TEXT
);

-- Insert default recommendations
INSERT INTO product_recommendations (waste_type, product_name, description, economic_value_inr, processing_method) VALUES
    ('citrus_fruit', 'Essential Oil Extraction', 'Extract aromatic oils from citrus peels for perfumes and aromatherapy', 150.00, 'Steam distillation or cold pressing'),
    ('citrus_fruit', 'Scented Candles', 'Create natural scented candles using citrus peel wax and oils', 80.00, 'Wax extraction and molding'),
    ('citrus_fruit', 'Aroma Perfume', 'Produce natural perfumes and air fresheners from citrus essence', 200.00, 'Essence extraction and blending'),
    ('non_citrus_fruit', 'Organic Compost', 'Convert fruit waste into nutrient-rich compost for agriculture', 50.00, 'Aerobic decomposition'),
    ('non_citrus_fruit', 'Bio-Fertilizer', 'Produce organic bio-fertilizer for sustainable farming', 75.00, 'Microbial fermentation');
```


### View for User Points Balance

```sql
-- Materialized view for fast points balance lookup
CREATE MATERIALIZED VIEW user_points_balance AS
SELECT 
    user_id,
    COALESCE(SUM(points_awarded), 0) as total_points,
    COUNT(*) as transaction_count,
    MAX(created_at) as last_transaction_at
FROM points_transactions
GROUP BY user_id;

CREATE UNIQUE INDEX idx_user_points_balance_user_id ON user_points_balance(user_id);

-- Refresh function (call after points transactions)
CREATE OR REPLACE FUNCTION refresh_user_points_balance()
RETURNS TRIGGER AS $$
BEGIN
    REFRESH MATERIALIZED VIEW CONCURRENTLY user_points_balance;
    RETURN NULL;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER refresh_points_balance_trigger
AFTER INSERT ON points_transactions
FOR EACH STATEMENT
EXECUTE FUNCTION refresh_user_points_balance();
```

### Database Functions

```sql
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
```


## API Specifications

### Points and Rewards Endpoints

#### GET /api/v1/points/balance

Get current points balance for authenticated user.

**Request Headers**:
```
Authorization: Bearer {session_token}
```

**Response (200 OK)**:
```json
{
  "user_id": "uuid",
  "total_points": 750,
  "transaction_count": 15,
  "last_transaction_at": "2024-01-15T10:30:00Z"
}
```

**Performance**: <50ms (cached)

#### GET /api/v1/points/history

Get paginated points transaction history.

**Request Headers**:
```
Authorization: Bearer {session_token}
```

**Query Parameters**:
- `page` (optional): Page number (default: 1)
- `page_size` (optional): Items per page (default: 50, max: 100)
- `start_date` (optional): Filter from date (ISO 8601)
- `end_date` (optional): Filter to date (ISO 8601)

**Response (200 OK)**:
```json
{
  "transactions": [
    {
      "transaction_id": "uuid",
      "submission_id": "uuid",
      "points_awarded": 40,
      "balance_after": 750,
      "created_at": "2024-01-15T10:30:00Z"
    }
  ],
  "page": 1,
  "page_size": 50,
  "total_count": 15,
  "total_pages": 1
}
```

#### GET /api/v1/points/milestone-progress

Get progress toward next milestone.

**Request Headers**:
```
Authorization: Bearer {session_token}
```

**Response (200 OK)**:
```json
{
  "current_points": 750,
  "next_milestone": 1000,
  "points_needed": 250,
  "progress_percentage": 75.0,
  "achieved_milestones": [
    {
      "milestone_id": "uuid",
      "points_threshold": 500,
      "reward_type": "certificate",
      "achieved_at": "2024-01-10T14:20:00Z"
    }
  ]
}
```

#### POST /api/v1/certificates/download/{certificate_id}

Download certificate PDF.

**Request Headers**:
```
Authorization: Bearer {session_token}
```

**Response (200 OK)**:
```
Content-Type: application/pdf
Content-Disposition: attachment; filename="certificate_500pts.pdf"

[PDF binary data]
```

**Response (404 Not Found)**:
```json
{
  "error_code": "CERT-001",
  "message": "Certificate not found"
}
```

### Notification Endpoints

#### GET /api/v1/notifications

Get paginated notifications for authenticated user.

**Request Headers**:
```
Authorization: Bearer {session_token}
```

**Query Parameters**:
- `page` (optional): Page number (default: 1)
- `page_size` (optional): Items per page (default: 20, max: 50)
- `unread_only` (optional): Filter unread only (default: false)

**Response (200 OK)**:
```json
{
  "notifications": [
    {
      "notification_id": "uuid",
      "notification_type": "milestone_achieved",
      "message": "Congratulations! You've reached 500 points and earned a certificate!",
      "metadata": {
        "milestone_points": 500,
        "certificate_id": "uuid"
      },
      "is_read": false,
      "created_at": "2024-01-15T10:30:00Z"
    }
  ],
  "unread_count": 3,
  "page": 1,
  "page_size": 20,
  "total_count": 25
}
```

#### PUT /api/v1/notifications/{notification_id}/read

Mark notification as read.

**Request Headers**:
```
Authorization: Bearer {session_token}
```

**Response (200 OK)**:
```json
{
  "notification_id": "uuid",
  "is_read": true,
  "read_at": "2024-01-15T11:00:00Z"
}
```

### Collection Center Endpoints

#### GET /api/v1/collection-centers

Get collection centers sorted by proximity.

**Query Parameters**:
- `latitude` (optional): User latitude for proximity sorting
- `longitude` (optional): User longitude for proximity sorting
- `max_distance_km` (optional): Maximum distance filter

**Response (200 OK)**:
```json
{
  "centers": [
    {
      "center_id": "uuid",
      "name": "Green Valley Collection Center",
      "address": "123 Main Street, District, State",
      "contact_number": "+91-9876543210",
      "latitude": 28.6139,
      "longitude": 77.2090,
      "operating_hours": "Mon-Sat: 9:00 AM - 6:00 PM",
      "distance_km": 2.5
    }
  ],
  "user_location": {
    "latitude": 28.6000,
    "longitude": 77.2000
  }
}
```

**Response (200 OK - No GPS)**:
```json
{
  "centers": [
    {
      "center_id": "uuid",
      "name": "Green Valley Collection Center",
      "address": "123 Main Street, District, State",
      "contact_number": "+91-9876543210",
      "latitude": 28.6139,
      "longitude": 77.2090,
      "operating_hours": "Mon-Sat: 9:00 AM - 6:00 PM"
    }
  ],
  "sorted_by": "alphabetical"
}
```

**Performance**: <100ms (cached for 5 minutes)


### Submission and Classification Endpoints

#### POST /api/v1/submissions

Create new waste submission with classification.

**Request Headers**:
```
Authorization: Bearer {session_token}
Content-Type: multipart/form-data
```

**Request Body**:
```
image: file (JPEG/PNG/WebP, 10KB-10MB)
weight_kg: float (required)
latitude: float (optional)
longitude: float (optional)
```

**Response (201 Created)**:
```json
{
  "submission_id": "uuid",
  "classification": {
    "waste_type": "citrus_fruit",
    "confidence": 0.92,
    "needs_review": false
  },
  "points_awarded": 40,
  "new_balance": 790,
  "recommendations": [
    {
      "product_name": "Essential Oil Extraction",
      "description": "Extract aromatic oils from citrus peels",
      "economic_value_inr": 150.00
    }
  ],
  "report_url": "/api/v1/reports/submission/{submission_id}",
  "created_at": "2024-01-15T10:30:00Z"
}
```

**Performance**: <10 seconds (includes classification, points, notification)

#### GET /api/v1/submissions/{submission_id}

Get submission details.

**Request Headers**:
```
Authorization: Bearer {session_token}
```

**Response (200 OK)**:
```json
{
  "submission_id": "uuid",
  "user_id": "uuid",
  "image_url": "/api/v1/images/{image_id}",
  "weight_kg": 2.0,
  "location": {
    "latitude": 28.6139,
    "longitude": 77.2090
  },
  "classification": {
    "waste_type": "citrus_fruit",
    "confidence": 0.92,
    "needs_review": false
  },
  "points_awarded": 40,
  "created_at": "2024-01-15T10:30:00Z"
}
```

### Report Endpoints

#### GET /api/v1/reports/submission/{submission_id}

Generate comprehensive PDF report for submission.

**Request Headers**:
```
Authorization: Bearer {session_token}
```

**Query Parameters**:
- `include_image` (optional): Include waste image (default: true)

**Response (200 OK)**:
```
Content-Type: application/pdf
Content-Disposition: attachment; filename="submission_report_{submission_id}.pdf"

[PDF binary data with:
 - SugandhSetu logo and branding
 - User name, contact, location
 - Waste image (optimized)
 - Classification result
 - Product recommendations
 - Points earned and total balance
 - Submission timestamp and ID]
```

**Performance**: <5 seconds

### Statistics Endpoints

#### GET /api/v1/statistics/user

Get user statistics dashboard data.

**Request Headers**:
```
Authorization: Bearer {session_token}
```

**Response (200 OK)**:
```json
{
  "total_waste_kg": 125.5,
  "total_points": 2510,
  "total_submissions": 63,
  "milestone_progress": {
    "current_points": 2510,
    "next_milestone": 5000,
    "points_needed": 2490,
    "progress_percentage": 50.2
  },
  "submission_timeline": [
    {
      "date": "2024-01",
      "submission_count": 5,
      "total_weight_kg": 10.5
    },
    {
      "date": "2024-02",
      "submission_count": 8,
      "total_weight_kg": 16.0
    }
  ]
}
```

**Performance**: <200ms (cached for 5 minutes)

### Events and Gallery Endpoints

#### GET /api/v1/events

Get events calendar.

**Query Parameters**:
- `month` (optional): Filter by month (1-12)
- `year` (optional): Filter by year (YYYY)

**Response (200 OK)**:
```json
{
  "events": [
    {
      "event_id": "uuid",
      "title": "Community Waste Collection Drive",
      "description": "Join us for a community-wide waste collection initiative",
      "event_date": "2024-02-15",
      "contact_info": "contact@sugandhsetu.org",
      "is_past": false
    }
  ],
  "month": 2,
  "year": 2024
}
```

#### GET /api/v1/gallery

Get gallery images with pagination.

**Query Parameters**:
- `page` (optional): Page number (default: 1)
- `page_size` (optional): Items per page (default: 20, max: 50)

**Response (200 OK)**:
```json
{
  "images": [
    {
      "image_id": "uuid",
      "thumbnail_url": "/api/v1/gallery/thumbnails/{image_id}",
      "full_url": "/api/v1/gallery/images/{image_id}",
      "caption": "Community members at waste collection event",
      "created_at": "2024-01-15T10:30:00Z"
    }
  ],
  "page": 1,
  "page_size": 20,
  "total_count": 87
}
```

**Performance**: Lazy loading with progressive image loading


### Admin Dashboard Endpoints

#### GET /api/v1/admin/statistics

Get platform-wide statistics (admin only).

**Request Headers**:
```
Authorization: Bearer {admin_session_token}
```

**Response (200 OK)**:
```json
{
  "total_users": 5432,
  "total_waste_kg": 125000.50,
  "total_points_distributed": 2500010,
  "active_collection_centers": 25,
  "daily_active_users": 342,
  "recent_submissions": [
    {
      "submission_id": "uuid",
      "username": "farmer123",
      "weight_kg": 2.5,
      "submitted_at": "2024-01-15T10:30:00Z"
    }
  ],
  "last_updated": "2024-01-15T11:00:00Z"
}
```

**Performance**: <500ms, auto-refresh every 60 seconds

#### GET /api/v1/admin/engagement

Get user engagement metrics (admin only).

**Request Headers**:
```
Authorization: Bearer {admin_session_token}
```

**Query Parameters**:
- `days` (optional): Number of days for DAU chart (default: 30)
- `start_date` (optional): Filter start date
- `end_date` (optional): Filter end date

**Response (200 OK)**:
```json
{
  "daily_active_users": [
    {
      "date": "2024-01-15",
      "active_users": 342
    }
  ],
  "avg_submissions_per_user": 11.7,
  "retention_rate": 0.68,
  "avg_time_between_submissions_days": 7.2,
  "users_by_points_tier": {
    "0-100": 1250,
    "101-500": 2100,
    "501-1000": 1500,
    "1001+": 582
  }
}
```

#### POST /api/v1/admin/collection-centers

Create new collection center (admin only).

**Request Headers**:
```
Authorization: Bearer {admin_session_token}
Content-Type: application/json
```

**Request Body**:
```json
{
  "name": "Green Valley Collection Center",
  "address": "123 Main Street, District, State",
  "contact_number": "+91-9876543210",
  "latitude": 28.6139,
  "longitude": 77.2090,
  "operating_hours": "Mon-Sat: 9:00 AM - 6:00 PM"
}
```

**Response (201 Created)**:
```json
{
  "center_id": "uuid",
  "name": "Green Valley Collection Center",
  "address": "123 Main Street, District, State",
  "contact_number": "+91-9876543210",
  "latitude": 28.6139,
  "longitude": 77.2090,
  "operating_hours": "Mon-Sat: 9:00 AM - 6:00 PM",
  "created_at": "2024-01-15T10:30:00Z"
}
```

#### PUT /api/v1/admin/collection-centers/{center_id}

Update collection center (admin only).

**Request Headers**:
```
Authorization: Bearer {admin_session_token}
Content-Type: application/json
```

**Request Body**: Same as POST

**Response (200 OK)**: Same as POST with updated_at timestamp

#### DELETE /api/v1/admin/collection-centers/{center_id}

Delete collection center (admin only).

**Request Headers**:
```
Authorization: Bearer {admin_session_token}
```

**Response (200 OK)**:
```json
{
  "message": "Collection center deleted successfully",
  "center_id": "uuid"
}
```

**Response (409 Conflict)**:
```json
{
  "error_code": "CENTER-001",
  "message": "Cannot delete collection center referenced in active submissions"
}
```

#### POST /api/v1/admin/collection-centers/bulk-import

Bulk import collection centers from CSV (admin only).

**Request Headers**:
```
Authorization: Bearer {admin_session_token}
Content-Type: multipart/form-data
```

**Request Body**:
```
file: CSV file with columns: name,address,contact_number,latitude,longitude,operating_hours
```

**Response (200 OK)**:
```json
{
  "imported_count": 15,
  "failed_count": 2,
  "errors": [
    {
      "row": 3,
      "error": "Invalid GPS coordinates"
    },
    {
      "row": 7,
      "error": "Duplicate center name"
    }
  ]
}
```


## Frontend Component Architecture

### Component Hierarchy

```
App
├── Layout
│   ├── Header
│   │   ├── Logo
│   │   ├── NavigationMenu
│   │   │   ├── MenuItem (About Us)
│   │   │   ├── MenuItem (Notifications)
│   │   │   ├── MenuItem (Events)
│   │   │   ├── MenuItem (Gallery)
│   │   │   └── MenuItem (Statistics)
│   │   └── UserMenu
│   └── Footer
├── Routes
│   ├── Dashboard
│   │   ├── PointsCounter
│   │   ├── MilestoneProgress
│   │   ├── RecentSubmissions
│   │   └── QuickActions
│   ├── AboutPage
│   │   ├── MissionSection
│   │   ├── ContactSection
│   │   └── PartnersSection
│   ├── NotificationsPage
│   │   ├── NotificationList
│   │   │   └── NotificationItem
│   │   └── NotificationFilters
│   ├── EventsPage
│   │   ├── EventsCalendar
│   │   │   └── EventCard
│   │   └── MonthYearFilter
│   ├── GalleryPage
│   │   ├── ImageGrid
│   │   │   └── ImageThumbnail
│   │   ├── ImageModal
│   │   └── ImageNavigation
│   ├── StatisticsPage
│   │   ├── StatsSummary
│   │   ├── SubmissionTimeline (Chart.js)
│   │   ├── MilestoneAchievements
│   │   └── PointsHistory
│   ├── SubmissionPage
│   │   ├── ImageUpload
│   │   ├── WeightInput
│   │   ├── GPSCapture
│   │   └── SubmitButton
│   ├── SubmissionResultPage
│   │   ├── ClassificationResult
│   │   ├── ProductRecommendations
│   │   ├── PointsAwarded
│   │   └── DownloadReportButton
│   ├── CollectionCentersPage
│   │   ├── CentersList
│   │   │   └── CenterCard
│   │   ├── MapView
│   │   └── LocationToggle
│   └── AdminDashboard (admin only)
│       ├── PlatformStatistics
│       ├── EngagementMetrics
│       ├── UserManagement
│       └── CollectionCenterManagement
│           ├── CenterList
│           ├── CenterForm
│           └── BulkImport
```

### Key Frontend Components

#### NavigationMenu Component

```jsx
import { NavLink } from 'react-router-dom';
import { useNotifications } from '../hooks/useNotifications';

export const NavigationMenu = () => {
  const { unreadCount } = useNotifications();
  
  return (
    <nav className="navigation-menu">
      <NavLink to="/about" className="menu-item">
        About Us
      </NavLink>
      <NavLink to="/notifications" className="menu-item">
        Notifications
        {unreadCount > 0 && (
          <span className="badge">{unreadCount}</span>
        )}
      </NavLink>
      <NavLink to="/events" className="menu-item">
        Events
      </NavLink>
      <NavLink to="/gallery" className="menu-item">
        Gallery
      </NavLink>
      <NavLink to="/statistics" className="menu-item">
        Statistics
      </NavLink>
    </nav>
  );
};
```

#### PointsCounter Component

```jsx
import { usePoints } from '../hooks/usePoints';
import { CircularProgress } from './CircularProgress';

export const PointsCounter = () => {
  const { balance, milestoneProgress } = usePoints();
  
  return (
    <div className="points-counter">
      <h2>Your Points</h2>
      <div className="points-display">{balance}</div>
      
      <div className="milestone-progress">
        <h3>Next Milestone: {milestoneProgress.next_milestone} points</h3>
        <CircularProgress 
          percentage={milestoneProgress.progress_percentage}
          label={`${milestoneProgress.points_needed} points to go`}
        />
      </div>
      
      <div className="achieved-milestones">
        {milestoneProgress.achieved_milestones.map(milestone => (
          <div key={milestone.milestone_id} className="milestone-badge">
            {milestone.reward_type === 'certificate' ? '🏆' : '🎁'}
            {milestone.points_threshold} points
          </div>
        ))}
      </div>
    </div>
  );
};
```

#### NotificationList Component

```jsx
import { useNotifications } from '../hooks/useNotifications';
import { formatDistanceToNow } from 'date-fns';

export const NotificationList = () => {
  const { notifications, markAsRead, loading } = useNotifications();
  
  const handleNotificationClick = async (notification) => {
    if (!notification.is_read) {
      await markAsRead(notification.notification_id);
    }
    
    // Navigate based on notification type
    if (notification.notification_type === 'certificate_ready') {
      window.location.href = `/certificates/${notification.metadata.certificate_id}`;
    }
  };
  
  return (
    <div className="notification-list">
      {notifications.map(notification => (
        <div 
          key={notification.notification_id}
          className={`notification-item ${notification.is_read ? 'read' : 'unread'}`}
          onClick={() => handleNotificationClick(notification)}
        >
          <div className="notification-icon">
            {getNotificationIcon(notification.notification_type)}
          </div>
          <div className="notification-content">
            <p>{notification.message}</p>
            <span className="notification-time">
              {formatDistanceToNow(new Date(notification.created_at), { addSuffix: true })}
            </span>
          </div>
        </div>
      ))}
    </div>
  );
};
```


#### CollectionCentersList Component

```jsx
import { useCollectionCenters } from '../hooks/useCollectionCenters';
import { useGeolocation } from '../hooks/useGeolocation';

export const CollectionCentersList = () => {
  const { location, error: gpsError } = useGeolocation();
  const { centers, loading } = useCollectionCenters(location);
  
  return (
    <div className="collection-centers">
      {gpsError && (
        <div className="info-banner">
          Location unavailable. Showing centers in alphabetical order.
        </div>
      )}
      
      <div className="centers-list">
        {centers.map(center => (
          <div key={center.center_id} className="center-card">
            <h3>{center.name}</h3>
            <p className="address">{center.address}</p>
            <p className="contact">📞 {center.contact_number}</p>
            <p className="hours">🕐 {center.operating_hours}</p>
            
            {center.distance_km && (
              <p className="distance">
                📍 {center.distance_km.toFixed(1)} km away
              </p>
            )}
            
            <button 
              onClick={() => openDirections(center.latitude, center.longitude)}
              className="directions-button"
            >
              Get Directions
            </button>
          </div>
        ))}
      </div>
    </div>
  );
};
```

#### SubmissionTimeline Component

```jsx
import { Line } from 'react-chartjs-2';
import { useStatistics } from '../hooks/useStatistics';

export const SubmissionTimeline = () => {
  const { statistics } = useStatistics();
  
  const chartData = {
    labels: statistics.submission_timeline.map(point => point.date),
    datasets: [
      {
        label: 'Submissions',
        data: statistics.submission_timeline.map(point => point.submission_count),
        borderColor: 'rgb(75, 192, 192)',
        tension: 0.1
      },
      {
        label: 'Weight (kg)',
        data: statistics.submission_timeline.map(point => point.total_weight_kg),
        borderColor: 'rgb(255, 99, 132)',
        tension: 0.1
      }
    ]
  };
  
  const options = {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
      legend: {
        position: 'top',
      },
      title: {
        display: true,
        text: 'Submission History (Last 12 Months)'
      }
    }
  };
  
  return (
    <div className="submission-timeline">
      <Line data={chartData} options={options} height={300} />
    </div>
  );
};
```

### State Management with Zustand

```javascript
// stores/pointsStore.js
import create from 'zustand';
import { pointsAPI } from '../services/api';

export const usePointsStore = create((set, get) => ({
  balance: 0,
  milestoneProgress: null,
  transactions: [],
  loading: false,
  
  fetchBalance: async () => {
    set({ loading: true });
    try {
      const data = await pointsAPI.getBalance();
      set({ balance: data.total_points, loading: false });
    } catch (error) {
      set({ loading: false });
      throw error;
    }
  },
  
  fetchMilestoneProgress: async () => {
    try {
      const data = await pointsAPI.getMilestoneProgress();
      set({ milestoneProgress: data });
    } catch (error) {
      throw error;
    }
  },
  
  fetchTransactions: async (page = 1) => {
    set({ loading: true });
    try {
      const data = await pointsAPI.getHistory(page);
      set({ transactions: data.transactions, loading: false });
    } catch (error) {
      set({ loading: false });
      throw error;
    }
  }
}));

// stores/notificationStore.js
import create from 'zustand';
import { notificationsAPI } from '../services/api';

export const useNotificationStore = create((set, get) => ({
  notifications: [],
  unreadCount: 0,
  loading: false,
  
  fetchNotifications: async (page = 1, unreadOnly = false) => {
    set({ loading: true });
    try {
      const data = await notificationsAPI.getNotifications(page, unreadOnly);
      set({ 
        notifications: data.notifications,
        unreadCount: data.unread_count,
        loading: false 
      });
    } catch (error) {
      set({ loading: false });
      throw error;
    }
  },
  
  markAsRead: async (notificationId) => {
    try {
      await notificationsAPI.markAsRead(notificationId);
      
      // Update local state
      const notifications = get().notifications.map(n =>
        n.notification_id === notificationId
          ? { ...n, is_read: true, read_at: new Date().toISOString() }
          : n
      );
      
      const unreadCount = notifications.filter(n => !n.is_read).length;
      
      set({ notifications, unreadCount });
    } catch (error) {
      throw error;
    }
  }
}));
```


## Security Design

### Authentication and Authorization

Building on existing authentication service:

- **User Authentication**: Leverage existing bcrypt password hashing and session management
- **Admin Authentication**: Require admin role from existing RBAC system
- **Session Security**: Use existing 24-hour session tokens with automatic refresh
- **Admin Re-authentication**: Require re-authentication after 30 minutes of inactivity for admin dashboard

### Admin Access Control

```python
from functools import wraps
from flask import request, jsonify

def require_admin(f):
    """Decorator to require admin role for endpoint access"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        token = request.headers.get('Authorization', '').replace('Bearer ', '')
        
        # Validate session
        session_info = auth_service.validate_session(token)
        if not session_info.is_valid:
            return jsonify({'error': 'Invalid session'}), 401
        
        # Check admin role
        if 'admin' not in session_info.roles:
            # Log unauthorized access attempt
            logger.warning(f"Unauthorized admin access attempt by user {session_info.user_id}")
            return jsonify({'error': 'Insufficient permissions'}), 403
        
        # Check session age for admin operations
        session_age_minutes = (datetime.utcnow() - session_info.created_at).total_seconds() / 60
        if session_age_minutes > 30:
            return jsonify({'error': 'Admin session expired, please re-authenticate'}), 401
        
        return f(*args, **kwargs)
    
    return decorated_function

# Usage
@app.route('/api/v1/admin/statistics', methods=['GET'])
@require_admin
def get_admin_statistics():
    return jsonify(statistics_aggregator.get_platform_statistics())
```

### Data Privacy and Encryption

- **Personal Data Encryption**: Use existing AES-256-GCM encryption for user contact information
- **Points Data Integrity**: Use database transactions to ensure atomic points awards
- **Certificate Storage**: Store certificates with encrypted user information
- **Admin Audit Logging**: Log all admin actions with timestamp, user ID, and action details

### Input Validation

Extend existing validation framework:

```python
# Validation rules for new data types
COLLECTION_CENTER_VALIDATION = {
    'name': {
        'max_length': 255,
        'min_length': 3,
        'required': True
    },
    'contact_number': {
        'pattern': r'^\+?[0-9]{10,15}$',
        'required': True
    },
    'latitude': {
        'type': 'float',
        'min': 8.0,
        'max': 37.0,
        'required': True
    },
    'longitude': {
        'type': 'float',
        'min': 68.0,
        'max': 97.0,
        'required': True
    }
}

POINTS_VALIDATION = {
    'weight_kg': {
        'type': 'float',
        'min': 0.01,
        'max': 1000.0,
        'required': True
    }
}
```

### Rate Limiting

Extend existing rate limiting:

```python
RATE_LIMITS = {
    '/api/v1/submissions': '10 per hour',  # Prevent spam submissions
    '/api/v1/reports/*': '20 per hour',  # Prevent report generation abuse
    '/api/v1/admin/*': '1000 per hour',  # Admin operations
    '/api/v1/notifications': '100 per hour',  # Notification polling
    '/api/v1/collection-centers': '100 per hour'  # Collection center queries
}
```

## Performance Optimization

### Caching Strategy

```python
CACHE_CONFIG = {
    'user_points_balance': {
        'ttl': 300,  # 5 minutes
        'key_pattern': 'points:balance:{user_id}'
    },
    'collection_centers': {
        'ttl': 300,  # 5 minutes
        'key_pattern': 'centers:all'
    },
    'user_statistics': {
        'ttl': 300,  # 5 minutes
        'key_pattern': 'stats:user:{user_id}'
    },
    'platform_statistics': {
        'ttl': 60,  # 1 minute (admin dashboard)
        'key_pattern': 'stats:platform'
    },
    'product_recommendations': {
        'ttl': 86400,  # 24 hours (static data)
        'key_pattern': 'recommendations:{waste_type}'
    }
}
```

### Database Query Optimization

- **Materialized Views**: Use materialized view for user points balance (fast lookups)
- **Indexes**: Create indexes on frequently queried columns (user_id, created_at, notification_type)
- **Pagination**: Limit query results to page size (default 20-50 items)
- **Connection Pooling**: Leverage existing connection pool (100-500 connections)
- **Query Caching**: Cache expensive aggregation queries (statistics, engagement metrics)

### Frontend Performance

- **Code Splitting**: Split routes for lazy loading (React.lazy)
- **Image Optimization**: Lazy load gallery images with progressive loading
- **Chart Optimization**: Use Chart.js with data decimation for large datasets
- **Virtual Scrolling**: Implement virtual scrolling for long lists (notifications, points history)
- **Service Worker**: Cache static assets and API responses for offline support

```javascript
// Lazy loading routes
const Dashboard = React.lazy(() => import('./pages/Dashboard'));
const StatisticsPage = React.lazy(() => import('./pages/StatisticsPage'));
const AdminDashboard = React.lazy(() => import('./pages/AdminDashboard'));

// Virtual scrolling for notifications
import { FixedSizeList } from 'react-window';

export const NotificationList = ({ notifications }) => {
  const Row = ({ index, style }) => (
    <div style={style}>
      <NotificationItem notification={notifications[index]} />
    </div>
  );
  
  return (
    <FixedSizeList
      height={600}
      itemCount={notifications.length}
      itemSize={80}
      width="100%"
    >
      {Row}
    </FixedSizeList>
  );
};
```

### Load Testing Targets

- **100 concurrent users**: Maintain <3 second response times for all page loads
- **50 concurrent submissions**: Complete each submission within 10 seconds
- **1000 points calculations per minute**: No performance degradation
- **10,000 user records**: Query performance <50ms at 95th percentile
- **Collection center cache**: Reduce database queries by 80%


## Mobile Responsiveness and Accessibility

### Mobile Responsiveness

- **Breakpoints**: 
  - Mobile: <768px (single column layout)
  - Tablet: 768px-1024px (two column layout)
  - Desktop: >1024px (multi-column layout)

- **Touch Targets**: Minimum 44x44 pixels for all interactive elements
- **Navigation**: Hamburger menu on mobile, full menu on desktop
- **Images**: Responsive images with srcset for different screen sizes
- **Charts**: Responsive charts that adapt to screen width
- **Forms**: Stack form fields vertically on mobile

```css
/* Mobile-first responsive design */
.navigation-menu {
  display: flex;
  flex-direction: column;
}

@media (min-width: 768px) {
  .navigation-menu {
    flex-direction: row;
  }
}

.menu-item {
  min-height: 44px;
  min-width: 44px;
  padding: 12px 16px;
}

.center-card {
  width: 100%;
}

@media (min-width: 768px) {
  .center-card {
    width: calc(50% - 16px);
  }
}

@media (min-width: 1024px) {
  .center-card {
    width: calc(33.333% - 16px);
  }
}
```

### Accessibility Compliance (WCAG 2.1 Level AA)

- **Alternative Text**: All images including waste photos and gallery images have descriptive alt text
- **Keyboard Navigation**: All interactive elements accessible via keyboard (Tab, Enter, Space)
- **Color Contrast**: Minimum 4.5:1 for normal text, 3:1 for large text
- **ARIA Labels**: Dynamic content updates announced to screen readers
- **Focus Indicators**: Visible focus indicators for keyboard navigation
- **Semantic HTML**: Proper heading hierarchy, landmarks, and semantic elements

```jsx
// Accessible notification component
export const NotificationItem = ({ notification }) => {
  return (
    <div 
      role="article"
      aria-label={`Notification: ${notification.message}`}
      className={`notification-item ${notification.is_read ? 'read' : 'unread'}`}
      tabIndex={0}
    >
      <div className="notification-icon" aria-hidden="true">
        {getNotificationIcon(notification.notification_type)}
      </div>
      <div className="notification-content">
        <p>{notification.message}</p>
        <time 
          dateTime={notification.created_at}
          aria-label={`Received ${formatDistanceToNow(new Date(notification.created_at))} ago`}
        >
          {formatDistanceToNow(new Date(notification.created_at), { addSuffix: true })}
        </time>
      </div>
      {!notification.is_read && (
        <span className="sr-only">Unread</span>
      )}
    </div>
  );
};

// Accessible milestone progress
export const MilestoneProgress = ({ progress }) => {
  return (
    <div 
      role="progressbar"
      aria-valuenow={progress.current_points}
      aria-valuemin={0}
      aria-valuemax={progress.next_milestone}
      aria-label={`Progress toward ${progress.next_milestone} points milestone`}
    >
      <div className="progress-bar">
        <div 
          className="progress-fill"
          style={{ width: `${progress.progress_percentage}%` }}
        />
      </div>
      <p aria-live="polite">
        {progress.points_needed} points needed to reach next milestone
      </p>
    </div>
  );
};
```

## Error Handling

### Error Classification

```python
class ErrorCode(Enum):
    # Points errors
    POINTS_001 = "Invalid weight value"
    POINTS_002 = "Duplicate points award"
    POINTS_003 = "Points calculation failed"
    
    # Notification errors
    NOTIF_001 = "Notification creation failed"
    NOTIF_002 = "Notification not found"
    NOTIF_003 = "Email delivery failed"
    
    # Collection center errors
    CENTER_001 = "Cannot delete referenced center"
    CENTER_002 = "Invalid GPS coordinates"
    CENTER_003 = "Center not found"
    
    # Classification errors
    CLASS_001 = "Image classification failed"
    CLASS_002 = "Low confidence score"
    CLASS_003 = "Classification timeout"
    
    # Report errors
    REPORT_001 = "Report generation failed"
    REPORT_002 = "Image embedding failed"
    REPORT_003 = "Report not found"
    
    # Certificate errors
    CERT_001 = "Certificate not found"
    CERT_002 = "Certificate generation failed"
    
    # Admin errors
    ADMIN_001 = "Insufficient permissions"
    ADMIN_002 = "Admin session expired"
```

### Error Response Format

```json
{
  "error_code": "POINTS_002",
  "error_category": "validation",
  "severity": "error",
  "message": "Points have already been awarded for this submission",
  "details": {
    "submission_id": "uuid",
    "existing_transaction_id": "uuid"
  },
  "timestamp": "2024-01-15T10:30:00Z",
  "request_id": "uuid"
}
```

### User-Facing Error Messages

```python
ERROR_MESSAGES = {
    'en': {
        'POINTS_001': 'Please enter a valid weight between 0.01 and 1000 kg',
        'POINTS_002': 'Points have already been awarded for this submission',
        'CENTER_001': 'This collection center cannot be deleted as it is referenced in submissions',
        'CLASS_001': 'Image classification failed. Please try uploading a clearer image',
        'REPORT_001': 'Report generation is taking longer than expected. Please try again',
        'CERT_001': 'Certificate not found. Please contact support',
        'ADMIN_001': 'You do not have permission to access this resource',
        'ADMIN_002': 'Your admin session has expired. Please log in again'
    },
    'hi': {
        'POINTS_001': 'कृपया 0.01 और 1000 किलोग्राम के बीच एक मान्य वजन दर्ज करें',
        'POINTS_002': 'इस सबमिशन के लिए पहले से ही अंक दिए जा चुके हैं',
        'CENTER_001': 'इस संग्रह केंद्र को हटाया नहीं जा सकता क्योंकि यह सबमिशन में संदर्भित है',
        'CLASS_001': 'छवि वर्गीकरण विफल रहा। कृपया एक स्पष्ट छवि अपलोड करने का प्रयास करें',
        'REPORT_001': 'रिपोर्ट जनरेशन में अपेक्षा से अधिक समय लग रहा है। कृपया पुनः प्रयास करें',
        'CERT_001': 'प्रमाणपत्र नहीं मिला। कृपया सहायता से संपर्क करें',
        'ADMIN_001': 'आपके पास इस संसाधन तक पहुंचने की अनुमति नहीं है',
        'ADMIN_002': 'आपका व्यवस्थापक सत्र समाप्त हो गया है। कृपया फिर से लॉग इन करें'
    }
}
```

### Retry Logic

```python
from tenacity import retry, stop_after_attempt, wait_exponential

@retry(
    stop=stop_after_attempt(3),
    wait=wait_exponential(multiplier=1, min=1, max=10)
)
def send_notification_email(user_id: str, notification: Notification):
    """Send notification email with retry logic"""
    try:
        email_service.send(
            to=get_user_email(user_id),
            subject=get_notification_subject(notification.notification_type),
            body=notification.message
        )
    except EmailDeliveryError as e:
        logger.warning(f"Email delivery failed for user {user_id}: {e}")
        raise  # Retry
```


## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system—essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*

### Property Reflection

After analyzing all acceptance criteria, I identified the following redundancies and consolidations:

- **Menu item properties** (1.2, 1.3, 1.4): Can be tested together as menu navigation properties
- **Display field properties** (3.4, 11.2, 13.2, 16.2-16.7): Multiple properties testing required fields can be consolidated into comprehensive field presence properties
- **Sorting properties** (3.1, 4.1, 11.1, 13.1): All test chronological or distance-based sorting
- **Pagination properties** (3.5, 11.5): Same pagination behavior
- **Touch target properties** (1.4, 24.2): Duplicate requirement
- **Image embedding properties** (16.1, 17.1): Duplicate requirement
- **Notification delivery properties** (8.4, 9.2, 28.2): All test notification creation and delivery
- **Report content properties** (16.1-16.7): Can be consolidated into single comprehensive report completeness property
- **Accessibility properties** (25.1-25.5): Can be grouped by type (images, keyboard, ARIA)

The following properties provide unique validation value after consolidation:

### Property 1: Menu Navigation Performance

*For any* menu item selection, navigation to the corresponding page should complete within 500ms.

**Validates: Requirements 1.2**

### Property 2: Active Page Indication

*For any* currently active page, the corresponding menu item should have visual highlighting (active class or state).

**Validates: Requirements 1.3**

### Property 3: Touch-Friendly Interactive Elements

*For any* interactive element (menu items, buttons, links), the touch target should be at least 44x44 pixels.

**Validates: Requirements 1.4, 24.2**

### Property 4: Notification Chronological Ordering

*For any* user with multiple notifications, they should be displayed in reverse chronological order (newest first).

**Validates: Requirements 3.1**

### Property 5: Unread Notification Indicator

*For any* newly created notification, it should have an unread indicator until marked as read.

**Validates: Requirements 3.2**

### Property 6: Notification Read State Transition

*For any* notification, viewing it should transition its state from unread to read with a timestamp.

**Validates: Requirements 3.3**

### Property 7: Notification Field Completeness

*For any* notification, it should contain notification type, timestamp, and message content.

**Validates: Requirements 3.4**

### Property 8: Notification Pagination

*For any* user with more than 20 notifications, the notification list should support pagination.

**Validates: Requirements 3.5, 11.5**

### Property 9: Events Chronological Ordering

*For any* set of events, they should be displayed in chronological order with date, title, and description fields.

**Validates: Requirements 4.1**

### Property 10: Events Filtering

*For any* month and year combination, filtering events should return only events in that time period.

**Validates: Requirements 4.2**

### Property 11: Event Registration Info Display

*For any* event with registration information, the contact details should be displayed.

**Validates: Requirements 4.4**

### Property 12: Past Event Visual Distinction

*For any* event, its visual presentation should differ based on whether the event date is in the past or future.

**Validates: Requirements 4.5**

### Property 13: Gallery Thumbnail Display

*For any* set of gallery images, they should be displayed in a grid layout with thumbnails.

**Validates: Requirements 5.1**

### Property 14: Gallery Modal Interaction

*For any* thumbnail selection, the full-size image should be displayed in a modal overlay.

**Validates: Requirements 5.2**

### Property 15: Gallery Image Navigation

*For any* image in the gallery modal, previous and next controls should allow navigation to adjacent images.

**Validates: Requirements 5.3**

### Property 16: Gallery Caption Display

*For any* gallery image with a caption, the caption should be displayed alongside the image.

**Validates: Requirements 5.4**

### Property 17: Gallery Lazy Loading

*For any* gallery with images, images should be loaded on demand (lazy loading) rather than all at once.

**Validates: Requirements 5.5**

### Property 18: Statistics Aggregation Accuracy

*For any* user, statistics (total waste, points, submissions) should be calculated from all their submissions in the database.

**Validates: Requirements 6.6**

### Property 19: Points Calculation Formula

*For any* waste weight in kilograms, points awarded should equal weight × 20 (rounded to 2 decimal places before multiplication).

**Validates: Requirements 7.1, 7.2**

### Property 20: Points Balance Update

*For any* points award, the user's total points balance should increase by the awarded amount.

**Validates: Requirements 7.3**

### Property 21: Points Transaction Recording

*For any* points award, a transaction record should be created with timestamp, submission reference, points awarded, and balance after.

**Validates: Requirements 7.4**

### Property 22: Points Non-Negativity

*For any* points value in the system, it should be non-negative (>= 0).

**Validates: Requirements 7.5**

### Property 23: Certificate Field Completeness

*For any* generated certificate, it should contain user name, achievement date, points milestone, and unique certificate identifier.

**Validates: Requirements 8.2, 8.6**

### Property 24: Certificate Notification Creation

*For any* certificate generation, a notification should be created for the user about certificate availability.

**Validates: Requirements 8.4**

### Property 25: Certificate Persistence

*For any* generated certificate, it should be stored and retrievable for future access.

**Validates: Requirements 8.5**

### Property 26: Notification Timestamp Recording

*For any* notification, it should have a created_at timestamp for audit purposes.

**Validates: Requirements 9.5**

### Property 27: Milestone Achievement Display

*For any* achieved milestone, it should be displayed with a visual badge or icon on the dashboard.

**Validates: Requirements 10.5**

### Property 28: Points History Chronological Ordering

*For any* user with multiple points transactions, they should be displayed in reverse chronological order.

**Validates: Requirements 11.1**

### Property 29: Points Transaction Field Completeness

*For any* points transaction, it should display transaction date, points awarded, and submission reference.

**Validates: Requirements 11.2**

### Property 30: Running Balance Calculation

*For any* points transaction in the history view, the running balance should equal the sum of all prior transactions plus the current transaction.

**Validates: Requirements 11.3**

### Property 31: Points History Date Filtering

*For any* date range, filtering points history should return only transactions within that range.

**Validates: Requirements 11.4**

### Property 32: Collection Center Required Fields Validation

*For any* collection center form submission, validation should require name, address, contact number, and operating hours.

**Validates: Requirements 12.2, 12.4**

### Property 33: Collection Center Deletion Protection

*For any* collection center referenced in active submissions, deletion attempts should be prevented with an error.

**Validates: Requirements 12.7**

### Property 34: Collection Centers Distance Sorting

*For any* user location (latitude, longitude), collection centers should be sorted by distance from that location.

**Validates: Requirements 13.1**

### Property 35: Collection Center Field Display

*For any* collection center, the display should include name, address, contact number, and operating hours.

**Validates: Requirements 13.2**

### Property 36: Collection Center Distance Display

*For any* collection center with user location available, the distance in kilometers should be calculated and displayed.

**Validates: Requirements 13.3**

### Property 37: Haversine Distance Calculation

*For any* two GPS coordinate pairs, distance should be calculated using the Haversine formula with Earth radius of 6371 km.

**Validates: Requirements 13.7**

### Property 38: Waste Classification Type

*For any* waste image classification, the result should be either citrus_fruit or non_citrus_fruit.

**Validates: Requirements 14.1**

### Property 39: Classification Confidence Score

*For any* waste classification, the result should include a confidence score between 0 and 1.

**Validates: Requirements 14.3**

### Property 40: Low Confidence Flagging

*For any* classification with confidence score below 0.70, the result should be flagged for manual review.

**Validates: Requirements 14.4**

### Property 41: Classification Storage

*For any* submission, the classification result (type, confidence, review flag) should be stored with the submission record.

**Validates: Requirements 14.5**

### Property 42: Product Recommendation Description

*For any* product recommendation, it should include a description field.

**Validates: Requirements 15.4**

### Property 43: Product Recommendation Economic Value

*For any* product recommendation with applicable economic value, the value should be displayed.

**Validates: Requirements 15.5**

### Property 44: Report Completeness

*For any* generated submission report, it should include: waste image, user details (name, contact, location), classification result, product recommendations, points earned, total balance, submission timestamp, submission ID, and SugandhSetu branding.

**Validates: Requirements 16.1, 16.2, 16.3, 16.4, 16.5, 16.6, 16.7, 16.10, 17.1**

### Property 45: Report A4 Formatting

*For any* generated PDF report, it should be formatted for A4 paper size.

**Validates: Requirements 16.9**

### Property 46: Report Image Optimization

*For any* image larger than 1MB in a report, it should be resized to fit within the page while maintaining aspect ratio.

**Validates: Requirements 17.2**

### Property 47: Report Image Fallback

*For any* report where the image fails to load, a placeholder with the image filename should be included.

**Validates: Requirements 17.4**

### Property 48: Admin Password Length Validation

*For any* admin account password, it should be at least 12 characters long.

**Validates: Requirements 18.4**

### Property 49: Admin Login Audit Logging

*For any* admin login attempt (successful or failed), an audit log entry should be created.

**Validates: Requirements 18.6**

### Property 50: Platform Statistics Calculation

*For any* platform statistics query, values should be calculated from live database data, not stale cache.

**Validates: Requirements 19.8**

### Property 51: User Retention Rate Calculation

*For any* retention rate calculation, it should equal (returning users / total users).

**Validates: Requirements 20.3**

### Property 52: Engagement Metrics Date Filtering

*For any* date range, filtering engagement metrics should return only data within that range.

**Validates: Requirements 20.6**

### Property 53: Collection Center Search

*For any* search query (name or address), results should include only centers matching the query.

**Validates: Requirements 21.2**

### Property 54: Collection Center Sorting

*For any* sort criterion (name, creation date, distance), centers should be ordered according to that criterion.

**Validates: Requirements 21.3**

### Property 55: Collection Center Detail Display

*For any* selected collection center, full details including operating hours and contact information should be displayed.

**Validates: Requirements 21.4**

### Property 56: CSV Import Validation

*For any* CSV import, data should be validated and errors reported before importing.

**Validates: Requirements 21.6**

### Property 57: Collection Center Cache Duration

*For any* collection center data query, results should be cached for 5 minutes to reduce database load.

**Validates: Requirements 22.5**

### Property 58: Points Award Atomicity

*For any* submission, points should be awarded atomically with submission completion using a database transaction.

**Validates: Requirements 23.1**

### Property 59: Points Transaction Rollback

*For any* submission that fails after points are awarded, the points transaction should be rolled back.

**Validates: Requirements 23.2**

### Property 60: Duplicate Points Prevention

*For any* submission, points should be awarded exactly once (duplicate awards prevented by unique constraint).

**Validates: Requirements 23.3**

### Property 61: Referential Integrity

*For any* points transaction, referential integrity should be maintained between users, submissions, and transactions.

**Validates: Requirements 23.4**

### Property 62: Points Balance Validation

*For any* user, the displayed points balance should equal the sum of all their points transactions.

**Validates: Requirements 23.5**

### Property 63: Mobile Layout Responsiveness

*For any* user-facing page on screens smaller than 768 pixels wide, the layout should be mobile-optimized.

**Validates: Requirements 24.1**

### Property 64: Mobile Image Optimization

*For any* image on mobile devices, responsive image loading should be used to optimize bandwidth.

**Validates: Requirements 24.3**

### Property 65: Image Alternative Text

*For any* image (waste photos, gallery images), alternative text should be provided for accessibility.

**Validates: Requirements 25.1**

### Property 66: Keyboard Navigation Support

*For any* interactive element, keyboard navigation should be supported (Tab, Enter, Space keys).

**Validates: Requirements 25.2**

### Property 67: Color Contrast Compliance

*For any* normal text element, color contrast ratio should be at least 4.5:1.

**Validates: Requirements 25.3**

### Property 68: ARIA Labels for Dynamic Content

*For any* dynamic content update (notifications, statistics), ARIA labels should be provided for screen readers.

**Validates: Requirements 25.4**

### Property 69: Milestone Screen Reader Announcements

*For any* milestone achievement, screen reader announcements should be supported.

**Validates: Requirements 25.5**

### Property 70: Form Validation Feedback

*For any* form with validation failures, invalid fields should be highlighted and specific error messages displayed.

**Validates: Requirements 26.2**

### Property 71: Error Logging

*For any* error occurrence, a log entry should be created with timestamp and user context.

**Validates: Requirements 26.5**

### Property 72: Contact Information Encryption

*For any* user contact information stored in the database, it should be encrypted using AES-256.

**Validates: Requirements 27.1**

### Property 73: Personal Data Access Control

*For any* personal data access attempt, access should be restricted to the data owner or admins.

**Validates: Requirements 27.2**

### Property 74: Input Sanitization

*For any* user input, it should be sanitized to prevent SQL injection and XSS attacks.

**Validates: Requirements 27.3**

### Property 75: HTTPS Enforcement

*For any* data transmission, HTTPS protocol should be enforced.

**Validates: Requirements 27.4**

### Property 76: Account Deletion Anonymization

*For any* deleted user account, personal data should be anonymized according to retention policies.

**Validates: Requirements 27.6**

### Property 77: Notification Delivery to Center

*For any* created notification, it should be delivered to the Notification_Center immediately.

**Validates: Requirements 28.2**

### Property 78: Notification Delivery Retry

*For any* failed notification delivery, the system should retry up to 3 times with exponential backoff.

**Validates: Requirements 28.4**

### Property 79: Notification Delivery Status

*For any* notification successfully created in the Notification_Center, it should be marked as delivered.

**Validates: Requirements 28.5**

### Property 80: Report Parsing Completeness

*For any* valid PDF report, parsing should extract structured data including user details, classification, and points.

**Validates: Requirements 29.1, 29.2**

### Property 81: Report Parsing Error Handling

*For any* invalid report, parsing should return a descriptive error message.

**Validates: Requirements 29.3**

### Property 82: Report Formatting

*For any* Report object, the Report_Pretty_Printer should format it into a valid PDF report.

**Validates: Requirements 29.4**

### Property 83: Report Round-Trip Preservation

*For any* valid Report object, parsing then printing then parsing should produce an equivalent Report object.

**Validates: Requirements 29.5**

### Property 84: Health Degradation Alerting

*For any* system health metric that degrades below acceptable thresholds, alerts should be sent to administrators.

**Validates: Requirements 30.6**


## Testing Strategy

### Overview

The Enhanced User Features & Rewards System employs a comprehensive testing strategy combining unit tests, property-based tests, integration tests, and end-to-end tests. This dual approach ensures both specific examples work correctly and universal properties hold across all inputs.

### Testing Approach

**Dual Testing Philosophy**:
- **Unit tests**: Verify specific examples, edge cases, and error conditions
- **Property-based tests**: Verify universal properties across randomized inputs
- Both are complementary and necessary for comprehensive coverage

**Balance Guidance**:
- Unit tests are helpful for specific examples and edge cases
- Avoid writing too many unit tests - property-based tests handle covering lots of inputs
- Unit tests should focus on:
  - Specific examples that demonstrate correct behavior
  - Integration points between components
  - Edge cases and error conditions
- Property tests should focus on:
  - Universal properties that hold for all inputs
  - Comprehensive input coverage through randomization

**Coverage Goals**:
- Minimum 85% code coverage across all components
- 100% coverage of public API methods
- All error paths tested with unit tests
- All correctness properties tested with property-based tests

### Property-Based Testing Configuration

**Framework**: Hypothesis for Python, fast-check for JavaScript/TypeScript

**Configuration**:
- Minimum 100 iterations per property test (due to randomization)
- Each property test must reference its design document property
- Tag format: **Feature: enhanced-user-features-rewards, Property {number}: {property_text}**
- Each correctness property must be implemented by a SINGLE property-based test

### Unit Testing Examples

#### Points Engine Tests

```python
import pytest
from enhanced_features.points_engine import PointsEngine
from enhanced_features.models import PointsTransaction

class TestPointsEngine:
    @pytest.fixture
    def points_engine(self, db_manager, notification_service):
        return PointsEngine(db_manager, notification_service)
    
    def test_500_point_milestone_triggers_certificate(self, points_engine):
        """Test that reaching 500 points triggers certificate generation"""
        user_id = create_test_user()
        
        # Award points to reach 500
        points_engine.award_points(user_id, 'submission_1', 25.0)  # 500 points
        
        # Verify certificate was generated
        certificates = get_user_certificates(user_id)
        assert len(certificates) == 1
        assert certificates[0].milestone_points == 500
    
    def test_1000_point_milestone_triggers_gift_notification(self, points_engine):
        """Test that reaching 1000 points triggers gift hamper notification"""
        user_id = create_test_user()
        
        # Award points to reach 1000
        points_engine.award_points(user_id, 'submission_1', 50.0)  # 1000 points
        
        # Verify notification was created
        notifications = get_user_notifications(user_id)
        gift_notifications = [n for n in notifications if n.notification_type == 'gift_hamper_eligible']
        assert len(gift_notifications) == 1
        assert 'gift hamper' in gift_notifications[0].message.lower()
    
    def test_duplicate_points_award_prevented(self, points_engine):
        """Test that duplicate points for same submission are prevented"""
        user_id = create_test_user()
        submission_id = 'submission_1'
        
        # First award succeeds
        points_engine.award_points(user_id, submission_id, 2.0)
        
        # Second award for same submission should fail
        with pytest.raises(DuplicatePointsError) as exc_info:
            points_engine.award_points(user_id, submission_id, 2.0)
        
        assert exc_info.value.error_code == 'POINTS_002'
```

#### Collection Center Manager Tests

```python
class TestCollectionCenterManager:
    def test_alphabetical_sorting_without_gps(self, center_manager):
        """Test centers sorted alphabetically when GPS unavailable"""
        centers = center_manager.get_all_centers()
        
        center_names = [c.name for c in centers]
        assert center_names == sorted(center_names)
    
    def test_deletion_prevented_for_referenced_center(self, center_manager):
        """Test that centers referenced in submissions cannot be deleted"""
        center_id = create_test_center()
        create_test_submission(collection_center_id=center_id)
        
        with pytest.raises(CenterDeletionError) as exc_info:
            center_manager.delete_center(center_id)
        
        assert exc_info.value.error_code == 'CENTER_001'
    
    def test_csv_bulk_import_validation(self, center_manager):
        """Test CSV import validates data before importing"""
        csv_data = """name,address,contact,latitude,longitude,hours
Valid Center,123 Main St,+91-9876543210,28.6139,77.2090,9AM-6PM
Invalid Center,456 Oak Ave,+91-9876543211,100.0,77.2090,9AM-6PM"""
        
        result = center_manager.bulk_import_csv(csv_data)
        
        assert result.imported_count == 1
        assert result.failed_count == 1
        assert 'Invalid GPS coordinates' in result.errors[0].error
```

### Property-Based Testing Examples

#### Points Calculation Properties

```python
from hypothesis import given, strategies as st, settings

@settings(max_examples=100)
@given(weight_kg=st.floats(min_value=0.01, max_value=1000.0))
def test_points_calculation_formula(weight_kg):
    """
    Feature: enhanced-user-features-rewards, Property 19: Points Calculation Formula
    For any waste weight in kilograms, points awarded should equal weight × 20
    """
    points_engine = PointsEngine(db_manager, notification_service)
    
    points = points_engine.calculate_points(weight_kg)
    
    # Round weight to 2 decimals, multiply by 20
    expected_points = int(round(weight_kg, 2) * 20)
    
    assert points == expected_points

@settings(max_examples=100)
@given(
    user_id=st.uuids(),
    submission_id=st.uuids(),
    weight_kg=st.floats(min_value=0.01, max_value=1000.0)
)
def test_points_balance_update(user_id, submission_id, weight_kg):
    """
    Feature: enhanced-user-features-rewards, Property 20: Points Balance Update
    For any points award, the user's total points balance should increase by the awarded amount
    """
    points_engine = PointsEngine(db_manager, notification_service)
    
    initial_balance = points_engine.get_user_balance(str(user_id))
    
    transaction = points_engine.award_points(str(user_id), str(submission_id), weight_kg)
    
    new_balance = points_engine.get_user_balance(str(user_id))
    
    assert new_balance == initial_balance + transaction.points_awarded

@settings(max_examples=100)
@given(
    user_id=st.uuids(),
    transactions=st.lists(
        st.tuples(st.uuids(), st.floats(min_value=0.01, max_value=100.0)),
        min_size=1,
        max_size=50
    )
)
def test_points_balance_validation(user_id, transactions):
    """
    Feature: enhanced-user-features-rewards, Property 62: Points Balance Validation
    For any user, the displayed points balance should equal the sum of all their points transactions
    """
    points_engine = PointsEngine(db_manager, notification_service)
    
    # Award points for each transaction
    total_expected = 0
    for submission_id, weight_kg in transactions:
        transaction = points_engine.award_points(str(user_id), str(submission_id), weight_kg)
        total_expected += transaction.points_awarded
    
    # Verify balance equals sum
    balance = points_engine.get_user_balance(str(user_id))
    
    assert balance == total_expected
```

#### Distance Calculation Properties

```python
@settings(max_examples=100)
@given(
    lat1=st.floats(min_value=8.0, max_value=37.0),
    lon1=st.floats(min_value=68.0, max_value=97.0),
    lat2=st.floats(min_value=8.0, max_value=37.0),
    lon2=st.floats(min_value=68.0, max_value=97.0)
)
def test_haversine_distance_calculation(lat1, lon1, lat2, lon2):
    """
    Feature: enhanced-user-features-rewards, Property 37: Haversine Distance Calculation
    For any two GPS coordinate pairs, distance should be calculated using Haversine formula
    """
    center_manager = CollectionCenterManager(db_manager, cache_service)
    
    distance = center_manager.calculate_distance(lat1, lon1, lat2, lon2)
    
    # Verify distance is non-negative
    assert distance >= 0
    
    # Verify distance is symmetric
    reverse_distance = center_manager.calculate_distance(lat2, lon2, lat1, lon1)
    assert abs(distance - reverse_distance) < 0.001  # Allow small floating point error
    
    # Verify distance to self is zero
    if lat1 == lat2 and lon1 == lon2:
        assert distance == 0

@settings(max_examples=100)
@given(
    user_lat=st.floats(min_value=8.0, max_value=37.0),
    user_lon=st.floats(min_value=68.0, max_value=97.0),
    centers=st.lists(
        st.tuples(
            st.floats(min_value=8.0, max_value=37.0),
            st.floats(min_value=68.0, max_value=97.0)
        ),
        min_size=2,
        max_size=20
    )
)
def test_collection_centers_distance_sorting(user_lat, user_lon, centers):
    """
    Feature: enhanced-user-features-rewards, Property 34: Collection Centers Distance Sorting
    For any user location, collection centers should be sorted by distance from that location
    """
    center_manager = CollectionCenterManager(db_manager, cache_service)
    
    # Create test centers
    for lat, lon in centers:
        create_test_center(latitude=lat, longitude=lon)
    
    # Get sorted centers
    sorted_centers = center_manager.get_nearby_centers(user_lat, user_lon)
    
    # Verify sorted by distance
    distances = [c.distance_km for c in sorted_centers]
    assert distances == sorted(distances)
```

#### Report Round-Trip Property

```python
@settings(max_examples=100)
@given(
    report_data=st.fixed_dictionaries({
        'user_name': st.text(min_size=1, max_size=100),
        'weight_kg': st.floats(min_value=0.01, max_value=1000.0),
        'waste_type': st.sampled_from(['citrus_fruit', 'non_citrus_fruit']),
        'points_awarded': st.integers(min_value=1, max_value=20000),
        'total_balance': st.integers(min_value=1, max_value=100000)
    })
)
def test_report_round_trip_preservation(report_data):
    """
    Feature: enhanced-user-features-rewards, Property 83: Report Round-Trip Preservation
    For any valid Report object, parsing then printing then parsing should produce equivalent Report object
    """
    report_generator = EnhancedReportGenerator(db_manager, storage_service, template_engine)
    report_parser = ReportParser()
    
    # Create report from data
    report1 = report_generator.generate_from_data(report_data)
    
    # Parse the report
    parsed_data = report_parser.parse(report1.content)
    
    # Generate report from parsed data
    report2 = report_generator.generate_from_data(parsed_data)
    
    # Parse again
    parsed_data2 = report_parser.parse(report2.content)
    
    # Verify equivalence (allowing for floating point precision)
    assert parsed_data['user_name'] == parsed_data2['user_name']
    assert abs(parsed_data['weight_kg'] - parsed_data2['weight_kg']) < 0.01
    assert parsed_data['waste_type'] == parsed_data2['waste_type']
    assert parsed_data['points_awarded'] == parsed_data2['points_awarded']
    assert parsed_data['total_balance'] == parsed_data2['total_balance']
```

### Integration Testing

#### End-to-End Submission Flow

```python
class TestSubmissionFlow:
    def test_complete_submission_with_points_and_notification(self):
        """Test complete flow from submission to points award to notification"""
        user_id = create_test_user()
        
        # Submit waste
        response = client.post('/api/v1/submissions', 
            data={
                'image': open('test_citrus.jpg', 'rb'),
                'weight_kg': 2.5,
                'latitude': 28.6139,
                'longitude': 77.2090
            },
            headers={'Authorization': f'Bearer {get_user_token(user_id)}'}
        )
        
        assert response.status_code == 201
        data = response.json()
        
        # Verify classification
        assert data['classification']['waste_type'] in ['citrus_fruit', 'non_citrus_fruit']
        assert 0 <= data['classification']['confidence'] <= 1
        
        # Verify points awarded
        assert data['points_awarded'] == int(round(2.5, 2) * 20)
        
        # Verify recommendations
        assert len(data['recommendations']) > 0
        
        # Verify points balance updated
        balance_response = client.get('/api/v1/points/balance',
            headers={'Authorization': f'Bearer {get_user_token(user_id)}'}
        )
        assert balance_response.json()['total_points'] == data['new_balance']
        
        # Verify report can be generated
        report_response = client.get(f'/api/v1/reports/submission/{data["submission_id"]}',
            headers={'Authorization': f'Bearer {get_user_token(user_id)}'}
        )
        assert report_response.status_code == 200
        assert report_response.headers['Content-Type'] == 'application/pdf'
```

### Performance Testing

```python
import time
import statistics
from concurrent.futures import ThreadPoolExecutor

class TestPerformance:
    def test_100_concurrent_users_response_time(self):
        """Test system maintains <3s response times with 100 concurrent users"""
        def make_request():
            start = time.time()
            response = client.get('/api/v1/statistics/user',
                headers={'Authorization': f'Bearer {get_test_token()}'}
            )
            elapsed = time.time() - start
            return elapsed, response.status_code == 200
        
        with ThreadPoolExecutor(max_workers=100) as executor:
            futures = [executor.submit(make_request) for _ in range(100)]
            results = [f.result() for f in futures]
        
        response_times = [r[0] for r in results if r[1]]
        success_rate = sum(1 for r in results if r[1]) / len(results)
        
        assert success_rate >= 0.95  # 95% success rate
        assert max(response_times) < 3.0  # All under 3 seconds
    
    def test_points_calculation_throughput(self):
        """Test system handles 1000 points calculations per minute"""
        points_engine = PointsEngine(db_manager, notification_service)
        
        start = time.time()
        for i in range(1000):
            points_engine.calculate_points(float(i % 100 + 1))
        elapsed = time.time() - start
        
        assert elapsed < 60  # Complete 1000 calculations in under 60 seconds
```

### Accessibility Testing

```javascript
// Using jest and @testing-library/react
import { render, screen } from '@testing-library/react';
import { axe, toHaveNoViolations } from 'jest-axe';

expect.extend(toHaveNoViolations);

describe('Accessibility Tests', () => {
  test('NotificationList has no accessibility violations', async () => {
    const { container } = render(<NotificationList notifications={mockNotifications} />);
    const results = await axe(container);
    expect(results).toHaveNoViolations();
  });
  
  test('All images have alt text', () => {
    render(<GalleryPage images={mockImages} />);
    const images = screen.getAllByRole('img');
    
    images.forEach(img => {
      expect(img).toHaveAttribute('alt');
      expect(img.getAttribute('alt')).not.toBe('');
    });
  });
  
  test('Interactive elements are keyboard navigable', () => {
    render(<NavigationMenu />);
    const menuItems = screen.getAllByRole('link');
    
    menuItems.forEach(item => {
      expect(item).toHaveAttribute('tabIndex');
      expect(parseInt(item.getAttribute('tabIndex'))).toBeGreaterThanOrEqual(0);
    });
  });
});
```

### Test Execution

**Unit Tests**: Run with `pytest tests/unit/`
**Property Tests**: Run with `pytest tests/properties/`
**Integration Tests**: Run with `pytest tests/integration/`
**E2E Tests**: Run with `pytest tests/e2e/`
**Frontend Tests**: Run with `npm test`
**Accessibility Tests**: Run with `npm run test:a11y`

**CI/CD Integration**: All tests run automatically on pull requests and before deployment.


## Summary

This design document specifies the Enhanced User Features & Rewards System for the SugandhSetu platform. The system extends the existing infrastructure with:

**Core Features**:
- Points-based rewards system (20 points/kg) with milestone achievements (500 points certificate, 1000 points gift hamper)
- Navigation menu providing access to About, Notifications, Events, Gallery, and Statistics pages
- Collection center discovery with GPS-based proximity sorting using Haversine formula
- Waste classification (citrus/non-citrus) with product recommendations
- Enhanced PDF reports with embedded images and comprehensive submission details
- Admin dashboard with real-time statistics and user engagement metrics

**Technical Architecture**:
- 8 new backend components (Points Engine, Notification Service, Collection Center Manager, Waste Classifier, Product Recommender, Enhanced Report Generator, Certificate Generator, Statistics Aggregator)
- 10 new database tables with materialized views for performance
- 30+ REST API endpoints with comprehensive error handling
- React frontend with Zustand state management and Chart.js visualizations
- Redis caching strategy (5-minute TTL for user data, 1-minute for admin stats)
- AES-256 encryption for sensitive data, HTTPS enforcement

**Performance Targets**:
- 100 concurrent users with <3 second response times
- 50 concurrent submissions within 10 seconds each
- 1000 points calculations per minute
- Collection center queries cached for 5 minutes

**Quality Assurance**:
- 84 correctness properties covering all testable requirements
- Dual testing approach (unit tests + property-based tests)
- Minimum 85% code coverage
- WCAG 2.1 Level AA accessibility compliance
- Mobile-responsive design with 44x44px touch targets

**Security Measures**:
- Admin re-authentication after 30 minutes inactivity
- Input sanitization for SQL injection and XSS prevention
- Rate limiting on all endpoints
- Audit logging for admin actions
- Data anonymization on account deletion

The design builds upon the existing SugandhSetu core module infrastructure, leveraging established patterns for authentication, database management, validation, and report generation while adding new capabilities to increase user engagement and provide actionable insights for platform administrators.

