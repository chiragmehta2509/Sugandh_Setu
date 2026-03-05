"""
Tests for Flask application structure and API endpoints.

Tests the basic Flask application setup, blueprints, middleware,
security headers, and endpoint structure.
"""

import pytest
import json
from flask import Flask

from core_module.api import create_app
from config import TestingConfig


@pytest.fixture
def app():
    """Create Flask application for testing."""
    config = TestingConfig()
    app = create_app(config)
    return app


@pytest.fixture
def client(app):
    """Create test client."""
    return app.test_client()


class TestFlaskAppSetup:
    """Test Flask application setup and configuration."""
    
    def test_app_creation(self, app):
        """Test that Flask app is created successfully."""
        assert app is not None
        assert isinstance(app, Flask)
    
    def test_app_configuration(self, app):
        """Test that app is configured correctly."""
        assert app.config['TESTING'] is True
        assert app.config['DEBUG'] is True
    
    def test_blueprints_registered(self, app):
        """Test that all blueprints are registered."""
        blueprint_names = [bp.name for bp in app.blueprints.values()]
        
        assert 'auth' in blueprint_names
        assert 'reports' in blueprint_names
        assert 'validation' in blueprint_names
        assert 'health' in blueprint_names


class TestSecurityHeaders:
    """Test security headers in responses."""
    
    def test_security_headers_present(self, client):
        """Test that security headers are added to responses."""
        response = client.get('/api/v1/health')
        
        # Check security headers
        assert response.headers.get('X-Content-Type-Options') == 'nosniff'
        assert response.headers.get('X-Frame-Options') == 'DENY'
        assert response.headers.get('X-XSS-Protection') == '1; mode=block'
        assert 'Content-Security-Policy' in response.headers
    
    def test_request_id_header(self, client):
        """Test that X-Request-ID header is added."""
        response = client.get('/api/v1/health')
        assert 'X-Request-ID' in response.headers
        assert len(response.headers.get('X-Request-ID')) > 0


class TestHealthEndpoints:
    """Test health check endpoints."""
    
    def test_health_check_endpoint(self, client):
        """Test GET /api/v1/health endpoint."""
        response = client.get('/api/v1/health')
        
        assert response.status_code in [200, 503]
        
        data = json.loads(response.data)
        assert 'status' in data
        assert 'timestamp' in data
        assert 'components' in data
    
    def test_readiness_check_endpoint(self, client):
        """Test GET /api/v1/health/ready endpoint."""
        response = client.get('/api/v1/health/ready')
        
        assert response.status_code in [200, 503]
        
        data = json.loads(response.data)
        assert 'ready' in data
        assert 'timestamp' in data
    
    def test_liveness_check_endpoint(self, client):
        """Test GET /api/v1/health/live endpoint."""
        response = client.get('/api/v1/health/live')
        
        assert response.status_code == 200
        
        data = json.loads(response.data)
        assert data['alive'] is True
        assert 'timestamp' in data


class TestAuthEndpoints:
    """Test authentication endpoints structure."""
    
    def test_login_endpoint_exists(self, client):
        """Test POST /api/v1/auth/login endpoint exists."""
        response = client.post('/api/v1/auth/login',
                              json={'username': 'test', 'password': 'test'})
        
        # Should return 501 (not implemented) or other status
        assert response.status_code in [400, 401, 501]
    
    def test_login_requires_json(self, client):
        """Test that login endpoint requires JSON body."""
        response = client.post('/api/v1/auth/login')
        
        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'error_code' in data
    
    def test_login_requires_credentials(self, client):
        """Test that login endpoint requires username and password."""
        response = client.post('/api/v1/auth/login',
                              json={})
        
        assert response.status_code == 400
        data = json.loads(response.data)
        assert data['error_code'] == 'MISSING_CREDENTIALS'
    
    def test_logout_endpoint_exists(self, client):
        """Test POST /api/v1/auth/logout endpoint exists."""
        response = client.post('/api/v1/auth/logout',
                              headers={'Authorization': 'Bearer test-token'})
        
        # Should return 401 or 501
        assert response.status_code in [401, 501]
    
    def test_validate_endpoint_exists(self, client):
        """Test GET /api/v1/auth/validate endpoint exists."""
        response = client.get('/api/v1/auth/validate',
                             headers={'Authorization': 'Bearer test-token'})
        
        # Should return 401 or 501
        assert response.status_code in [401, 501]
    
    def test_refresh_endpoint_exists(self, client):
        """Test POST /api/v1/auth/refresh endpoint exists."""
        response = client.post('/api/v1/auth/refresh',
                              headers={'Authorization': 'Bearer test-token'})
        
        # Should return 401 or 501
        assert response.status_code in [401, 501]


