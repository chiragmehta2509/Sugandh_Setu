# Design Document: SugandhSetu Core Module

## Overview

The SugandhSetu Core Module provides the foundational infrastructure for an AI-powered agricultural waste analysis platform serving 10,000+ concurrent users across India. The module delivers four critical services: database connection management with connection pooling, user authentication and authorization with role-based access control, multi-format report generation optimized for low-bandwidth networks, and comprehensive input validation for security and data integrity.

The design prioritizes scalability, security, and performance for users on 2G/3G networks while maintaining 99.5% uptime and GDPR compliance. The architecture uses a layered approach with clear separation between data access, business logic, and presentation concerns.

### Key Design Goals

- Support 10,000+ concurrent users with sub-200ms authentication response times
- Optimize for 2G/3G networks with <500KB report sizes and 60%+ compression
- Maintain 99.5% uptime with automated health monitoring and failover
- Ensure security through encryption (AES-256 at rest, TLS 1.3 in transit), bcrypt password hashing, and comprehensive input validation
- Achieve GDPR compliance with data anonymization, retention policies, and user consent management
- Provide 85%+ unit test coverage with property-based testing for validation rules

## Architecture

### High-Level Architecture

The Core Module follows a layered architecture pattern with four primary components:

```
┌─────────────────────────────────────────────────────────────┐
│                     API Gateway Layer                        │
│            (Request routing, rate limiting)                  │
└─────────────────────────────────────────────────────────────┘
                              │
        ┌─────────────────────┼─────────────────────┐
        │                     │                     │
        ▼                     ▼                     ▼
┌──────────────┐    ┌──────────────────┐    ┌──────────────┐
│ Validator    │    │ Authentication   │    │   Report     │
│              │    │    Service       │    │  Generator   │
└──────────────┘    └──────────────────┘    └──────────────┘
        │                     │                     │
        └─────────────────────┼─────────────────────┘
                              ▼
                    ┌──────────────────┐
                    │  Database        │
                    │   Manager        │
                    └──────────────────┘
                              │
                              ▼
                    ┌──────────────────┐
                    │   PostgreSQL     │
                    │   Database       │
                    └──────────────────┘
```


### Component Interaction Flow

1. **Request Flow**: API Gateway → Validator → Business Logic Component → Database Manager → Database
2. **Authentication Flow**: API Gateway → Authentication Service → Database Manager → Session Store
3. **Report Generation Flow**: Report Generator → Database Manager → Data Aggregation → Format Rendering → Compression

### Technology Stack

- **Database**: PostgreSQL 14+ with connection pooling via PgBouncer
- **Caching**: Redis for session storage and frequently accessed data
- **Encryption**: AES-256-GCM for data at rest, TLS 1.3 for data in transit
- **Password Hashing**: bcrypt with work factor 12
- **Compression**: gzip for API responses, image optimization for reports
- **Testing**: pytest for unit/integration tests, Hypothesis for property-based testing

## Components and Interfaces

### 1. Database Manager Component

The Database Manager provides connection pooling, transaction management, and data access abstraction.

#### Responsibilities

- Maintain connection pool with 100-500 connections based on load
- Provide connections within 50ms with automatic retry logic
- Manage transactions with READ_COMMITTED isolation
- Encrypt data at rest using AES-256-GCM
- Monitor connection health and log pool metrics
- Handle connection failures with exponential backoff

#### Public Interface

```python
class DatabaseManager:
    def __init__(self, config: DatabaseConfig):
        """Initialize connection pool with specified configuration"""
        
    def get_connection(self, timeout_ms: int = 50) -> Connection:
        """Acquire a connection from the pool within timeout"""
        
    def begin_transaction(self, isolation_level: IsolationLevel = READ_COMMITTED) -> Transaction:
        """Start a new database transaction"""
        
    def execute_query(self, query: str, params: dict, timeout_ms: int = 50) -> QueryResult:
        """Execute a query with parameters and return results"""
        
    def health_check(self) -> HealthStatus:
        """Check connection pool health and return metrics"""
        
    def close(self):
        """Gracefully close all connections in the pool"""
```


#### Transaction Interface

```python
class Transaction:
    def commit(self) -> None:
        """Commit all changes atomically"""
        
    def rollback(self) -> None:
        """Rollback all changes"""
        
    def savepoint(self, name: str) -> Savepoint:
        """Create a savepoint for nested transactions"""
        
    def execute(self, query: str, params: dict) -> QueryResult:
        """Execute query within transaction context"""
```

#### Connection Pool Configuration

- **Minimum connections**: 100
- **Maximum connections**: 500
- **Connection timeout**: 50ms
- **Idle connection test interval**: 30 seconds
- **Max connection lifetime**: 30 minutes
- **Retry attempts**: 3 with exponential backoff (100ms, 200ms, 400ms)
- **Pool utilization warning threshold**: 80%

#### Error Handling

- `ConnectionTimeoutError`: Raised when connection cannot be acquired within timeout
- `TransactionError`: Raised when transaction commit/rollback fails
- `QueryExecutionError`: Raised when query execution fails with details
- `ConnectionPoolExhaustedError`: Raised when pool reaches maximum capacity

### 2. Authentication Service Component

The Authentication Service handles user authentication, session management, and role-based authorization.

#### Responsibilities

- Authenticate users with bcrypt password verification
- Generate cryptographically secure session tokens (256 bits entropy)
- Manage session lifecycle with 24-hour expiration and refresh
- Implement account lockout after 5 failed attempts in 15 minutes
- Enforce role-based access control (farmer, cooperative_admin, stakeholder)
- Encrypt session data using AES-256

#### Public Interface

```python
class AuthenticationService:
    def __init__(self, db_manager: DatabaseManager, session_store: SessionStore):
        """Initialize authentication service with dependencies"""
        
    def authenticate(self, username: str, password: str) -> AuthResult:
        """Authenticate user and create session (200ms target)"""
        
    def validate_session(self, token: str) -> SessionInfo:
        """Validate session token (10ms target)"""
        
    def logout(self, token: str) -> None:
        """Invalidate session immediately"""
        
    def check_permission(self, token: str, resource: str, action: str) -> bool:
        """Verify user has required permission (5ms target)"""
        
    def refresh_session(self, token: str) -> str:
        """Refresh session expiration and return new token"""
```


#### Authentication Result Types

```python
@dataclass
class AuthResult:
    success: bool
    session_token: Optional[str]
    user_id: Optional[str]
    roles: List[str]
    error_code: Optional[str]
    
@dataclass
class SessionInfo:
    user_id: str
    username: str
    roles: List[str]
    created_at: datetime
    expires_at: datetime
    is_valid: bool
```

#### Role-Based Access Control

**Role Hierarchy**:
- `farmer`: Basic user with access to upload images, view own analysis results, submit feedback
- `cooperative_admin`: Elevated access to view activity reports, manage cooperative members, export data
- `stakeholder`: Read-only access to environmental impact reports, aggregate statistics, trend analysis

**Permission Model**:
```python
PERMISSIONS = {
    'farmer': ['upload_image', 'view_own_results', 'submit_feedback', 'export_own_data'],
    'cooperative_admin': ['view_activity_reports', 'manage_members', 'export_cooperative_data', 'view_statistics'],
    'stakeholder': ['view_environmental_reports', 'view_aggregate_stats', 'view_trends']
}
```

#### Security Features

- **Password Hashing**: bcrypt with work factor 12 (minimum 100ms computation time)
- **Session Tokens**: 256-bit cryptographically secure random tokens using `secrets.token_urlsafe(32)`
- **Account Lockout**: 5 failed attempts within 15 minutes → 30-minute lockout
- **Timing Attack Prevention**: Minimum 100ms delay on authentication failure
- **Session Encryption**: AES-256-GCM encryption for session data in Redis

### 3. Report Generator Component

The Report Generator creates formatted reports optimized for low-bandwidth networks.

#### Responsibilities

- Generate analysis results reports with waste classification, fragrance scores, economic projections
- Create activity reports with user engagement metrics and pagination
- Produce environmental impact reports with aggregate statistics and visualizations
- Support multiple output formats (PDF, JSON, CSV)
- Render reports in 10 Indian regional languages
- Optimize report size for 2G/3G networks (<500KB)
- Include generation timestamp and version identifier

#### Public Interface

```python
class ReportGenerator:
    def __init__(self, db_manager: DatabaseManager, template_engine: TemplateEngine):
        """Initialize report generator with dependencies"""
        
    def generate_analysis_report(
        self, 
        analysis_id: str, 
        format: ReportFormat, 
        language: str = 'en'
    ) -> Report:
        """Generate analysis results report (500ms target)"""
        
    def generate_activity_report(
        self,
        user_id: str,
        time_period: TimePeriod,
        format: ReportFormat,
        page: int = 1,
        page_size: int = 1000
    ) -> Report:
        """Generate user activity report with pagination"""
        
    def generate_environmental_report(
        self,
        geographic_level: GeographicLevel,
        region_id: str,
        time_period: TimePeriod,
        format: ReportFormat
    ) -> Report:
        """Generate environmental impact report"""
```


#### Report Types and Formats

```python
class ReportFormat(Enum):
    PDF = "pdf"
    JSON = "json"
    CSV = "csv"

class TimePeriod(Enum):
    DAILY = "daily"
    WEEKLY = "weekly"
    MONTHLY = "monthly"
    CUSTOM = "custom"

class GeographicLevel(Enum):
    REGION = "region"
    DISTRICT = "district"
    STATE = "state"

@dataclass
class Report:
    report_id: str
    report_type: str
    format: ReportFormat
    content: bytes
    size_bytes: int
    generated_at: datetime
    version: str
    metadata: dict
```

#### Analysis Report Structure

```json
{
  "report_id": "uuid",
  "generated_at": "2024-01-15T10:30:00Z",
  "version": "1.0",
  "analysis": {
    "waste_classification": {
      "primary_type": "flower_waste",
      "confidence": 0.95,
      "secondary_types": ["leaf_waste"]
    },
    "fragrance_score": {
      "overall_score": 8.2,
      "intensity": 7.5,
      "quality": 8.9,
      "longevity": 8.0
    },
    "economic_projection": {
      "estimated_value_inr": 1250,
      "market_demand": "high",
      "processing_cost_inr": 300,
      "net_value_inr": 950
    },
    "environmental_impact": {
      "co2_reduction_kg": 2.5,
      "waste_diverted_kg": 5.0,
      "resource_conservation_score": 7.8
    }
  }
}
```

#### Low-Bandwidth Optimization

- **Compression**: gzip compression achieving 60%+ size reduction
- **Image Optimization**: Reduce chart/graph resolution for mobile, use WebP format
- **Progressive Loading**: Send critical data first, defer non-essential content
- **Caching**: Cache report templates and static assets with 5-minute TTL
- **Minification**: Remove whitespace from JSON/CSV outputs

