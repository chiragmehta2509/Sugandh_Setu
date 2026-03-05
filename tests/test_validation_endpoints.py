"""
Tests for validation API endpoints.

Tests image validation, GPS validation, and error handling.
"""

import pytest
import json
from io import BytesIO
from PIL import Image
from datetime import datetime, timedelta, timezone

from core_module.api import create_app
from core_module.auth.service import AuthenticationService
from core_module.database.manager import DatabaseManager
from config import Config


@pytest.fixture
def app():
    """Create Flask app for testing."""
    config = Config()
    config.TESTING = True
    app = create_app(config)
    return app


@pytest.fixture
def client(app):
    """Create test client."""
    return app.test_client()


@pytest.fixture
def auth_token(app):
    """Create authentication token for testing."""
    # Create a test user and get token
    db_manager = DatabaseManager(app.config)
    auth_service = AuthenticationService(db_manager)
    
    # Create test user
    username = f"test_user_{datetime.now().timestamp()}"
    email = f"{username}@example.com"
    password = "TestPassword123!"
    
    try:
        user_id = auth_service.register_user(username, email, password, "farmer")
        result = auth_service.authenticate(username, password)
        return result['access_token']
    except Exception:
        # User might already exist, try to authenticate
        result = auth_service.authenticate(username, password)
        return result['access_token']


def create_test_image(format='JPEG', size=(1920, 1080), file_size_kb=None):
    """
    Create a test image in memory.
    
    Args:
        format: Image format (JPEG, PNG, WebP)
        size: Image dimensions (width, height)
        file_size_kb: Target file size in KB (approximate)
    
    Returns:
        BytesIO object containing image data
    """
    img = Image.new('RGB', size, color='red')
    img_io = BytesIO()
    
    if format == 'JPEG':
        img.save(img_io, format='JPEG', quality=85)
    elif format == 'PNG':
        img.save(img_io, format='PNG')
    elif format == 'WebP':
        img.save(img_io, format='WebP', quality=85)
    else:
        img.save(img_io, format=format)
    
    img_io.seek(0)
    return img_io


