"""
Pytest configuration and shared fixtures.
"""

import pytest
import redis
import psycopg2
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT
from hypothesis import settings, Verbosity
import os


# Configure Hypothesis settings
settings.register_profile("default", max_examples=100, deadline=5000)
settings.register_profile("ci", max_examples=200, deadline=10000)
settings.register_profile("debug", max_examples=10, verbosity=Verbosity.verbose)

# Load profile from environment or use default
settings.load_profile(os.getenv("HYPOTHESIS_PROFILE", "default"))


@pytest.fixture(scope="session")
def test_db_config():
    """Provide test database configuration for the entire test session."""
    return {
        "host": os.getenv("TEST_DB_HOST", "localhost"),
        "port": int(os.getenv("TEST_DB_PORT", "5432")),
        "database": os.getenv("TEST_DB_NAME", "sugandhsetu_test"),
        "username": os.getenv("TEST_DB_USER", "test_user"),
        "password": os.getenv("TEST_DB_PASSWORD", "test_password"),
        "min_connections": 10,
        "max_connections": 50
    }


@pytest.fixture(scope="session")
def test_redis_config():
    """Provide test Redis configuration for the entire test session."""
    return {
        "host": os.getenv("TEST_REDIS_HOST", "localhost"),
        "port": int(os.getenv("TEST_REDIS_PORT", "6379")),
        "db": int(os.getenv("TEST_REDIS_DB", "1")),  # Use DB 1 for testing
        "password": os.getenv("TEST_REDIS_PASSWORD", ""),
        "decode_responses": True
    }


@pytest.fixture(scope="session")
def isolated_test_database(test_db_config):
    """
    Create an isolated test database for the test session.
    
    This fixture:
    - Creates a fresh test database before tests run
    - Drops the database after all tests complete
    - Ensures test isolation from production data
    """
    # Connect to default postgres database to create test database
    conn = psycopg2.connect(
        host=test_db_config["host"],
        port=test_db_config["port"],
        database="postgres",
        user=test_db_config["username"],
        password=test_db_config["password"]
    )
    conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
    cursor = conn.cursor()
    
    db_name = test_db_config["database"]
    
    # Drop test database if it exists
    try:
        cursor.execute(f"DROP DATABASE IF EXISTS {db_name}")
    except Exception as e:
        print(f"Warning: Could not drop test database: {e}")
    
    # Create fresh test database
    try:
        cursor.execute(f"CREATE DATABASE {db_name}")
    except Exception as e:
        print(f"Warning: Could not create test database: {e}")
    
    cursor.close()
    conn.close()
    
    yield test_db_config
    
    # Cleanup: Drop test database after all tests
    conn = psycopg2.connect(
        host=test_db_config["host"],
        port=test_db_config["port"],
        database="postgres",
        user=test_db_config["username"],
        password=test_db_config["password"]
    )
    conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
    cursor = conn.cursor()
    
    try:
        cursor.execute(f"DROP DATABASE IF EXISTS {db_name}")
    except Exception as e:
        print(f"Warning: Could not drop test database during cleanup: {e}")
    
    cursor.close()
    conn.close()


@pytest.fixture
def db_connection(isolated_test_database):
    """
    Provide a database connection for a single test.
    
    This fixture:
    - Creates a new connection for each test
    - Automatically closes the connection after the test
    - Uses the isolated test database
    """
    conn = psycopg2.connect(
        host=isolated_test_database["host"],
        port=isolated_test_database["port"],
        database=isolated_test_database["database"],
        user=isolated_test_database["username"],
        password=isolated_test_database["password"]
    )
    
    yield conn
    
    conn.close()


@pytest.fixture
def db_config():
    """Provide test database configuration."""
    from core_module.database import DatabaseConfig
    
    return DatabaseConfig(
        host=os.getenv("TEST_DB_HOST", "localhost"),
        port=int(os.getenv("TEST_DB_PORT", "5432")),
        database=os.getenv("TEST_DB_NAME", "sugandhsetu_test"),
        username=os.getenv("TEST_DB_USER", "test_user"),
        password=os.getenv("TEST_DB_PASSWORD", "test_password"),
        min_connections=10,
        max_connections=50
    )


@pytest.fixture
def redis_client(test_redis_config):
    """
    Provide a Redis client for testing.
    
    This fixture:
    - Creates a Redis client connected to test database
    - Flushes the test database before each test
    - Automatically closes the connection after the test
    """
    client = redis.Redis(**test_redis_config)
    
    # Flush test database before each test
    client.flushdb()
    
    yield client
    
    # Cleanup: Flush test database after each test
    client.flushdb()
    client.close()


@pytest.fixture
def test_user():
    """Provide test user data."""
    return {
        "user_id": "test-user-123",
        "username": "testuser",
        "email": "test@example.com",
        "password": "TestPassword123!",
        "roles": ["farmer"]
    }


@pytest.fixture
def test_admin_user():
    """Provide test admin user data."""
    return {
        "user_id": "test-admin-456",
        "username": "testadmin",
        "email": "admin@example.com",
        "password": "AdminPassword123!",
        "roles": ["cooperative_admin"]
    }


@pytest.fixture
def test_stakeholder_user():
    """Provide test stakeholder user data."""
    return {
        "user_id": "test-stakeholder-789",
        "username": "teststakeholder",
        "email": "stakeholder@example.com",
        "password": "StakeholderPassword123!",
        "roles": ["stakeholder"]
    }


@pytest.fixture
def multiple_test_users(test_user, test_admin_user, test_stakeholder_user):
    """Provide multiple test users with different roles."""
    return [test_user, test_admin_user, test_stakeholder_user]


@pytest.fixture
def encryption_key():
    """Provide a test encryption key (256-bit for AES-256)."""
    import os
    return os.urandom(32)  # 256 bits


@pytest.fixture
def test_session_data():
    """Provide test session data."""
    from datetime import datetime, timedelta
    
    return {
        "session_id": "test-session-abc123",
        "user_id": "test-user-123",
        "token": "test-token-xyz789",
        "created_at": datetime.utcnow(),
        "expires_at": datetime.utcnow() + timedelta(hours=24),
        "ip_address": "127.0.0.1",
        "user_agent": "Mozilla/5.0 Test Browser"
    }


@pytest.fixture
def test_analysis_result():
    """Provide test analysis result data."""
    return {
        "analysis_id": "test-analysis-001",
        "user_id": "test-user-123",
        "image_id": "test-image-001",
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
            "estimated_value_inr": 1250.0,
            "market_demand": "high",
            "processing_cost_inr": 300.0,
            "net_value_inr": 950.0
        },
        "environmental_impact": {
            "co2_reduction_kg": 2.5,
            "waste_diverted_kg": 5.0,
            "resource_conservation_score": 7.8
        },
        "gps_coordinates": {
            "latitude": 28.6139,
            "longitude": 77.2090,
            "accuracy_meters": 15
        }
    }


# Commented out due to Hypothesis settings immutability in newer versions
# @pytest.fixture(autouse=True)
# def reset_hypothesis_database():
#     """
#     Reset Hypothesis example database between test runs.
#     
#     This prevents Hypothesis from reusing examples across test runs,
#     ensuring fresh property-based testing each time.
#     """
#     from hypothesis import settings
#     from hypothesis.database import InMemoryExampleDatabase
#     
#     # Use in-memory database for tests to avoid file system pollution
#     settings.default.database = InMemoryExampleDatabase()


# Additional fixtures will be added as components are implemented