### 4. Validator Component

The Validator performs comprehensive input validation and sanitization for security and data integrity.

#### Responsibilities

- Validate user inputs against defined rules (SQL injection, XSS prevention)
- Validate image uploads (format, size, dimensions, malware scanning)
- Validate GPS coordinates and location data
- Validate feedback and ratings
- Enforce data integrity constraints
- Sanitize inputs and strip sensitive metadata

#### Public Interface

```python
class Validator:
    def validate_user_input(self, input_data: dict, schema: ValidationSchema) -> ValidationResult:
        """Validate user input against schema"""
        
    def validate_image_upload(self, file: UploadedFile) -> ValidationResult:
        """Validate image file for processing"""
        
    def validate_gps_coordinates(self, latitude: float, longitude: float, metadata: dict) -> ValidationResult:
        """Validate GPS coordinates and accuracy"""
        
    def validate_feedback(self, user_id: str, rating: int, text: str) -> ValidationResult:
        """Validate user feedback submission"""
        
    def validate_data_integrity(self, record: dict, schema: DataSchema) -> ValidationResult:
        """Validate data integrity before database write"""
        
    def sanitize_input(self, input_str: str) -> str:
        """Sanitize input by removing dangerous content"""
```


#### Validation Rules

```python
VALIDATION_RULES = {
    'username': {
        'max_length': 100,
        'pattern': r'^[a-zA-Z0-9_-]+$',
        'required': True
    },
    'email': {
        'max_length': 255,
        'pattern': r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$',  # RFC 5322 compliant
        'required': True
    },
    'text_field': {
        'max_length': 255,
        'min_length': 1,
        'required': False
    },
    'description': {
        'max_length': 1000,
        'min_length': 10,
        'required': False
    },
    'rating': {
        'type': 'integer',
        'min': 1,
        'max': 5,
        'required': True
    }
}

IMAGE_VALIDATION = {
    'allowed_formats': ['image/jpeg', 'image/png', 'image/webp'],
    'min_size_bytes': 10 * 1024,  # 10KB
    'max_size_bytes': 10 * 1024 * 1024,  # 10MB
    'min_dimensions': (640, 480),
    'max_dimensions': (4096, 4096)
}

GPS_VALIDATION = {
    'latitude_range': (-90, 90),
    'longitude_range': (-180, 180),
    'india_bounds': {
        'lat_min': 8.0,
        'lat_max': 37.0,
        'lon_min': 68.0,
        'lon_max': 97.0
    },
    'max_accuracy_meters': 100,
    'max_timestamp_age_hours': 24
}
```

#### Validation Result Types

```python
@dataclass
class ValidationResult:
    is_valid: bool
    errors: List[ValidationError]
    sanitized_data: Optional[dict]
    
@dataclass
class ValidationError:
    field: str
    rule: str
    message: str
    error_code: str
```

#### Security Validation Patterns

**SQL Injection Detection**:
```python
SQL_INJECTION_PATTERNS = [
    r"(\bUNION\b.*\bSELECT\b)",
    r"(\bDROP\b.*\bTABLE\b)",
    r"(\bINSERT\b.*\bINTO\b)",
    r"(--|\#|\/\*|\*\/)",
    r"(\bOR\b.*=.*)",
    r"(\bAND\b.*=.*)"
]
```

**XSS Attack Detection**:
```python
XSS_PATTERNS = [
    r"<script[^>]*>.*?</script>",
    r"javascript:",
    r"on\w+\s*=",
    r"<iframe[^>]*>",
    r"<object[^>]*>",
    r"<embed[^>]*>"
]
```

## Data Models

### User Model

```python
@dataclass
class User:
    user_id: str  # UUID
    username: str  # max 100 chars
    email: str  # RFC 5322 compliant
    password_hash: str  # bcrypt with work factor 12
    roles: List[str]  # ['farmer', 'cooperative_admin', 'stakeholder']
    created_at: datetime
    updated_at: datetime
    last_login: Optional[datetime]
    account_locked_until: Optional[datetime]
    failed_login_attempts: int
    preferences: UserPreferences
```


### Session Model

```python
@dataclass
class Session:
    session_id: str  # UUID
    user_id: str
    token: str  # 256-bit secure token
    created_at: datetime
    expires_at: datetime  # 24 hours from creation
    last_accessed: datetime
    ip_address: str
    user_agent: str
    encrypted_data: bytes  # AES-256-GCM encrypted session data
```

### Analysis Result Model

```python
@dataclass
class AnalysisResult:
    analysis_id: str  # UUID
    user_id: str
    image_id: str
    waste_classification: WasteClassification
    fragrance_score: FragranceScore
    economic_projection: EconomicProjection
    environmental_impact: EnvironmentalImpact
    gps_coordinates: Optional[GPSCoordinates]
    created_at: datetime
    processing_time_ms: int

@dataclass
class WasteClassification:
    primary_type: str
    confidence: float  # 0.0 to 1.0
    secondary_types: List[str]

@dataclass
class FragranceScore:
    overall_score: float  # 0.0 to 10.0
    intensity: float
    quality: float
    longevity: float

@dataclass
class EconomicProjection:
    estimated_value_inr: float
    market_demand: str  # 'low', 'medium', 'high'
    processing_cost_inr: float
    net_value_inr: float

@dataclass
class EnvironmentalImpact:
    co2_reduction_kg: float
    waste_diverted_kg: float
    resource_conservation_score: float
```

### Activity Log Model

```python
@dataclass
class ActivityLog:
    log_id: str  # UUID
    user_id: str
    action_type: str  # 'upload', 'analysis', 'login', 'report_view'
    timestamp: datetime
    metadata: dict
    ip_address: str
    success: bool
```

### Feedback Model

```python
@dataclass
class Feedback:
    feedback_id: str  # UUID
    user_id: str
    analysis_id: Optional[str]
    rating: int  # 1 to 5
    text: str  # 10 to 1000 chars, sanitized
    flagged_for_moderation: bool
    created_at: datetime
```

### Database Schema

```sql
-- Users table
CREATE TABLE users (
    user_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    username VARCHAR(100) UNIQUE NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    roles TEXT[] NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    last_login TIMESTAMP WITH TIME ZONE,
    account_locked_until TIMESTAMP WITH TIME ZONE,
    failed_login_attempts INTEGER DEFAULT 0,
    preferences JSONB,
    CONSTRAINT valid_email CHECK (email ~* '^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$')
);

CREATE INDEX idx_users_username ON users(username);
CREATE INDEX idx_users_email ON users(email);

-- Sessions table (stored in Redis for performance)
-- Redis key format: session:{token}
-- Redis value: encrypted JSON with session data
-- TTL: 24 hours

-- Analysis results table
CREATE TABLE analysis_results (
    analysis_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
    image_id UUID NOT NULL,
    waste_classification JSONB NOT NULL,
    fragrance_score JSONB NOT NULL,
    economic_projection JSONB NOT NULL,
    environmental_impact JSONB NOT NULL,
    gps_coordinates JSONB,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    processing_time_ms INTEGER,
    CONSTRAINT valid_gps CHECK (
        gps_coordinates IS NULL OR (
            (gps_coordinates->>'latitude')::FLOAT BETWEEN -90 AND 90 AND
            (gps_coordinates->>'longitude')::FLOAT BETWEEN -180 AND 180
        )
    )
);

CREATE INDEX idx_analysis_user_id ON analysis_results(user_id);
CREATE INDEX idx_analysis_created_at ON analysis_results(created_at);

-- Activity logs table
CREATE TABLE activity_logs (
    log_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES users(user_id) ON DELETE SET NULL,
    action_type VARCHAR(50) NOT NULL,
    timestamp TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    metadata JSONB,
    ip_address INET,
    success BOOLEAN DEFAULT TRUE
);

CREATE INDEX idx_activity_user_id ON activity_logs(user_id);
CREATE INDEX idx_activity_timestamp ON activity_logs(timestamp);
CREATE INDEX idx_activity_action_type ON activity_logs(action_type);

-- Feedback table
CREATE TABLE feedback (
    feedback_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
    analysis_id UUID REFERENCES analysis_results(analysis_id) ON DELETE SET NULL,
    rating INTEGER NOT NULL CHECK (rating BETWEEN 1 AND 5),
    text TEXT NOT NULL CHECK (LENGTH(text) BETWEEN 10 AND 1000),
    flagged_for_moderation BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_feedback_user_id ON feedback(user_id);
CREATE INDEX idx_feedback_flagged ON feedback(flagged_for_moderation) WHERE flagged_for_moderation = TRUE;
```


## API Specifications

### Authentication Endpoints

#### POST /api/v1/auth/login

Authenticate user and create session.

**Request**:
```json
{
  "username": "string (max 100 chars)",
  "password": "string"
}
```

**Response (200 OK)**:
```json
{
  "success": true,
  "session_token": "string (256-bit token)",
  "user_id": "uuid",
  "roles": ["farmer"],
  "expires_at": "2024-01-16T10:30:00Z"
}
```

**Response (401 Unauthorized)**:
```json
{
  "success": false,
  "error_code": "INVALID_CREDENTIALS",
  "message": "Invalid username or password"
}
```

**Response (423 Locked)**:
```json
{
  "success": false,
  "error_code": "ACCOUNT_LOCKED",
  "message": "Account locked until 2024-01-15T11:00:00Z",
  "locked_until": "2024-01-15T11:00:00Z"
}
```

**Performance**: 200ms target, minimum 100ms delay on failure

#### POST /api/v1/auth/logout

Invalidate session token.

**Request Headers**:
```
Authorization: Bearer {session_token}
```

**Response (200 OK)**:
```json
{
  "success": true,
  "message": "Session invalidated"
}
```

#### GET /api/v1/auth/validate

Validate session token.

**Request Headers**:
```
Authorization: Bearer {session_token}
```

**Response (200 OK)**:
```json
{
  "valid": true,
  "user_id": "uuid",
  "username": "string",
  "roles": ["farmer"],
  "expires_at": "2024-01-16T10:30:00Z"
}
```

**Performance**: 10ms target

### Report Generation Endpoints

#### POST /api/v1/reports/analysis

Generate analysis results report.

**Request Headers**:
```
Authorization: Bearer {session_token}
```

**Request**:
```json
{
  "analysis_id": "uuid",
  "format": "pdf|json|csv",
  "language": "en|hi|ta|te|bn|mr|gu|kn|ml|pa"
}
```

**Response (200 OK)**:
```json
{
  "report_id": "uuid",
  "format": "pdf",
  "size_bytes": 245678,
  "download_url": "/api/v1/reports/download/{report_id}",
  "generated_at": "2024-01-15T10:30:00Z",
  "version": "1.0"
}
```

**Performance**: 500ms target

#### POST /api/v1/reports/activity

Generate user activity report.

