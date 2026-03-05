"""
Simple tests for validation endpoints without database dependencies.

Tests the validator logic directly.
"""

import pytest
from io import BytesIO
from PIL import Image
from datetime import datetime, timedelta, timezone

from core_module.validation.validator import Validator


def create_test_image(format='JPEG', size=(1920, 1080), add_noise=True):
    """Create a test image in memory."""
    img = Image.new('RGB', size, color='red')
    
    # Add some noise to make the image larger (only for smaller images)
    if add_noise and size[0] * size[1] < 2000000:  # Only for images < 2MP
        import random
        pixels = img.load()
        for i in range(size[0]):
            for j in range(size[1]):
                pixels[i, j] = (
                    random.randint(0, 255),
                    random.randint(0, 255),
                    random.randint(0, 255)
                )
    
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
    img_io.name = f'test.{format.lower()}'
    return img_io


class MockFile:
    """Mock file object for testing."""
    def __init__(self, content, filename='test.jpg'):
        self.content = content
        self.filename = filename
        self.position = 0
    
    def read(self):
        return self.content.read()
    
    def seek(self, position):
        self.content.seek(position)


class TestImageValidation:
    """Tests for image validation logic."""
    
    def test_valid_jpeg_image(self):
        """Test validation of valid JPEG image."""
        validator = Validator()
        img_data = create_test_image(format='JPEG', size=(1920, 1080))
        mock_file = MockFile(img_data, 'test.jpg')
        
        result = validator.validate_image_upload(mock_file)
        
        assert result.is_valid is True
        assert result.sanitized_data['format'] == 'image/jpeg'
        assert result.sanitized_data['dimensions']['width'] == 1920
        assert result.sanitized_data['dimensions']['height'] == 1080
        assert result.sanitized_data['sanitized'] is True
    
    def test_valid_png_image(self):
        """Test validation of valid PNG image."""
        validator = Validator()
        img_data = create_test_image(format='PNG', size=(1024, 768))
        mock_file = MockFile(img_data, 'test.png')
        
        result = validator.validate_image_upload(mock_file)
        
        assert result.is_valid is True
        assert result.sanitized_data['format'] == 'image/png'
        assert result.sanitized_data['dimensions']['width'] == 1024
        assert result.sanitized_data['dimensions']['height'] == 768
    
    def test_valid_webp_image(self):
        """Test validation of valid WebP image."""
        validator = Validator()
        img_data = create_test_image(format='WebP', size=(800, 600))
        mock_file = MockFile(img_data, 'test.webp')
        
        result = validator.validate_image_upload(mock_file)
        
        assert result.is_valid is True
        assert result.sanitized_data['format'] == 'image/webp'
    
    def test_image_too_small_dimensions(self):
        """Test validation fails for image with dimensions too small."""
        validator = Validator()
        img_data = create_test_image(format='JPEG', size=(320, 240))
        mock_file = MockFile(img_data, 'test.jpg')
        
        result = validator.validate_image_upload(mock_file)
        
        assert result.is_valid is False
        assert len(result.errors) > 0
        assert any('dimensions' in error.rule for error in result.errors)
        assert any('VAL-009' in error.error_code for error in result.errors)
    
    def test_image_too_large_dimensions(self):
        """Test validation fails for image with dimensions too large."""
        validator = Validator()
        img_data = create_test_image(format='JPEG', size=(5000, 5000), add_noise=False)
        mock_file = MockFile(img_data, 'test.jpg')
        
        result = validator.validate_image_upload(mock_file)
        
        assert result.is_valid is False
        assert any('dimensions' in error.rule for error in result.errors)
        assert any('VAL-009' in error.error_code for error in result.errors)
    
    def test_invalid_file_format(self):
        """Test validation fails for unsupported file format."""
        validator = Validator()
        text_data = BytesIO(b"This is not an image file")
        mock_file = MockFile(text_data, 'test.txt')
        
        result = validator.validate_image_upload(mock_file)
        
        assert result.is_valid is False
        assert any('format' in error.rule for error in result.errors)
        assert any('VAL-007' in error.error_code for error in result.errors)


class TestGPSValidation:
    """Tests for GPS validation logic."""
    
    def test_valid_gps_coordinates_in_india(self):
        """Test validation of valid GPS coordinates within India."""
        validator = Validator()
        
        result = validator.validate_gps_coordinates(
            latitude=28.6139,
            longitude=77.2090,
            metadata={
                'accuracy_meters': 15,
                'timestamp': datetime.now(timezone.utc).isoformat()
            }
        )
        
        assert result.is_valid is True
        assert result.sanitized_data['within_india'] is True
        assert result.sanitized_data['accuracy_acceptable'] is True
    
    def test_valid_gps_without_optional_fields(self):
        """Test validation of GPS coordinates without optional metadata."""
        validator = Validator()
        
        result = validator.validate_gps_coordinates(
            latitude=19.0760,
            longitude=72.8777,
            metadata={}
        )
        
        assert result.is_valid is True
        assert result.sanitized_data['within_india'] is True
    
    def test_invalid_latitude_out_of_range(self):
        """Test validation fails for latitude out of range."""
        validator = Validator()
        
        result = validator.validate_gps_coordinates(
            latitude=95.0,
            longitude=77.2090,
            metadata={}
        )
        
        assert result.is_valid is False
        assert any('latitude' in error.field for error in result.errors)
        assert any('VAL-012' in error.error_code for error in result.errors)
    
    def test_invalid_longitude_out_of_range(self):
        """Test validation fails for longitude out of range."""
        validator = Validator()
        
        result = validator.validate_gps_coordinates(
            latitude=28.6139,
            longitude=200.0,
            metadata={}
        )
        
        assert result.is_valid is False
        assert any('longitude' in error.field for error in result.errors)
        assert any('VAL-012' in error.error_code for error in result.errors)
    
    def test_coordinates_outside_india(self):
        """Test validation fails for coordinates outside India."""
        validator = Validator()
        
        result = validator.validate_gps_coordinates(
            latitude=51.5074,  # London
            longitude=-0.1278,
            metadata={}
        )
        
        assert result.is_valid is False
        assert any('coordinates' in error.field for error in result.errors)
        assert any('india_bounds' in error.rule for error in result.errors)
    
    def test_accuracy_too_low(self):
        """Test validation fails for GPS accuracy exceeding limit."""
        validator = Validator()
        
        result = validator.validate_gps_coordinates(
            latitude=28.6139,
            longitude=77.2090,
            metadata={'accuracy_meters': 150}  # Exceeds 100m limit
        )
        
        assert result.is_valid is False
        assert any('accuracy_meters' in error.field for error in result.errors)
    
    def test_timestamp_too_old(self):
        """Test validation fails for timestamp older than 24 hours."""
        validator = Validator()
        old_timestamp = (datetime.now(timezone.utc) - timedelta(hours=25)).isoformat()
        
        result = validator.validate_gps_coordinates(
            latitude=28.6139,
            longitude=77.2090,
            metadata={'timestamp': old_timestamp}
        )
        
        assert result.is_valid is False
        assert any('timestamp' in error.field for error in result.errors)


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