class TestImageValidationEndpoint:
    """Tests for POST /api/v1/validate/image endpoint."""
    
    def test_valid_jpeg_image(self, client, auth_token):
        """Test validation of valid JPEG image."""
        img_data = create_test_image(format='JPEG', size=(1920, 1080))
        
        response = client.post(
            '/api/v1/validate/image',
            data={'file': (img_data, 'test.jpg')},
            headers={'Authorization': f'Bearer {auth_token}'},
            content_type='multipart/form-data'
        )
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['valid'] is True
        assert data['format'] == 'image/jpeg'
        assert data['dimensions']['width'] == 1920
        assert data['dimensions']['height'] == 1080
        assert data['sanitized'] is True
        assert 'file_size_bytes' in data
    
    def test_valid_png_image(self, client, auth_token):
        """Test validation of valid PNG image."""
        img_data = create_test_image(format='PNG', size=(1024, 768))
        
        response = client.post(
            '/api/v1/validate/image',
            data={'file': (img_data, 'test.png')},
            headers={'Authorization': f'Bearer {auth_token}'},
            content_type='multipart/form-data'
        )
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['valid'] is True
        assert data['format'] == 'image/png'
        assert data['dimensions']['width'] == 1024
        assert data['dimensions']['height'] == 768
    
    def test_valid_webp_image(self, client, auth_token):
        """Test validation of valid WebP image."""
        img_data = create_test_image(format='WebP', size=(800, 600))
        
        response = client.post(
            '/api/v1/validate/image',
            data={'file': (img_data, 'test.webp')},
            headers={'Authorization': f'Bearer {auth_token}'},
            content_type='multipart/form-data'
        )
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['valid'] is True
        assert data['format'] == 'image/webp'
    
    def test_image_too_small_dimensions(self, client, auth_token):
        """Test validation fails for image with dimensions too small."""
        img_data = create_test_image(format='JPEG', size=(320, 240))
        
        response = client.post(
            '/api/v1/validate/image',
            data={'file': (img_data, 'test.jpg')},
            headers={'Authorization': f'Bearer {auth_token}'},
            content_type='multipart/form-data'
        )
        
        assert response.status_code == 400
        data = json.loads(response.data)
        assert data['valid'] is False
        assert len(data['errors']) > 0
        assert any('dimensions' in error['rule'] for error in data['errors'])
        assert any('VAL-009' in error['error_code'] for error in data['errors'])
    
    def test_image_too_large_dimensions(self, client, auth_token):
        """Test validation fails for image with dimensions too large."""
        img_data = create_test_image(format='JPEG', size=(5000, 5000))
        
        response = client.post(
            '/api/v1/validate/image',
            data={'file': (img_data, 'test.jpg')},
            headers={'Authorization': f'Bearer {auth_token}'},
            content_type='multipart/form-data'
        )
        
        assert response.status_code == 400
        data = json.loads(response.data)
        assert data['valid'] is False
        assert any('dimensions' in error['rule'] for error in data['errors'])
        assert any('VAL-009' in error['error_code'] for error in data['errors'])
    
    def test_invalid_file_format(self, client, auth_token):
        """Test validation fails for unsupported file format."""
        # Create a text file instead of an image
        text_data = BytesIO(b"This is not an image file")
        
        response = client.post(
            '/api/v1/validate/image',
            data={'file': (text_data, 'test.txt')},
            headers={'Authorization': f'Bearer {auth_token}'},
            content_type='multipart/form-data'
        )
        
        assert response.status_code == 400
        data = json.loads(response.data)
        assert data['valid'] is False
        assert any('format' in error['rule'] for error in data['errors'])
        assert any('VAL-007' in error['error_code'] for error in data['errors'])
    
    def test_missing_file(self, client, auth_token):
        """Test validation fails when no file is provided."""
        response = client.post(
            '/api/v1/validate/image',
            data={},
            headers={'Authorization': f'Bearer {auth_token}'},
            content_type='multipart/form-data'
        )
        
        assert response.status_code == 400
        data = json.loads(response.data)
        assert data['valid'] is False
        assert data['errors'][0]['error_code'] == 'MISSING_FILE'
    
    def test_empty_filename(self, client, auth_token):
        """Test validation fails when filename is empty."""
        response = client.post(
            '/api/v1/validate/image',
            data={'file': (BytesIO(b''), '')},
            headers={'Authorization': f'Bearer {auth_token}'},
            content_type='multipart/form-data'
        )
        
        assert response.status_code == 400
        data = json.loads(response.data)
        assert data['valid'] is False
        assert data['errors'][0]['error_code'] == 'EMPTY_FILENAME'
    
    def test_unauthorized_access(self, client):
        """Test endpoint requires authentication."""
        img_data = create_test_image(format='JPEG', size=(1920, 1080))
        
        response = client.post(
            '/api/v1/validate/image',
            data={'file': (img_data, 'test.jpg')},
            content_type='multipart/form-data'
        )
        
        assert response.status_code == 401