**Request Headers**:
```
Authorization: Bearer {session_token}
```

**Request**:
```json
{
  "user_id": "uuid",
  "time_period": "daily|weekly|monthly|custom",
  "start_date": "2024-01-01",
  "end_date": "2024-01-31",
  "format": "pdf|json|csv",
  "page": 1,
  "page_size": 1000
}
```

**Response (200 OK)**:
```json
{
  "report_id": "uuid",
  "format": "json",
  "total_records": 5432,
  "page": 1,
  "page_size": 1000,
  "total_pages": 6,
  "download_url": "/api/v1/reports/download/{report_id}",
  "generated_at": "2024-01-15T10:30:00Z"
}
```

#### POST /api/v1/reports/environmental

Generate environmental impact report.

**Request Headers**:
```
Authorization: Bearer {session_token}
```

**Request**:
```json
{
  "geographic_level": "region|district|state",
  "region_id": "string",
  "time_period": "daily|weekly|monthly|custom",
  "start_date": "2024-01-01",
  "end_date": "2024-01-31",
  "format": "pdf|json|csv"
}
```

**Response (200 OK)**:
```json
{
  "report_id": "uuid",
  "format": "pdf",
  "size_bytes": 387654,
  "download_url": "/api/v1/reports/download/{report_id}",
  "generated_at": "2024-01-15T10:30:00Z",
  "metrics": {
    "total_waste_processed_kg": 125000,
    "co2_reduction_kg": 31250,
    "resource_conservation_score": 8.5
  }
}
```

### Validation Endpoints

#### POST /api/v1/validate/image

Validate image upload before processing.

**Request**:
```
Content-Type: multipart/form-data
file: binary (image file)
```

**Response (200 OK)**:
```json
{
  "valid": true,
  "file_size_bytes": 2456789,
  "format": "image/jpeg",
  "dimensions": {
    "width": 1920,
    "height": 1080
  },
  "sanitized": true
}
```

**Response (400 Bad Request)**:
```json
{
  "valid": false,
  "errors": [
    {
      "field": "file",
      "rule": "max_size",
      "message": "File size exceeds 10MB limit",
      "error_code": "FILE_TOO_LARGE"
    }
  ]
}
```

#### POST /api/v1/validate/gps

Validate GPS coordinates.

**Request**:
```json
{
  "latitude": 28.6139,
  "longitude": 77.2090,
  "accuracy_meters": 15,
  "timestamp": "2024-01-15T10:30:00Z"
}
```

**Response (200 OK)**:
```json
{
  "valid": true,
  "within_india": true,
  "accuracy_acceptable": true
}
```

### Health Check Endpoint

#### GET /api/v1/health

Check system health status.

**Response (200 OK)**:
```json
{
  "status": "healthy",
  "timestamp": "2024-01-15T10:30:00Z",
  "components": {
    "database": {
      "status": "healthy",
      "pool_utilization": 0.45,
      "active_connections": 45,
      "response_time_ms": 12
    },
    "redis": {
      "status": "healthy",
      "memory_usage_mb": 256,
      "response_time_ms": 2
    },
    "api": {
      "status": "healthy",
      "requests_per_second": 1250,
      "avg_response_time_ms": 85
    }
  }
}
```

**Performance**: 100ms target


## Security Architecture

### Encryption Strategy

#### Data at Rest

- **Algorithm**: AES-256-GCM (Galois/Counter Mode)
- **Key Management**: AWS KMS or HashiCorp Vault for key storage and rotation
- **Key Rotation**: Automatic rotation every 90 days
- **Encrypted Data**:
  - User passwords (bcrypt hashed, then encrypted)
  - Session data in Redis
  - Sensitive user preferences
  - Personal identifiable information (PII)
  - Binary data (images, documents)

**Implementation**:
```python
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
import os

class EncryptionService:
    def __init__(self, key: bytes):
        self.cipher = AESGCM(key)  # 256-bit key
    
    def encrypt(self, plaintext: bytes) -> tuple[bytes, bytes]:
        nonce = os.urandom(12)  # 96-bit nonce
        ciphertext = self.cipher.encrypt(nonce, plaintext, None)
        return nonce, ciphertext
    
    def decrypt(self, nonce: bytes, ciphertext: bytes) -> bytes:
        return self.cipher.decrypt(nonce, ciphertext, None)
```

#### Data in Transit

- **Protocol**: TLS 1.3 (minimum version)
- **Cipher Suites**: 
  - TLS_AES_256_GCM_SHA384
  - TLS_CHACHA20_POLY1305_SHA256
- **Certificate Management**: Let's Encrypt with automatic renewal
- **HSTS**: Enabled with max-age=31536000, includeSubDomains
- **Certificate Pinning**: Implemented for mobile clients

### Authentication Security

#### Password Security

- **Hashing Algorithm**: bcrypt with work factor 12
- **Salt**: Automatically generated per password (128-bit)
- **Minimum Computation Time**: 100ms to prevent timing attacks
- **Password Requirements**:
  - Minimum 8 characters
  - At least one uppercase letter
  - At least one lowercase letter
  - At least one digit
  - At least one special character

**Implementation**:
```python
import bcrypt

def hash_password(password: str) -> str:
    salt = bcrypt.gensalt(rounds=12)
    return bcrypt.hashpw(password.encode('utf-8'), salt).decode('utf-8')

def verify_password(password: str, password_hash: str) -> bool:
    return bcrypt.checkpw(password.encode('utf-8'), password_hash.encode('utf-8'))
```

#### Session Token Security

- **Token Generation**: `secrets.token_urlsafe(32)` for 256 bits of entropy
- **Token Storage**: Redis with encrypted values
- **Token Transmission**: HTTPS only, HttpOnly cookies
- **Token Expiration**: 24 hours with automatic refresh on activity
- **Token Invalidation**: Immediate on logout, automatic on expiration

**Implementation**:
```python
import secrets
from datetime import datetime, timedelta

def generate_session_token() -> str:
    return secrets.token_urlsafe(32)  # 256 bits

def create_session(user_id: str) -> dict:
    return {
        'session_id': str(uuid.uuid4()),
        'user_id': user_id,
        'token': generate_session_token(),
        'created_at': datetime.utcnow(),
        'expires_at': datetime.utcnow() + timedelta(hours=24)
    }
```

### Attack Prevention

#### SQL Injection Prevention

- **Parameterized Queries**: All database queries use parameterized statements
- **Input Validation**: Validator component checks for SQL injection patterns
- **ORM Usage**: SQLAlchemy ORM for additional protection layer
- **Least Privilege**: Database users have minimal required permissions

#### XSS Prevention

- **Input Sanitization**: Remove HTML tags and script content from user inputs
- **Output Encoding**: Encode all user-generated content before rendering
- **Content Security Policy**: Strict CSP headers to prevent inline scripts
- **Validation**: Validator component checks for XSS patterns

#### CSRF Prevention

- **CSRF Tokens**: Unique token per session, validated on state-changing requests
- **SameSite Cookies**: Set to 'Strict' for session cookies
- **Origin Validation**: Verify Origin and Referer headers

#### Rate Limiting

- **Authentication Endpoints**: 5 attempts per 15 minutes per IP
- **API Endpoints**: 1000 requests per hour per user
- **Report Generation**: 10 reports per hour per user
- **Implementation**: Redis-based sliding window counter

**Implementation**:
```python
from datetime import datetime, timedelta
import redis

class RateLimiter:
    def __init__(self, redis_client: redis.Redis):
        self.redis = redis_client
    
    def check_rate_limit(self, key: str, max_requests: int, window_seconds: int) -> bool:
        now = datetime.utcnow().timestamp()
        window_start = now - window_seconds
        
        # Remove old entries
        self.redis.zremrangebyscore(key, 0, window_start)
        
        # Count requests in window
        request_count = self.redis.zcard(key)
        
        if request_count >= max_requests:
            return False
        
        # Add current request
        self.redis.zadd(key, {str(now): now})
        self.redis.expire(key, window_seconds)
        
        return True
```

#### Account Lockout

- **Failed Login Threshold**: 5 attempts within 15 minutes
- **Lockout Duration**: 30 minutes
- **Lockout Tracking**: Redis-based counter with automatic expiration
- **Notification**: Email notification on account lockout

### GDPR Compliance

#### Data Privacy Principles

1. **Lawfulness, Fairness, Transparency**: Explicit user consent for data collection
2. **Purpose Limitation**: Data used only for stated purposes
3. **Data Minimization**: Collect only necessary data
4. **Accuracy**: Mechanisms for users to update their data
5. **Storage Limitation**: 90-day retention after account deletion
6. **Integrity and Confidentiality**: Encryption and access controls

#### User Rights Implementation

**Right to Access**:
```python
def export_user_data(user_id: str) -> dict:
    """Export all user data in machine-readable JSON format"""
    return {
        'user_profile': get_user_profile(user_id),
        'analysis_results': get_user_analyses(user_id),
        'activity_logs': get_user_activities(user_id),
        'feedback': get_user_feedback(user_id),
        'preferences': get_user_preferences(user_id)
    }
```

**Right to Erasure**:
```python
def delete_user_data(user_id: str):
    """Delete user data with 90-day retention for legal compliance"""
    deletion_date = datetime.utcnow() + timedelta(days=90)
    
    # Mark for deletion
    mark_user_for_deletion(user_id, deletion_date)
    
    # Anonymize immediately in reports
    anonymize_user_in_reports(user_id)
    
    # Schedule permanent deletion
    schedule_permanent_deletion(user_id, deletion_date)
```

**Right to Data Portability**:
- Export format: JSON (machine-readable)
- Delivery: Secure download link valid for 48 hours
- Processing time: Within 48 hours of request

#### Consent Management

```python
@dataclass
class UserConsent:
    user_id: str
    consent_type: str  # 'location_data', 'analytics', 'marketing'
    granted: bool
    timestamp: datetime
    ip_address: str
    
def check_consent(user_id: str, consent_type: str) -> bool:
    """Verify user has granted specific consent"""
    consent = get_user_consent(user_id, consent_type)
    return consent and consent.granted
```

#### Data Anonymization

```python
def anonymize_pii(data: dict) -> dict:
    """Anonymize personal identifiable information"""
    anonymized = data.copy()
    
    # Hash identifiers
    if 'user_id' in anonymized:
        anonymized['user_id'] = hash_identifier(anonymized['user_id'])
    
    # Remove direct identifiers
    pii_fields = ['email', 'phone', 'name', 'address']
    for field in pii_fields:
        if field in anonymized:
            del anonymized[field]
    
    # Generalize location data
    if 'gps_coordinates' in anonymized:
        anonymized['gps_coordinates'] = generalize_location(
            anonymized['gps_coordinates'], 
            precision_km=10
        )
    
    return anonymized
```


## Performance Optimization

### Database Performance

#### Connection Pooling