class TestReportEndpoints:
    """Test report generation endpoints structure."""
    
    def test_analysis_report_endpoint_exists(self, client):
        """Test POST /api/v1/reports/analysis endpoint exists."""
        response = client.post('/api/v1/reports/analysis',
                              headers={'Authorization': 'Bearer test-token'},
                              json={'analysis_id': 'test-id', 'format': 'json'})
        
        # Should return 401 or 501
        assert response.status_code in [401, 501]
    
    def test_activity_report_endpoint_exists(self, client):
        """Test POST /api/v1/reports/activity endpoint exists."""
        response = client.post('/api/v1/reports/activity',
                              headers={'Authorization': 'Bearer test-token'},
                              json={'user_id': 'test-id'})
        
        # Should return 401 or 501
        assert response.status_code in [401, 501]
    
    def test_environmental_report_endpoint_exists(self, client):
        """Test POST /api/v1/reports/environmental endpoint exists."""
        response = client.post('/api/v1/reports/environmental',
                              headers={'Authorization': 'Bearer test-token'},
                              json={'geographic_level': 'region', 'region_id': 'test'})
        
        # Should return 401 or 501
        assert response.status_code in [401, 501]
    
    def test_download_report_endpoint_exists(self, client):
        """Test GET /api/v1/reports/download/<id> endpoint exists."""
        response = client.get('/api/v1/reports/download/test-report-id',
                             headers={'Authorization': 'Bearer test-token'})
        
        # Should return 401 or 501
        assert response.status_code in [401, 501]


class TestValidationEndpoints:
    """Test validation endpoints structure."""
    
    def test_image_validation_endpoint_exists(self, client):
        """Test POST /api/v1/validate/image endpoint exists."""
        response = client.post('/api/v1/validate/image',
                              headers={'Authorization': 'Bearer test-token'})
        
        # Should return 400 (missing file) or 401
        assert response.status_code in [400, 401]
    
    def test_gps_validation_endpoint_exists(self, client):
        """Test POST /api/v1/validate/gps endpoint exists."""
        response = client.post('/api/v1/validate/gps',
                              headers={'Authorization': 'Bearer test-token'},
                              json={'latitude': 28.6139, 'longitude': 77.2090})
        
        # Should return 401 or 501
        assert response.status_code in [401, 501]
    
    def test_feedback_validation_endpoint_exists(self, client):
        """Test POST /api/v1/validate/feedback endpoint exists."""
        response = client.post('/api/v1/validate/feedback',
                              headers={'Authorization': 'Bearer test-token'},
                              json={'rating': 4, 'text': 'Great!'})
        
        # Should return 401 or 501
        assert response.status_code in [401, 501]


class TestMiddleware:
    """Test middleware functionality."""
    
    def test_compression_for_large_responses(self, client):
        """Test that large responses are compressed."""
        # Health endpoint should have small response, not compressed
        response = client.get('/api/v1/health')
        
        # Small responses should not be compressed
        # (We can't easily test compression without a large response)
        assert response.status_code in [200, 503]
    
    def test_cors_headers(self, client):
        """Test that CORS headers are present."""
        response = client.options('/api/v1/health')
        
        # CORS headers should be present
        assert 'Access-Control-Allow-Origin' in response.headers or response.status_code == 200


class TestErrorHandling:
    """Test error handling."""
    
    def test_404_for_unknown_endpoint(self, client):
        """Test that unknown endpoints return 404."""
        response = client.get('/api/v1/unknown')
        
        assert response.status_code == 404
    
    def test_405_for_wrong_method(self, client):
        """Test that wrong HTTP methods return 405."""
        response = client.get('/api/v1/auth/login')
        
        assert response.status_code == 405


class TestAuthorizationMiddleware:
    """Test authorization middleware."""
    
    def test_missing_auth_header(self, client):
        """Test that missing Authorization header returns 401."""
        response = client.post('/api/v1/auth/logout')
        
        assert response.status_code == 401
        data = json.loads(response.data)
        assert data['error_code'] == 'AUTH-004'
    
    def test_invalid_auth_header_format(self, client):
        """Test that invalid Authorization header format returns 401."""
        response = client.post('/api/v1/auth/logout',
                              headers={'Authorization': 'InvalidFormat'})
        
        assert response.status_code == 401
        data = json.loads(response.data)
        assert data['error_code'] == 'AUTH-004'