class TestGPSValidationEndpoint:
    """Tests for POST /api/v1/validate/gps endpoint."""
    
    def test_valid_gps_coordinates_in_india(self, client, auth_token):
        """Test validation of valid GPS coordinates within India."""
        gps_data = {
            'latitude': 28.6139,
            'longitude': 77.2090,
            'accuracy_meters': 15,
            'timestamp': datetime.now(timezone.utc).isoformat()
        }
        
        response = client.post(
            '/api/v1/validate/gps',
            data=json.dumps(gps_data),
            headers={
                'Authorization': f'Bearer {auth_token}',
                'Content-Type': 'application/json'
            }
        )
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['valid'] is True
        assert data['within_india'] is True
        assert data['accuracy_acceptable'] is True
    
    def test_valid_gps_without_optional_fields(self, client, auth_token):
        """Test validation of GPS coordinates without optional metadata."""
        gps_data = {
            'latitude': 19.0760,
            'longitude': 72.8777
        }
        
        response = client.post(
            '/api/v1/validate/gps',
            data=json.dumps(gps_data),
            headers={
                'Authorization': f'Bearer {auth_token}',
                'Content-Type': 'application/json'
            }
        )
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['valid'] is True
        assert data['within_india'] is True
    
    def test_invalid_latitude_out_of_range(self, client, auth_token):
        """Test validation fails for latitude out of range."""
        gps_data = {
            'latitude': 95.0,
            'longitude': 77.2090
        }
        
        response = client.post(
            '/api/v1/validate/gps',
            data=json.dumps(gps_data),
            headers={
                'Authorization': f'Bearer {auth_token}',
                'Content-Type': 'application/json'
            }
        )
        
        assert response.status_code == 400
        data = json.loads(response.data)
        assert data['valid'] is False
        assert any('latitude' in error['field'] for error in data['errors'])
        assert any('VAL-012' in error['error_code'] for error in data['errors'])
    
    def test_invalid_longitude_out_of_range(self, client, auth_token):
        """Test validation fails for longitude out of range."""
        gps_data = {
            'latitude': 28.6139,
            'longitude': 200.0
        }
        
        response = client.post(
            '/api/v1/validate/gps',
            data=json.dumps(gps_data),
            headers={
                'Authorization': f'Bearer {auth_token}',
                'Content-Type': 'application/json'
            }
        )
        
        assert response.status_code == 400
        data = json.loads(response.data)
        assert data['valid'] is False
        assert any('longitude' in error['field'] for error in data['errors'])
        assert any('VAL-012' in error['error_code'] for error in data['errors'])
    
    def test_coordinates_outside_india(self, client, auth_token):
        """Test validation fails for coordinates outside India."""
        gps_data = {
            'latitude': 51.5074,  # London
            'longitude': -0.1278
        }
        
        response = client.post(
            '/api/v1/validate/gps',
            data=json.dumps(gps_data),
            headers={
                'Authorization': f'Bearer {auth_token}',
                'Content-Type': 'application/json'
            }
        )
        
        assert response.status_code == 400
        data = json.loads(response.data)
        assert data['valid'] is False
        assert any('coordinates' in error['field'] for error in data['errors'])
        assert any('india_bounds' in error['rule'] for error in data['errors'])
    
    def test_accuracy_too_low(self, client, auth_token):
        """Test validation fails for GPS accuracy exceeding limit."""
        gps_data = {
            'latitude': 28.6139,
            'longitude': 77.2090,
            'accuracy_meters': 150  # Exceeds 100m limit
        }
        
        response = client.post(
            '/api/v1/validate/gps',
            data=json.dumps(gps_data),
            headers={
                'Authorization': f'Bearer {auth_token}',
                'Content-Type': 'application/json'
            }
        )
        
        assert response.status_code == 400
        data = json.loads(response.data)
        assert data['valid'] is False
        assert any('accuracy_meters' in error['field'] for error in data['errors'])
    
    def test_timestamp_too_old(self, client, auth_token):
        """Test validation fails for timestamp older than 24 hours."""
        old_timestamp = (datetime.now(timezone.utc) - timedelta(hours=25)).isoformat()
        gps_data = {
            'latitude': 28.6139,
            'longitude': 77.2090,
            'timestamp': old_timestamp
        }
        
        response = client.post(
            '/api/v1/validate/gps',
            data=json.dumps(gps_data),
            headers={
                'Authorization': f'Bearer {auth_token}',
                'Content-Type': 'application/json'
            }
        )
        
        assert response.status_code == 400
        data = json.loads(response.data)
        assert data['valid'] is False
        assert any('timestamp' in error['field'] for error in data['errors'])
    
    def test_missing_coordinates(self, client, auth_token):
        """Test validation fails when coordinates are missing."""
        gps_data = {}
        
        response = client.post(
            '/api/v1/validate/gps',
            data=json.dumps(gps_data),
            headers={
                'Authorization': f'Bearer {auth_token}',
                'Content-Type': 'application/json'
            }
        )
        
        assert response.status_code == 400
        data = json.loads(response.data)
        assert data['valid'] is False
        assert data['errors'][0]['error_code'] == 'MISSING_COORDINATES'
    
    def test_invalid_json_body(self, client, auth_token):
        """Test validation fails for invalid JSON."""
        response = client.post(
            '/api/v1/validate/gps',
            data='invalid json',
            headers={
                'Authorization': f'Bearer {auth_token}',
                'Content-Type': 'application/json'
            }
        )
        
        assert response.status_code == 400
        data = json.loads(response.data)
        assert data['valid'] is False
        assert data['error_code'] == 'INVALID_REQUEST'
    
    def test_unauthorized_access(self, client):
        """Test endpoint requires authentication."""
        gps_data = {
            'latitude': 28.6139,
            'longitude': 77.2090
        }
        
        response = client.post(
            '/api/v1/validate/gps',
            data=json.dumps(gps_data),
            headers={'Content-Type': 'application/json'}
        )
        
        assert response.status_code == 401


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