- **Pool Size**: 100-500 connections based on load
- **Connection Acquisition**: 50ms timeout with retry logic
- **Connection Validation**: Test idle connections every 30 seconds
- **Connection Lifetime**: Maximum 30 minutes before recycling
- **Pool Monitoring**: Alert when utilization exceeds 80%

**PgBouncer Configuration**:
```ini
[databases]
sugandhsetu = host=localhost port=5432 dbname=sugandhsetu

[pgbouncer]
pool_mode = transaction
max_client_conn = 10000
default_pool_size = 100
reserve_pool_size = 50
reserve_pool_timeout = 3
max_db_connections = 500
server_idle_timeout = 600
server_lifetime = 1800
```

#### Query Optimization

- **Indexing Strategy**: Indexes on frequently queried columns (user_id, created_at, action_type)
- **Query Analysis**: EXPLAIN ANALYZE for queries exceeding 50ms
- **Slow Query Logging**: Log queries exceeding 5 seconds
- **Query Caching**: Redis cache for frequently accessed data (5-minute TTL)
- **Batch Operations**: Batch inserts/updates for bulk operations

**Query Performance Targets**:
- Simple SELECT: <10ms (95th percentile)
- Complex JOIN: <50ms (95th percentile)
- INSERT/UPDATE: <20ms (95th percentile)
- Transaction commit: <30ms (95th percentile)

#### Database Partitioning

```sql
-- Partition activity_logs by month for better query performance
CREATE TABLE activity_logs (
    log_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID,
    action_type VARCHAR(50) NOT NULL,
    timestamp TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    metadata JSONB,
    ip_address INET,
    success BOOLEAN DEFAULT TRUE
) PARTITION BY RANGE (timestamp);

-- Create monthly partitions
CREATE TABLE activity_logs_2024_01 PARTITION OF activity_logs
    FOR VALUES FROM ('2024-01-01') TO ('2024-02-01');

CREATE TABLE activity_logs_2024_02 PARTITION OF activity_logs
    FOR VALUES FROM ('2024-02-01') TO ('2024-03-01');
```

### Caching Strategy

#### Redis Caching

**Cache Layers**:
1. **Session Cache**: Session data with 24-hour TTL
2. **Query Cache**: Frequently accessed database queries with 5-minute TTL
3. **Report Cache**: Generated reports with 1-hour TTL
4. **Static Data Cache**: Reference data (roles, permissions) with 1-day TTL

**Cache Invalidation**:
- Time-based: Automatic expiration via TTL
- Event-based: Invalidate on data updates
- Manual: Admin endpoint to clear specific cache keys

**Implementation**:
```python
import redis
import json
from typing import Optional, Any
from datetime import timedelta

class CacheService:
    def __init__(self, redis_client: redis.Redis):
        self.redis = redis_client
    
    def get(self, key: str) -> Optional[Any]:
        value = self.redis.get(key)
        return json.loads(value) if value else None
    
    def set(self, key: str, value: Any, ttl_seconds: int):
        self.redis.setex(key, ttl_seconds, json.dumps(value))
    
    def delete(self, key: str):
        self.redis.delete(key)
    
    def get_or_compute(self, key: str, compute_fn, ttl_seconds: int) -> Any:
        # Try cache first
        cached = self.get(key)
        if cached is not None:
            return cached
        
        # Compute and cache
        value = compute_fn()
        self.set(key, value, ttl_seconds)
        return value
```

### Low-Bandwidth Optimization

#### Response Compression

- **Algorithm**: gzip compression level 6 (balance between speed and size)
- **Compression Ratio**: Minimum 60% size reduction
- **Threshold**: Compress responses larger than 1KB
- **Content Types**: JSON, HTML, CSS, JavaScript, SVG

**Implementation**:
```python
from flask import Flask, request, make_response
import gzip

def compress_response(response):
    if 'gzip' not in request.headers.get('Accept-Encoding', ''):
        return response
    
    if len(response.data) < 1024:  # Don't compress small responses
        return response
    
    compressed = gzip.compress(response.data, compresslevel=6)
    
    if len(compressed) < len(response.data) * 0.9:  # Only if >10% reduction
        response.data = compressed
        response.headers['Content-Encoding'] = 'gzip'
        response.headers['Content-Length'] = len(compressed)
    
    return response
```

#### Request Batching

- **Batch Size**: Up to 10 requests per batch
- **Batch Timeout**: 100ms maximum wait time
- **Supported Operations**: Read operations, validation requests
- **Network Savings**: 50%+ reduction in round trips

#### Progressive Data Loading

- **Initial Load**: Critical data only (first 2 seconds)
- **Lazy Loading**: Non-essential data loaded on demand
- **Pagination**: Maximum 1000 records per page
- **Streaming**: Large reports streamed in chunks

### Scalability Architecture

#### Horizontal Scaling

```
                    ┌─────────────────┐
                    │  Load Balancer  │
                    │   (HAProxy)     │
                    └─────────────────┘
                            │
        ┌───────────────────┼───────────────────┐
        │                   │                   │
        ▼                   ▼                   ▼
┌──────────────┐    ┌──────────────┐    ┌──────────────┐
│  API Server  │    │  API Server  │    │  API Server  │
│   Instance 1 │    │   Instance 2 │    │   Instance N │
└──────────────┘    └──────────────┘    └──────────────┘
        │                   │                   │
        └───────────────────┼───────────────────┘
                            │
        ┌───────────────────┼───────────────────┐
        │                   │                   │
        ▼                   ▼                   ▼
┌──────────────┐    ┌──────────────┐    ┌──────────────┐
│  PostgreSQL  │    │    Redis     │    │   Storage    │
│   Primary    │    │   Cluster    │    │   (S3/GCS)   │
└──────────────┘    └──────────────┘    └──────────────┘
        │
        ▼
┌──────────────┐
│  PostgreSQL  │
│   Replica    │
└──────────────┘
```

#### Load Balancing Strategy

- **Algorithm**: Least connections with health checks
- **Health Check**: Every 10 seconds, 3 consecutive failures trigger removal
- **Session Affinity**: Not required (stateless API with Redis sessions)
- **SSL Termination**: At load balancer level

#### Auto-Scaling Rules

- **Scale Up**: When CPU > 70% for 5 minutes OR request queue > 100
- **Scale Down**: When CPU < 30% for 15 minutes AND request queue < 10
- **Minimum Instances**: 3 (for high availability)
- **Maximum Instances**: 50 (cost control)

### Monitoring and Alerting

#### Key Metrics

**Performance Metrics**:
- API response time (p50, p95, p99)
- Database query time (p50, p95, p99)
- Cache hit rate
- Request throughput (requests/second)
- Error rate (errors/total requests)

**Resource Metrics**:
- CPU utilization
- Memory utilization
- Database connection pool utilization
- Redis memory usage
- Network bandwidth

**Business Metrics**:
- Active users (concurrent)
- Authentication success rate
- Report generation success rate
- Average report size

#### Alert Thresholds

```yaml
alerts:
  - name: high_response_time
    condition: api_response_time_p95 > 500ms
    duration: 5m
    severity: warning
    
  - name: database_pool_exhaustion
    condition: db_pool_utilization > 90%
    duration: 2m
    severity: critical
    
  - name: high_error_rate
    condition: error_rate > 5%
    duration: 3m
    severity: critical
    
  - name: low_cache_hit_rate
    condition: cache_hit_rate < 70%
    duration: 10m
    severity: warning
    
  - name: authentication_failures
    condition: auth_failure_rate > 20%
    duration: 5m
    severity: warning
```


## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system—essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*

### Property Reflection

After analyzing all acceptance criteria, I identified the following redundancies and consolidations:

- **Encryption round-trip properties** (1.6, 4.5, 13.5): These can be consolidated into a single comprehensive encryption property
- **GPS validation properties** (11.1, 11.2, 11.3, 11.4, 11.5): These can be combined into one comprehensive GPS validation property
- **Input length validation** (9.5, 12.2): These are specific instances of a general length validation property
- **Report content properties** (6.2, 7.2, 8.1): These are specific instances of required field validation
- **Round-trip properties** (18.1-18.5): These are the core properties that subsume many other validation properties

The following properties provide unique validation value after consolidation:

### Property 1: Database Connection Acquisition Performance

*For any* database operation request, the Database_Manager should provide a connection within 50ms under normal load conditions.

**Validates: Requirements 1.2**

### Property 2: Connection Retry with Exponential Backoff

*For any* connection failure, the Database_Manager should retry exactly 3 times with exponential backoff delays (100ms, 200ms, 400ms) before returning an error.

**Validates: Requirements 1.3**

### Property 3: Encryption Round-Trip Preservation

*For any* data (session data, binary data, or database records), encrypting with AES-256 then decrypting should produce data equivalent to the original.

**Validates: Requirements 1.6, 4.5, 13.5**

### Property 4: Transaction Atomicity

*For any* transaction, either all changes should be visible after commit or no changes should be visible after rollback.

**Validates: Requirements 2.2, 2.3**

### Property 5: Savepoint Round-Trip

*For any* transaction with savepoints, creating a savepoint, making changes, then rolling back to the savepoint should restore the database state to the savepoint moment.

**Validates: Requirements 2.5**

### Property 6: Authentication Performance

*For any* valid credentials, the Authentication_Service should create a session within 200ms.

**Validates: Requirements 3.1**

### Property 7: Timing Attack Prevention

*For any* invalid credentials, the Authentication_Service should delay the response by at least 100ms to prevent timing attacks.

**Validates: Requirements 3.2**

### Property 8: Password Hash Verification

*For any* password, hashing with bcrypt work factor 12 should produce a valid bcrypt hash that can be verified against the original password.

**Validates: Requirements 3.4**

### Property 9: Session Token Uniqueness and Entropy

*For any* generated session token, it should be unique (not matching any existing token) and have 256 bits of entropy (32 URL-safe characters).

**Validates: Requirements 3.5**

### Property 10: Session Expiration Timing

*For any* created session, the expiration timestamp should be exactly 24 hours from the creation timestamp.

**Validates: Requirements 3.6**

### Property 11: Session Validation Performance

*For any* valid session token, validation should complete within 10ms.

**Validates: Requirements 4.1**

### Property 12: Expired Session Rejection

*For any* session token with expiration timestamp in the past, validation should fail with a session expired error.

**Validates: Requirements 4.2**

### Property 13: Logout Invalidation

*For any* active session, after logout the session token should immediately fail validation.

**Validates: Requirements 4.3**

### Property 14: Session Refresh Extension

*For any* active session, making an authenticated request should extend the expiration timestamp by 24 hours from the request time.

**Validates: Requirements 4.4**

### Property 15: Role Loading on Authentication

*For any* user, successful authentication should return all assigned roles and permissions for that user.

**Validates: Requirements 5.1**

### Property 16: Permission Check Performance

*For any* permission verification request, the check should complete within 5ms.

**Validates: Requirements 5.2**

### Property 17: Authorization Failure Handling

*For any* access attempt to a protected resource without required permissions, the system should return an insufficient permissions error and log the attempt.

**Validates: Requirements 5.4**

### Property 18: Report Generation Performance

*For any* analysis results, the Report_Generator should create a formatted report within 500ms.

**Validates: Requirements 6.1**

### Property 19: Analysis Report Completeness

*For any* analysis report, it should contain all required fields: waste classification, fragrance score, economic projection, environmental impact, generation timestamp, and version identifier.

**Validates: Requirements 6.2, 6.5**

### Property 20: Multi-Format Report Support

*For any* report data, the Report_Generator should successfully generate the report in all three formats (PDF, JSON, CSV) with equivalent content.

**Validates: Requirements 6.3**

### Property 21: Multilingual Report Rendering

*For any* report and any of the 10 supported Indian regional languages, the Report_Generator should successfully render the report in that language.

**Validates: Requirements 6.4**

### Property 22: Report Size Optimization

*For any* generated report, the compressed size should not exceed 500KB for 2G/3G network compatibility.

**Validates: Requirements 6.6**

### Property 23: Activity Report Time Period Aggregation

*For any* specified time period, the activity report should include all and only the user activities that occurred within that time period.

**Validates: Requirements 7.1**

### Property 24: Activity Report Metrics Completeness

*For any* activity report, it should contain all required metrics: total uploads, analysis requests, login frequency, and feature usage.

**Validates: Requirements 7.2**

### Property 25: PII Anonymization in Reports

*For any* activity or environmental report, all personal identifiable information (email, phone, name, address) should be removed or hashed.

**Validates: Requirements 7.3, 21.3**

### Property 26: Time Period Filter Support

*For any* time period type (daily, weekly, monthly, custom), the Report_Generator should successfully generate reports with that filter.

**Validates: Requirements 7.4**

### Property 27: Report Pagination

*For any* activity dataset exceeding 10,000 records, the results should be paginated with maximum 1,000 records per page.

**Validates: Requirements 7.5**

### Property 28: Environmental Metrics Calculation

*For any* environmental data, the report should include all calculated metrics: total waste processed, CO2 reduction, and resource conservation score.

**Validates: Requirements 8.1**

### Property 29: Environmental Trend Comparison

*For any* time period in an environmental report, the report should include comparison data with the previous equivalent time period.

**Validates: Requirements 8.2**

### Property 30: Environmental Report Visualization

*For any* environmental report, it should include charts and graphs optimized for low bandwidth (WebP format, reduced resolution).

**Validates: Requirements 8.3**

### Property 31: Geographic Aggregation Support

*For any* geographic level (region, district, state), the Report_Generator should successfully aggregate environmental data at that level.

**Validates: Requirements 8.4**

### Property 32: Input Validation Execution

*For any* user input with defined validation rules, the Validator should execute all applicable rules before allowing processing.

**Validates: Requirements 9.1**

### Property 33: SQL Injection Prevention

*For any* input containing SQL injection patterns (UNION SELECT, DROP TABLE, OR 1=1, etc.), the Validator should reject the input with a validation error.

**Validates: Requirements 9.2**

### Property 34: XSS Attack Prevention

*For any* input containing XSS attack patterns (<script>, javascript:, onerror=, etc.), the Validator should reject the input with a validation error.

**Validates: Requirements 9.3**

### Property 35: Validation Error Descriptiveness

*For any* validation failure, the error message should identify which specific validation rule failed and which field caused the failure.

**Validates: Requirements 9.4**

### Property 36: Input Length Enforcement

*For any* input field with a maximum length constraint, inputs exceeding that length should be rejected with a validation error.

**Validates: Requirements 9.5, 12.2**

### Property 37: Email Format Validation

*For any* email address string, the Validator should accept valid RFC 5322 compliant emails and reject invalid formats.

**Validates: Requirements 9.6**

### Property 38: Image Format Validation

*For any* uploaded file, the Validator should accept only JPEG, PNG, or WebP formats and reject all other formats.

**Validates: Requirements 10.1**

### Property 39: Image Size Validation

*For any* uploaded image, the Validator should accept files between 10KB and 10MB and reject files outside this range.

**Validates: Requirements 10.2**

### Property 40: Image Dimension Validation

*For any* uploaded image, the Validator should accept dimensions between 640x480 and 4096x4096 pixels and reject images outside this range.

**Validates: Requirements 10.3**

### Property 41: Malware Detection

*For any* uploaded file containing known malware signatures, the Validator should reject the file and log a security event.

**Validates: Requirements 10.4**

### Property 42: Image Validation Error Codes

*For any* image validation failure, the error response should include a specific error code indicating the exact failure reason (format, size, dimensions, malware).

**Validates: Requirements 10.5**

### Property 43: EXIF Metadata Stripping

*For any* image with EXIF metadata, the sanitized image should not contain sensitive metadata fields (GPS location, camera serial number, owner name).

**Validates: Requirements 10.6**

### Property 44: GPS Coordinate Validation

*For any* GPS coordinates, the Validator should verify latitude is between -90 and 90, longitude is between -180 and 180, coordinates fall within Indian boundaries, accuracy is within 100 meters, and timestamp is within 24 hours.

**Validates: Requirements 11.1, 11.2, 11.3, 11.4, 11.5**

### Property 45: Rating Value Validation

*For any* submitted rating, the Validator should accept integers between 1 and 5 (inclusive) and reject all other values.

**Validates: Requirements 12.1**

### Property 46: Feedback Prerequisite Validation

*For any* feedback submission, the Validator should verify the user has completed at least one analysis before accepting the feedback.

**Validates: Requirements 12.3**

### Property 47: Feedback Sanitization

*For any* feedback text containing HTML tags or script content, the sanitized version should have all such content removed while preserving plain text.

**Validates: Requirements 12.4**

### Property 48: Profanity Flagging

*For any* feedback text containing profanity or inappropriate content from a defined list, the Validator should flag the feedback for moderation review.

**Validates: Requirements 12.5**

### Property 49: Required Field Validation

*For any* database write operation, the Validator should verify all required fields are present and non-null before allowing the write.

**Validates: Requirements 13.1**

### Property 50: Foreign Key Validation

*For any* relational data with foreign key references, the Validator should verify the referenced records exist in parent tables before allowing the write.

**Validates: Requirements 13.2**

### Property 51: Numeric Range Validation

*For any* numeric field with defined acceptable ranges, the Validator should accept values within range and reject values outside range.

**Validates: Requirements 13.3**

### Property 52: Timestamp Format Validation

*For any* timestamp field, the Validator should accept ISO 8601 format with UTC timezone and reject other formats.

**Validates: Requirements 13.4**

### Property 53: Validation-Sanitization Round-Trip

*For any* valid input, applying validation then sanitization then validation again should produce equivalent validation results (both pass).

**Validates: Requirements 18.1**

### Property 54: Report Generation Round-Trip

*For any* valid report data, generating a report in JSON format, parsing it, then generating again should produce equivalent report content.

**Validates: Requirements 18.2**

### Property 55: Session Serialization Round-Trip

*For any* valid session object, serializing to encrypted format, deserializing, then serializing again should produce equivalent encrypted data.

**Validates: Requirements 18.3**

### Property 56: GPS Normalization Round-Trip

*For any* valid GPS coordinates, normalizing then denormalizing should preserve coordinate accuracy within 0.0001 degrees.

**Validates: Requirements 18.4**

### Property 57: Database Write-Read Round-Trip

*For any* valid database record, writing to database, reading back, then writing again should produce equivalent data in the database.

**Validates: Requirements 18.5**

### Property 58: Health Check Performance

*For any* health check request, the response should be returned within 100ms with current system status.

**Validates: Requirements 19.3**

### Property 59: Response Compression Efficiency

*For any* API response larger than 1KB, gzip compression should reduce the size by at least 60%.

**Validates: Requirements 20.1**

### Property 60: Request Batching Efficiency

*For any* batch of N requests (where N ≤ 10), batching should reduce network round trips by at least 50% compared to individual requests.

**Validates: Requirements 20.2**

### Property 61: Cache Hit Within TTL

*For any* cached data, requests within the 5-minute TTL should be served from cache without database access.

**Validates: Requirements 20.3**

### Property 62: Progressive Loading Performance

*For any* large report (>100KB), the initial data chunk should be available for rendering within 2 seconds.

**Validates: Requirements 20.5**

### Property 63: Data Export Completeness

*For any* user data export request, the exported JSON should contain all personal data: user profile, analysis results, activity logs, feedback, and preferences.

**Validates: Requirements 21.2**

### Property 64: Location Data Consent Verification

*For any* location data collection attempt, the system should verify explicit user consent was granted before collecting the data.

**Validates: Requirements 21.4**

### Property 65: Data Access Logging

*For any* personal data access event, a log entry should be created containing timestamp, accessor identity, and access purpose.

**Validates: Requirements 21.6**


## Error Handling

### Error Classification

The Core Module uses a hierarchical error classification system:

```python
class ErrorSeverity(Enum):
    INFO = "info"           # Informational, no action needed
    WARNING = "warning"     # Potential issue, system continues
    ERROR = "error"         # Operation failed, user action needed
    CRITICAL = "critical"   # System component failure, immediate attention required

class ErrorCategory(Enum):
    VALIDATION = "validation"
    AUTHENTICATION = "authentication"
    AUTHORIZATION = "authorization"
    DATABASE = "database"
    NETWORK = "network"
    SYSTEM = "system"
    SECURITY = "security"

@dataclass
class ErrorResponse:
    error_code: str
    error_category: ErrorCategory
    severity: ErrorSeverity
    message: str
    details: Optional[dict]
    timestamp: datetime
    request_id: str
    retry_after: Optional[int]  # seconds
```

### Error Codes

#### Database Errors (DB-xxx)

- `DB-001`: Connection timeout - Failed to acquire connection within 50ms
- `DB-002`: Connection pool exhausted - All connections in use
- `DB-003`: Transaction rollback - Transaction failed and was rolled back
- `DB-004`: Query execution failed - SQL query execution error
- `DB-005`: Constraint violation - Database constraint check failed
- `DB-006`: Deadlock detected - Transaction deadlock, retry recommended

#### Authentication Errors (AUTH-xxx)

- `AUTH-001`: Invalid credentials - Username or password incorrect
- `AUTH-002`: Account locked - Too many failed login attempts
- `AUTH-003`: Session expired - Session token has expired
- `AUTH-004`: Session invalid - Session token not found or corrupted
- `AUTH-005`: Token generation failed - Unable to generate secure token
- `AUTH-006`: Password hash failed - bcrypt hashing error

#### Authorization Errors (AUTHZ-xxx)

- `AUTHZ-001`: Insufficient permissions - User lacks required permissions
- `AUTHZ-002`: Role not found - Specified role does not exist
- `AUTHZ-003`: Permission denied - Explicit permission denial

#### Validation Errors (VAL-xxx)

- `VAL-001`: Required field missing - Required field is null or absent
- `VAL-002`: Invalid format - Field format does not match requirements
- `VAL-003`: Length exceeded - Input exceeds maximum length
- `VAL-004`: Invalid range - Numeric value outside acceptable range
- `VAL-005`: SQL injection detected - Input contains SQL injection patterns
- `VAL-006`: XSS attack detected - Input contains XSS patterns
- `VAL-007`: Invalid file format - Uploaded file format not supported
- `VAL-008`: File size invalid - File size outside acceptable range
- `VAL-009`: Malware detected - File contains malware signatures
- `VAL-010`: Invalid GPS coordinates - Coordinates outside valid range
- `VAL-011`: Foreign key violation - Referenced record does not exist

#### Report Generation Errors (RPT-xxx)

- `RPT-001`: Report generation timeout - Report took longer than 500ms
- `RPT-002`: Template not found - Report template missing
- `RPT-003`: Data unavailable - Required data for report not found
- `RPT-004`: Format conversion failed - Unable to convert to requested format
- `RPT-005`: Report size exceeded - Generated report exceeds 500KB limit

#### System Errors (SYS-xxx)

- `SYS-001`: Internal server error - Unexpected system error
- `SYS-002`: Service unavailable - System component unavailable
- `SYS-003`: Rate limit exceeded - Too many requests from client
- `SYS-004`: Encryption failed - Data encryption error
- `SYS-005`: Decryption failed - Data decryption error

### Error Handling Strategies

#### Retry Logic

```python
from typing import Callable, TypeVar, Optional
import time

T = TypeVar('T')

def retry_with_exponential_backoff(
    func: Callable[[], T],
    max_attempts: int = 3,
    base_delay_ms: int = 100,
    max_delay_ms: int = 5000
) -> T:
    """Retry function with exponential backoff"""
    for attempt in range(max_attempts):
        try:
            return func()
        except Exception as e:
            if attempt == max_attempts - 1:
                raise
            
            delay_ms = min(base_delay_ms * (2 ** attempt), max_delay_ms)
            time.sleep(delay_ms / 1000)
            
            logger.warning(
                f"Attempt {attempt + 1} failed, retrying in {delay_ms}ms",
                extra={'error': str(e)}
            )
```

#### Circuit Breaker

```python
from enum import Enum
from datetime import datetime, timedelta

class CircuitState(Enum):
    CLOSED = "closed"      # Normal operation
    OPEN = "open"          # Failing, reject requests
    HALF_OPEN = "half_open"  # Testing if service recovered

class CircuitBreaker:
    def __init__(
        self,
        failure_threshold: int = 5,
        timeout_seconds: int = 60,
        success_threshold: int = 2
    ):
        self.failure_threshold = failure_threshold
        self.timeout_seconds = timeout_seconds
        self.success_threshold = success_threshold
        self.failure_count = 0
        self.success_count = 0
        self.state = CircuitState.CLOSED
        self.last_failure_time = None
    
    def call(self, func: Callable[[], T]) -> T:
        if self.state == CircuitState.OPEN:
            if self._should_attempt_reset():
                self.state = CircuitState.HALF_OPEN
            else:
                raise ServiceUnavailableError("Circuit breaker is OPEN")
        
        try:
            result = func()
            self._on_success()
            return result
        except Exception as e:
            self._on_failure()
            raise
    
    def _on_success(self):
        self.failure_count = 0
        if self.state == CircuitState.HALF_OPEN:
            self.success_count += 1
            if self.success_count >= self.success_threshold:
                self.state = CircuitState.CLOSED
                self.success_count = 0
    
    def _on_failure(self):
        self.failure_count += 1
        self.last_failure_time = datetime.utcnow()
        if self.failure_count >= self.failure_threshold:
            self.state = CircuitState.OPEN
    
    def _should_attempt_reset(self) -> bool:
        return (
            self.last_failure_time and
            datetime.utcnow() - self.last_failure_time > timedelta(seconds=self.timeout_seconds)
        )
```

#### Graceful Degradation

When non-critical services fail, the system continues operating with reduced functionality:

```python
def get_analysis_report(analysis_id: str) -> Report:
    """Generate analysis report with graceful degradation"""
    try:
        # Try to generate full report with visualizations
        return report_generator.generate_full_report(analysis_id)
    except VisualizationError as e:
        logger.warning(f"Visualization failed, generating text-only report: {e}")
        # Fall back to text-only report
        return report_generator.generate_text_report(analysis_id)
    except DatabaseError as e:
        logger.error(f"Database error, using cached data: {e}")
        # Fall back to cached data if available
        cached_report = cache.get(f"report:{analysis_id}")
        if cached_report:
            return cached_report
        raise
```

### Error Logging

All errors are logged with structured logging for analysis:

```python
import logging
import json

class StructuredLogger:
    def __init__(self, name: str):
        self.logger = logging.getLogger(name)
    
    def log_error(
        self,
        error_code: str,
        message: str,
        severity: ErrorSeverity,
        category: ErrorCategory,
        **kwargs
    ):
        log_entry = {
            'timestamp': datetime.utcnow().isoformat(),
            'error_code': error_code,
            'message': message,
            'severity': severity.value,
            'category': category.value,
            **kwargs
        }
        
        if severity == ErrorSeverity.CRITICAL:
            self.logger.critical(json.dumps(log_entry))
        elif severity == ErrorSeverity.ERROR:
            self.logger.error(json.dumps(log_entry))
        elif severity == ErrorSeverity.WARNING:
            self.logger.warning(json.dumps(log_entry))
        else:
            self.logger.info(json.dumps(log_entry))
```

### User-Facing Error Messages

Error messages are localized and user-friendly:

```python
ERROR_MESSAGES = {
    'en': {
        'AUTH-001': 'Invalid username or password. Please try again.',
        'AUTH-002': 'Your account has been locked due to multiple failed login attempts. Please try again in 30 minutes.',
        'VAL-007': 'Please upload an image in JPEG, PNG, or WebP format.',
        'VAL-008': 'Image size must be between 10KB and 10MB.',
        'RPT-001': 'Report generation is taking longer than expected. Please try again.',
    },
    'hi': {
        'AUTH-001': 'अमान्य उपयोगकर्ता नाम या पासवर्ड। कृपया पुनः प्रयास करें।',
        'AUTH-002': 'कई असफल लॉगिन प्रयासों के कारण आपका खाता लॉक कर दिया गया है। कृपया 30 मिनट में पुनः प्रयास करें।',
        # ... more translations
    }
}

def get_error_message(error_code: str, language: str = 'en') -> str:
    return ERROR_MESSAGES.get(language, ERROR_MESSAGES['en']).get(
        error_code,
        'An unexpected error occurred. Please try again.'
    )
```


## Testing Strategy

### Overview

The Core Module employs a comprehensive testing strategy combining unit tests, property-based tests, integration tests, performance tests, and security tests. This dual approach ensures both specific examples work correctly and universal properties hold across all inputs.

### Testing Approach

**Dual Testing Philosophy**:
- **Unit tests**: Verify specific examples, edge cases, and error conditions
- **Property-based tests**: Verify universal properties across randomized inputs
- Both are complementary and necessary for comprehensive coverage

**Coverage Goals**:
- Minimum 85% code coverage across all components
- 100% coverage of public API methods
- All error paths tested with unit tests
- All correctness properties tested with property-based tests

### Unit Testing

#### Framework and Tools

- **Framework**: pytest 7.x
- **Mocking**: pytest-mock, unittest.mock
- **Coverage**: pytest-cov
- **Fixtures**: pytest fixtures for test data and dependencies

#### Unit Test Structure

```python
import pytest
from unittest.mock import Mock, patch
from core_module.database import DatabaseManager
from core_module.auth import AuthenticationService

class TestDatabaseManager:
    @pytest.fixture
    def db_config(self):
        return DatabaseConfig(
            host='localhost',
            port=5432,
            database='test_db',
            min_connections=10,
            max_connections=50
        )
    
    @pytest.fixture
    def db_manager(self, db_config):
        return DatabaseManager(db_config)
    
    def test_connection_pool_initialization(self, db_manager):
        """Test that connection pool initializes with minimum connections"""
        assert db_manager.pool.size >= 100
        assert db_manager.pool.available_connections >= 100
    
    def test_connection_acquisition_success(self, db_manager):
        """Test successful connection acquisition"""
        conn = db_manager.get_connection(timeout_ms=50)
        assert conn is not None
        assert conn.is_connected()
    
    def test_connection_acquisition_timeout(self, db_manager):
        """Test connection timeout when pool exhausted"""
        # Exhaust the pool
        connections = [db_manager.get_connection() for _ in range(100)]
        
        # Next request should timeout
        with pytest.raises(ConnectionTimeoutError) as exc_info:
            db_manager.get_connection(timeout_ms=50)
        
        assert exc_info.value.error_code == 'DB-001'
    
    def test_transaction_commit_atomicity(self, db_manager):
        """Test that transaction commits all changes atomically"""
        with db_manager.begin_transaction() as txn:
            txn.execute("INSERT INTO users (username) VALUES (?)", {'username': 'test_user'})
            txn.execute("INSERT INTO profiles (user_id) VALUES (?)", {'user_id': 1})
            txn.commit()
        
        # Verify both inserts succeeded
        result = db_manager.execute_query("SELECT COUNT(*) FROM users WHERE username = ?", {'username': 'test_user'})
        assert result.scalar() == 1
    
    def test_transaction_rollback_atomicity(self, db_manager):
        """Test that transaction rollback reverts all changes"""
        initial_count = db_manager.execute_query("SELECT COUNT(*) FROM users").scalar()
        
        try:
            with db_manager.begin_transaction() as txn:
                txn.execute("INSERT INTO users (username) VALUES (?)", {'username': 'test_user'})
                raise Exception("Simulated error")
        except Exception:
            pass
        
        # Verify no changes persisted
        final_count = db_manager.execute_query("SELECT COUNT(*) FROM users").scalar()
        assert final_count == initial_count

class TestAuthenticationService:
    @pytest.fixture
    def auth_service(self, db_manager):
        session_store = RedisSessionStore()
        return AuthenticationService(db_manager, session_store)
    
    def test_valid_authentication_creates_session(self, auth_service):
        """Test that valid credentials create a session"""
        result = auth_service.authenticate('valid_user', 'correct_password')
        
        assert result.success is True
        assert result.session_token is not None
        assert len(result.session_token) == 43  # 32 bytes base64url = 43 chars
        assert result.user_id is not None
    
    def test_invalid_authentication_fails_with_delay(self, auth_service):
        """Test that invalid credentials fail with minimum delay"""
        import time
        start = time.time()
        
        result = auth_service.authenticate('invalid_user', 'wrong_password')
        
        elapsed_ms = (time.time() - start) * 1000
        assert result.success is False
        assert elapsed_ms >= 100  # Minimum 100ms delay
        assert result.error_code == 'AUTH-001'
    
    def test_account_lockout_after_failed_attempts(self, auth_service):
        """Test account lockout after 5 failed attempts"""
        username = 'test_user'
        
        # Attempt 5 failed logins
        for _ in range(5):
            auth_service.authenticate(username, 'wrong_password')
        
        # 6th attempt should return account locked error
        result = auth_service.authenticate(username, 'correct_password')
        assert result.success is False
        assert result.error_code == 'AUTH-002'
```

#### Edge Cases and Error Conditions

Unit tests specifically cover:
- Empty inputs and null values
- Boundary values (min/max lengths, ranges)
- Invalid formats and malformed data
- Network failures and timeouts
- Database connection failures
- Concurrent access scenarios
- Resource exhaustion conditions

### Property-Based Testing

#### Framework and Tools

- **Framework**: Hypothesis 6.x for Python
- **Configuration**: Minimum 100 iterations per property test
- **Strategies**: Custom generators for domain objects

#### Property Test Structure

```python
from hypothesis import given, strategies as st, settings
from hypothesis.stateful import RuleBasedStateMachine, rule, invariant
import pytest

# Custom strategies for domain objects
@st.composite
def valid_usernames(draw):
    """Generate valid usernames (1-100 chars, alphanumeric + underscore/dash)"""
    length = draw(st.integers(min_value=1, max_value=100))
    return draw(st.text(
        alphabet=st.characters(whitelist_categories=('Lu', 'Ll', 'Nd'), whitelist_characters='_-'),
        min_size=length,
        max_size=length
    ))

@st.composite
def valid_passwords(draw):
    """Generate valid passwords meeting requirements"""
    # At least 8 chars, with uppercase, lowercase, digit, special char
    length = draw(st.integers(min_value=8, max_value=128))
    password = []
    password.append(draw(st.characters(whitelist_categories=('Lu',))))  # Uppercase
    password.append(draw(st.characters(whitelist_categories=('Ll',))))  # Lowercase
    password.append(draw(st.characters(whitelist_categories=('Nd',))))  # Digit
    password.append(draw(st.characters(whitelist_characters='!@#$%^&*()')))  # Special
    
    # Fill remaining with any valid chars
    remaining = length - 4
    password.extend(draw(st.lists(
        st.characters(whitelist_categories=('Lu', 'Ll', 'Nd'), whitelist_characters='!@#$%^&*()'),
        min_size=remaining,
        max_size=remaining
    )))
    
    # Shuffle to avoid predictable pattern
    draw(st.randoms()).shuffle(password)
    return ''.join(password)

@st.composite
def gps_coordinates(draw):
    """Generate valid GPS coordinates within India"""
    latitude = draw(st.floats(min_value=8.0, max_value=37.0))
    longitude = draw(st.floats(min_value=68.0, max_value=97.0))
    accuracy = draw(st.floats(min_value=1.0, max_value=100.0))
    return {
        'latitude': latitude,
        'longitude': longitude,
        'accuracy_meters': accuracy,
        'timestamp': datetime.utcnow().isoformat()
    }

# Property tests with tags referencing design properties
@settings(max_examples=100)
@given(data=st.binary(min_size=1, max_size=10000))
def test_encryption_round_trip(data):
    """
    Feature: sugandhsetu-core-module, Property 3: Encryption Round-Trip Preservation
    For any data, encrypting then decrypting should produce equivalent data
    """
    encryption_service = EncryptionService(key=os.urandom(32))
    
    nonce, ciphertext = encryption_service.encrypt(data)
    decrypted = encryption_service.decrypt(nonce, ciphertext)
    
    assert decrypted == data

@settings(max_examples=100)
@given(password=valid_passwords())
def test_password_hash_verification(password):
    """
    Feature: sugandhsetu-core-module, Property 8: Password Hash Verification
    For any password, hashing then verifying should succeed
    """
    password_hash = hash_password(password)
    
    # Verify hash format is bcrypt
    assert password_hash.startswith('$2b$12$')
    
    # Verify password can be verified
    assert verify_password(password, password_hash) is True
    
    # Verify wrong password fails
    assert verify_password(password + 'wrong', password_hash) is False

@settings(max_examples=100)
@given(st.integers(min_value=1, max_value=1000))
def test_session_token_uniqueness(num_tokens):
    """
    Feature: sugandhsetu-core-module, Property 9: Session Token Uniqueness and Entropy
    For any number of generated tokens, all should be unique
    """
    tokens = set()
    for _ in range(num_tokens):
        token = generate_session_token()
        assert len(token) == 43  # 256 bits = 32 bytes = 43 base64url chars
        assert token not in tokens
        tokens.add(token)

@settings(max_examples=100)
@given(coords=gps_coordinates())
def test_gps_validation_accepts_valid_coordinates(coords):
    """
    Feature: sugandhsetu-core-module, Property 44: GPS Coordinate Validation
    For any valid GPS coordinates within India, validation should succeed
    """
    validator = Validator()
    result = validator.validate_gps_coordinates(
        coords['latitude'],
        coords['longitude'],
        coords
    )
    
    assert result.is_valid is True
    assert len(result.errors) == 0

@settings(max_examples=100)
@given(
    text=st.text(min_size=10, max_size=1000),
    rating=st.integers(min_value=1, max_value=5)
)
def test_feedback_sanitization_preserves_text(text, rating):
    """
    Feature: sugandhsetu-core-module, Property 47: Feedback Sanitization
    For any feedback text, sanitization should preserve plain text content
    """
    # Add some HTML tags
    html_text = f"<p>{text}</p><script>alert('xss')</script>"
    
    validator = Validator()
    result = validator.validate_feedback('user123', rating, html_text)
    
    # Sanitized text should contain original text but not HTML/script
    assert text in result.sanitized_data['text']
    assert '<script>' not in result.sanitized_data['text']
    assert '<p>' not in result.sanitized_data['text']

@settings(max_examples=100)
@given(
    report_data=st.fixed_dictionaries({
        'analysis_id': st.uuids(),
        'waste_classification': st.text(min_size=1),
        'fragrance_score': st.floats(min_value=0.0, max_value=10.0),
        'economic_projection': st.floats(min_value=0.0),
        'environmental_impact': st.floats(min_value=0.0)
    })
)
def test_report_generation_round_trip(report_data):
    """
    Feature: sugandhsetu-core-module, Property 54: Report Generation Round-Trip
    For any report data, generating in JSON, parsing, then generating again should produce equivalent content
    """
    report_generator = ReportGenerator(db_manager, template_engine)
    
    # Generate report in JSON format
    report1 = report_generator.generate_analysis_report(
        str(report_data['analysis_id']),
        ReportFormat.JSON
    )
    
    # Parse the JSON
    parsed_data = json.loads(report1.content)
    
    # Generate again from parsed data
    report2 = report_generator.generate_analysis_report(
        str(report_data['analysis_id']),
        ReportFormat.JSON
    )
    
    # Content should be equivalent
    assert json.loads(report1.content) == json.loads(report2.content)
```


#### Stateful Property Testing

For complex stateful systems like session management:

```python
from hypothesis.stateful import RuleBasedStateMachine, rule, invariant, precondition

class SessionManagementStateMachine(RuleBasedStateMachine):
    """
    Feature: sugandhsetu-core-module, Properties 10-14: Session Management
    Stateful testing of session lifecycle
    """
    
    def __init__(self):
        super().__init__()
        self.auth_service = AuthenticationService(db_manager, session_store)
        self.active_sessions = {}
        self.logged_out_sessions = set()
    
    @rule(username=valid_usernames(), password=valid_passwords())
    def login(self, username, password):
        """Create a new session"""
        # Create user if doesn't exist
        create_test_user(username, password)
        
        result = self.auth_service.authenticate(username, password)
        if result.success:
            self.active_sessions[result.session_token] = {
                'username': username,
                'created_at': datetime.utcnow()
            }
    
    @rule(token=st.sampled_from(lambda self: list(self.active_sessions.keys())))
    @precondition(lambda self: len(self.active_sessions) > 0)
    def validate_session(self, token):
        """Validate an active session"""
        session_info = self.auth_service.validate_session(token)
        assert session_info.is_valid is True
        assert session_info.username == self.active_sessions[token]['username']
    
    @rule(token=st.sampled_from(lambda self: list(self.active_sessions.keys())))
    @precondition(lambda self: len(self.active_sessions) > 0)
    def logout(self, token):
        """Logout a session"""
        self.auth_service.logout(token)
        self.logged_out_sessions.add(token)
        del self.active_sessions[token]
    
    @rule(token=st.sampled_from(lambda self: list(self.logged_out_sessions)))
    @precondition(lambda self: len(self.logged_out_sessions) > 0)
    def validate_logged_out_session(self, token):
        """Validate that logged out sessions are invalid"""
        with pytest.raises(SessionInvalidError):
            self.auth_service.validate_session(token)
    
    @invariant()
    def all_active_sessions_are_valid(self):
        """Invariant: All active sessions should be valid"""
        for token in self.active_sessions:
            session_info = self.auth_service.validate_session(token)
            assert session_info.is_valid is True

# Run the state machine
TestSessionManagement = SessionManagementStateMachine.TestCase
```

### Integration Testing

#### Test Scenarios

Integration tests verify component interactions:

```python
class TestDatabaseAuthenticationIntegration:
    """Integration tests for Database Manager and Authentication Service"""
    
    @pytest.fixture(scope='class')
    def test_db(self):
        """Create isolated test database"""
        db = create_test_database()
        yield db
        db.cleanup()
    
    def test_end_to_end_authentication_flow(self, test_db):
        """Test complete authentication flow from login to session validation"""
        db_manager = DatabaseManager(test_db.config)
        session_store = RedisSessionStore()
        auth_service = AuthenticationService(db_manager, session_store)
        
        # Create user
        username = 'integration_test_user'
        password = 'SecurePass123!'
        create_user(db_manager, username, password)
        
        # Authenticate
        auth_result = auth_service.authenticate(username, password)
        assert auth_result.success is True
        
        # Validate session
        session_info = auth_service.validate_session(auth_result.session_token)
        assert session_info.is_valid is True
        assert session_info.username == username
        
        # Logout
        auth_service.logout(auth_result.session_token)
        
        # Verify session is invalid
        with pytest.raises(SessionInvalidError):
            auth_service.validate_session(auth_result.session_token)
    
    def test_concurrent_authentication_requests(self, test_db):
        """Test system handles 1000 concurrent authentication requests"""
        import concurrent.futures
        
        db_manager = DatabaseManager(test_db.config)
        auth_service = AuthenticationService(db_manager, RedisSessionStore())
        
        # Create test users
        users = [(f'user_{i}', f'pass_{i}') for i in range(100)]
        for username, password in users:
            create_user(db_manager, username, password)
        
        # Concurrent authentication
        def authenticate_user(username, password):
            return auth_service.authenticate(username, password)
        
        with concurrent.futures.ThreadPoolExecutor(max_workers=50) as executor:
            futures = []
            for _ in range(10):  # 10 requests per user = 1000 total
                for username, password in users:
                    futures.append(executor.submit(authenticate_user, username, password))
            
            results = [f.result() for f in concurrent.futures.as_completed(futures)]
        
        # Verify all succeeded
        success_count = sum(1 for r in results if r.success)
        assert success_count == 1000

class TestReportGenerationIntegration:
    """Integration tests for Report Generator with real database queries"""
    
    def test_analysis_report_with_real_data(self, test_db):
        """Test report generation with actual database queries"""
        db_manager = DatabaseManager(test_db.config)
        report_generator = ReportGenerator(db_manager, TemplateEngine())
        
        # Insert test analysis data
        analysis_id = insert_test_analysis(db_manager)
        
        # Generate report
        report = report_generator.generate_analysis_report(
            analysis_id,
            ReportFormat.JSON,
            language='en'
        )
        
        # Verify report content
        assert report.size_bytes > 0
        assert report.size_bytes <= 500 * 1024  # Max 500KB
        
        content = json.loads(report.content)
        assert 'waste_classification' in content['analysis']
        assert 'fragrance_score' in content['analysis']
        assert 'economic_projection' in content['analysis']
        assert 'environmental_impact' in content['analysis']
```

### Performance Testing

#### Load Testing

```python
import time
import statistics
from concurrent.futures import ThreadPoolExecutor, as_completed

class PerformanceTest:
    """Performance tests for Core Module"""
    
    def test_authentication_performance_at_scale(self):
        """Test authentication response time with 10,000 concurrent users"""
        auth_service = AuthenticationService(db_manager, session_store)
        
        # Create 10,000 test users
        users = [(f'perf_user_{i}', f'pass_{i}') for i in range(10000)]
        for username, password in users:
            create_user(db_manager, username, password)
        
        response_times = []
        
        def authenticate_and_measure(username, password):
            start = time.time()
            result = auth_service.authenticate(username, password)
            elapsed_ms = (time.time() - start) * 1000
            return elapsed_ms, result.success
        
        # Simulate 10,000 concurrent authentication requests
        with ThreadPoolExecutor(max_workers=100) as executor:
            futures = [
                executor.submit(authenticate_and_measure, username, password)
                for username, password in users
            ]
            
            for future in as_completed(futures):
                elapsed_ms, success = future.result()
                if success:
                    response_times.append(elapsed_ms)
        
        # Verify performance requirements
        p50 = statistics.median(response_times)
        p95 = statistics.quantiles(response_times, n=20)[18]  # 95th percentile
        p99 = statistics.quantiles(response_times, n=100)[98]  # 99th percentile
        
        print(f"Authentication Performance:")
        print(f"  p50: {p50:.2f}ms")
        print(f"  p95: {p95:.2f}ms")
        print(f"  p99: {p99:.2f}ms")
        
        assert p95 < 200, f"95th percentile ({p95:.2f}ms) exceeds 200ms target"
    
    def test_database_query_performance(self):
        """Test database query response time at 95th percentile"""
        db_manager = DatabaseManager(db_config)
        
        # Insert test data
        for i in range(10000):
            insert_test_record(db_manager, i)
        
        query_times = []
        
        for _ in range(1000):
            start = time.time()
            result = db_manager.execute_query(
                "SELECT * FROM test_table WHERE id = ?",
                {'id': random.randint(1, 10000)}
            )
            elapsed_ms = (time.time() - start) * 1000
            query_times.append(elapsed_ms)
        
        p95 = statistics.quantiles(query_times, n=20)[18]
        
        print(f"Database Query Performance (p95): {p95:.2f}ms")
        assert p95 < 50, f"95th percentile ({p95:.2f}ms) exceeds 50ms target"
    
    def test_report_generation_performance(self):
        """Test report generation completes within 500ms"""
        report_generator = ReportGenerator(db_manager, template_engine)
        
        # Insert test analysis data
        analysis_ids = [insert_test_analysis(db_manager) for _ in range(100)]
        
        generation_times = []
        
        for analysis_id in analysis_ids:
            start = time.time()
            report = report_generator.generate_analysis_report(
                analysis_id,
                ReportFormat.PDF,
                language='en'
            )
            elapsed_ms = (time.time() - start) * 1000
            generation_times.append(elapsed_ms)
        
        avg_time = statistics.mean(generation_times)
        max_time = max(generation_times)
        
        print(f"Report Generation Performance:")
        print(f"  Average: {avg_time:.2f}ms")
        print(f"  Maximum: {max_time:.2f}ms")
        
        assert max_time < 500, f"Maximum time ({max_time:.2f}ms) exceeds 500ms target"
```

### Security Testing

#### Vulnerability Testing

```python
class SecurityTest:
    """Security tests for Core Module"""
    
    def test_sql_injection_prevention(self):
        """Test that SQL injection attacks are blocked"""
        validator = Validator()
        
        sql_injection_payloads = [
            "' OR '1'='1",
            "'; DROP TABLE users; --",
            "' UNION SELECT * FROM users --",
            "admin'--",
            "' OR 1=1--",
        ]
        
        for payload in sql_injection_payloads:
            result = validator.validate_user_input(
                {'username': payload},
                ValidationSchema.USERNAME
            )
            assert result.is_valid is False
            assert any(e.error_code == 'VAL-005' for e in result.errors)
    
    def test_xss_attack_prevention(self):
        """Test that XSS attacks are blocked"""
        validator = Validator()
        
        xss_payloads = [
            "<script>alert('xss')</script>",
            "<img src=x onerror=alert('xss')>",
            "javascript:alert('xss')",
            "<iframe src='javascript:alert(\"xss\")'></iframe>",
            "<body onload=alert('xss')>",
        ]
        
        for payload in xss_payloads:
            result = validator.validate_user_input(
                {'comment': payload},
                ValidationSchema.TEXT_FIELD
            )
            assert result.is_valid is False
            assert any(e.error_code == 'VAL-006' for e in result.errors)
    
    def test_session_token_unpredictability(self):
        """Test that session tokens cannot be predicted"""
        tokens = [generate_session_token() for _ in range(1000)]
        
        # Check uniqueness
        assert len(set(tokens)) == 1000
        
        # Check entropy (should have high randomness)
        # Calculate Shannon entropy
        import math
        from collections import Counter
        
        all_chars = ''.join(tokens)
        char_counts = Counter(all_chars)
        total_chars = len(all_chars)
        
        entropy = -sum(
            (count / total_chars) * math.log2(count / total_chars)
            for count in char_counts.values()
        )
        
        # Base64url has 64 possible characters, max entropy is log2(64) = 6
        # We expect entropy close to maximum
        assert entropy > 5.5, f"Token entropy ({entropy:.2f}) is too low"
    
    def test_password_hash_computational_cost(self):
        """Test that password hashing uses sufficient computational cost"""
        password = "TestPassword123!"
        
        start = time.time()
        password_hash = hash_password(password)
        elapsed_ms = (time.time() - start) * 1000
        
        # bcrypt with work factor 12 should take at least 100ms
        assert elapsed_ms >= 100, f"Hashing too fast ({elapsed_ms:.2f}ms), may be vulnerable to brute force"
        
        # Verify hash format
        assert password_hash.startswith('$2b$12$')
    
    def test_rate_limiting_prevents_brute_force(self):
        """Test that rate limiting prevents brute force attacks"""
        auth_service = AuthenticationService(db_manager, session_store)
        rate_limiter = RateLimiter(redis_client)
        
        username = 'target_user'
        create_user(db_manager, username, 'correct_password')
        
        # Attempt 10 failed logins rapidly
        failed_attempts = 0
        for i in range(10):
            if not rate_limiter.check_rate_limit(f"auth:{username}", 5, 900):  # 5 per 15 min
                failed_attempts += 1
            else:
                auth_service.authenticate(username, 'wrong_password')
        
        # Should have been rate limited after 5 attempts
        assert failed_attempts >= 5, "Rate limiting not working"

### Test Execution

#### Continuous Integration

```yaml
# .github/workflows/test.yml
name: Test Suite

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    
    services:
      postgres:
        image: postgres:14
        env:
          POSTGRES_PASSWORD: test
        options: >-
          --health-cmd pg_isready
          --health-interval 10s
          --health-timeout 5s
          --health-retries 5
      
      redis:
        image: redis:7
        options: >-
          --health-cmd "redis-cli ping"
          --health-interval 10s
          --health-timeout 5s
          --health-retries 5
    
    steps:
      - uses: actions/checkout@v3
      
      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.11'
      
      - name: Install dependencies
        run: |
          pip install -r requirements.txt
          pip install -r requirements-dev.txt
      
      - name: Run unit tests
        run: pytest tests/unit -v --cov=core_module --cov-report=xml
      
      - name: Run property-based tests
        run: pytest tests/property -v --hypothesis-show-statistics
      
      - name: Run integration tests
        run: pytest tests/integration -v
      
      - name: Run security tests
        run: pytest tests/security -v
      
      - name: Check coverage
        run: |
          coverage report --fail-under=85
      
      - name: Upload coverage
        uses: codecov/codecov-action@v3
```

#### Test Organization

```
tests/
├── unit/
│   ├── test_database_manager.py
│   ├── test_authentication_service.py
│   ├── test_report_generator.py
│   └── test_validator.py
├── property/
│   ├── test_encryption_properties.py
│   ├── test_validation_properties.py
│   ├── test_session_properties.py
│   └── test_report_properties.py
├── integration/
│   ├── test_auth_integration.py
│   ├── test_report_integration.py
│   └── test_end_to_end.py
├── performance/
│   ├── test_authentication_performance.py
│   ├── test_database_performance.py
│   └── test_report_performance.py
├── security/
│   ├── test_injection_prevention.py
│   ├── test_session_security.py
│   └── test_rate_limiting.py
└── conftest.py  # Shared fixtures
```

### Test Coverage Requirements

- **Overall Coverage**: Minimum 85%
- **Critical Components**: Minimum 95% (Database Manager, Authentication Service, Validator)
- **Public APIs**: 100%
- **Error Paths**: 100%
- **Property Tests**: All 65 correctness properties implemented

### Test Execution Time

- **Unit Tests**: <60 seconds total
- **Property Tests**: <5 minutes total (100 iterations per property)
- **Integration Tests**: <10 minutes total
- **Full Suite**: <20 minutes total

