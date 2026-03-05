"""
Unit tests for validation framework and error types.

Tests the basic structure of ValidationResult, ValidationError, ValidationSchema,
and the Validator class initialization.
"""

import pytest
from core_module.validation import (
    Validator,
    ValidationResult,
    ValidationError,
    ValidationSchema,
    VALIDATION_RULES,
    IMAGE_VALIDATION,
    GPS_VALIDATION,
    SQL_INJECTION_PATTERNS,
    XSS_PATTERNS
)


class TestValidationError:
    """Test ValidationError dataclass."""
    
    def test_validation_error_creation(self):
        """Test creating a ValidationError instance."""
        error = ValidationError(
            field="username",
            rule="max_length",
            message="Username exceeds maximum length",
            error_code="VAL-001"
        )
        
        assert error.field == "username"
        assert error.rule == "max_length"
        assert error.message == "Username exceeds maximum length"
        assert error.error_code == "VAL-001"


class TestValidationResult:
    """Test ValidationResult dataclass."""
    
    def test_validation_result_valid(self):
        """Test creating a valid ValidationResult."""
        result = ValidationResult(is_valid=True)
        
        assert result.is_valid is True
        assert result.errors == []
        assert result.sanitized_data is None
    
    def test_validation_result_invalid(self):
        """Test creating an invalid ValidationResult with errors."""
        error = ValidationError(
            field="email",
            rule="pattern",
            message="Invalid email format",
            error_code="VAL-002"
        )
        result = ValidationResult(
            is_valid=False,
            errors=[error]
        )
        
        assert result.is_valid is False
        assert len(result.errors) == 1
        assert result.errors[0].field == "email"
    
    def test_validation_result_with_sanitized_data(self):
        """Test ValidationResult with sanitized data."""
        result = ValidationResult(
            is_valid=True,
            sanitized_data={"username": "test_user"}
        )
        
        assert result.is_valid is True
        assert result.sanitized_data == {"username": "test_user"}


class TestValidationSchema:
    """Test ValidationSchema enum."""
    
    def test_validation_schema_values(self):
        """Test that all expected schemas are defined."""
        assert ValidationSchema.USERNAME.value == "username"
        assert ValidationSchema.EMAIL.value == "email"
        assert ValidationSchema.TEXT_FIELD.value == "text_field"
        assert ValidationSchema.DESCRIPTION.value == "description"
        assert ValidationSchema.RATING.value == "rating"
        assert ValidationSchema.PASSWORD.value == "password"
        assert ValidationSchema.GPS_COORDINATES.value == "gps_coordinates"
        assert ValidationSchema.IMAGE_UPLOAD.value == "image_upload"
        assert ValidationSchema.FEEDBACK.value == "feedback"


class TestValidationRules:
    """Test VALIDATION_RULES dictionary."""
    
    def test_username_rules(self):
        """Test username validation rules."""
        rules = VALIDATION_RULES['username']
        assert rules['max_length'] == 100
        assert rules['required'] is True
        assert 'pattern' in rules
        assert 'error_code_prefix' in rules
    
    def test_email_rules(self):
        """Test email validation rules."""
        rules = VALIDATION_RULES['email']
        assert rules['max_length'] == 255
        assert rules['required'] is True
        assert 'pattern' in rules
    
    def test_text_field_rules(self):
        """Test text field validation rules."""
        rules = VALIDATION_RULES['text_field']
        assert rules['max_length'] == 255
        assert rules['min_length'] == 1
        assert rules['required'] is False
    
    def test_description_rules(self):
        """Test description validation rules."""
        rules = VALIDATION_RULES['description']
        assert rules['max_length'] == 1000
        assert rules['min_length'] == 10
        assert rules['required'] is False
    
    def test_rating_rules(self):
        """Test rating validation rules."""
        rules = VALIDATION_RULES['rating']
        assert rules['type'] == 'integer'
        assert rules['min'] == 1
        assert rules['max'] == 5
        assert rules['required'] is True


class TestImageValidation:
    """Test IMAGE_VALIDATION configuration."""
    
    def test_image_validation_config(self):
        """Test image validation configuration values."""
        assert 'image/jpeg' in IMAGE_VALIDATION['allowed_formats']
        assert 'image/png' in IMAGE_VALIDATION['allowed_formats']
        assert 'image/webp' in IMAGE_VALIDATION['allowed_formats']
        assert IMAGE_VALIDATION['min_size_bytes'] == 10 * 1024
        assert IMAGE_VALIDATION['max_size_bytes'] == 10 * 1024 * 1024
        assert IMAGE_VALIDATION['min_dimensions'] == (640, 480)
        assert IMAGE_VALIDATION['max_dimensions'] == (4096, 4096)
    
    def test_image_error_codes(self):
        """Test image validation error codes."""
        error_codes = IMAGE_VALIDATION['error_codes']
        assert error_codes['format'] == 'VAL-007'
        assert error_codes['size'] == 'VAL-008'
        assert error_codes['dimensions'] == 'VAL-009'


class TestGPSValidation:
    """Test GPS_VALIDATION configuration."""
    
    def test_gps_validation_config(self):
        """Test GPS validation configuration values."""
        assert GPS_VALIDATION['latitude_range'] == (-90, 90)
        assert GPS_VALIDATION['longitude_range'] == (-180, 180)
        assert GPS_VALIDATION['max_accuracy_meters'] == 100
        assert GPS_VALIDATION['max_timestamp_age_hours'] == 24
    
    def test_india_bounds(self):
        """Test India geographic boundaries."""
        bounds = GPS_VALIDATION['india_bounds']
        assert bounds['lat_min'] == 8.0
        assert bounds['lat_max'] == 37.0
        assert bounds['lon_min'] == 68.0
        assert bounds['lon_max'] == 97.0


class TestSecurityPatterns:
    """Test security validation patterns."""
    
    def test_sql_injection_patterns_exist(self):
        """Test that SQL injection patterns are defined."""
        assert len(SQL_INJECTION_PATTERNS) > 0
        assert any('UNION' in pattern for pattern in SQL_INJECTION_PATTERNS)
        assert any('DROP' in pattern for pattern in SQL_INJECTION_PATTERNS)
    
    def test_xss_patterns_exist(self):
        """Test that XSS patterns are defined."""
        assert len(XSS_PATTERNS) > 0
        assert any('script' in pattern for pattern in XSS_PATTERNS)
        assert any('javascript' in pattern for pattern in XSS_PATTERNS)


class TestValidator:
    """Test Validator class."""
    
    def test_validator_initialization(self):
        """Test Validator class initialization."""
        validator = Validator()
        
        assert validator.validation_rules == VALIDATION_RULES
        assert validator.image_validation == IMAGE_VALIDATION
        assert validator.gps_validation == GPS_VALIDATION
        assert validator.sql_injection_patterns == SQL_INJECTION_PATTERNS
        assert validator.xss_patterns == XSS_PATTERNS
    
    def test_validator_has_required_methods(self):
        """Test that Validator has all required methods."""
        validator = Validator()
        
        assert hasattr(validator, 'validate_user_input')
        assert hasattr(validator, 'validate_image_upload')
        assert hasattr(validator, 'validate_gps_coordinates')
        assert hasattr(validator, 'validate_feedback')
        assert hasattr(validator, 'validate_data_integrity')
        assert hasattr(validator, 'sanitize_input')
        
        # Verify methods are callable
        assert callable(validator.validate_user_input)
        assert callable(validator.validate_image_upload)
        assert callable(validator.validate_gps_coordinates)
        assert callable(validator.validate_feedback)
        assert callable(validator.validate_data_integrity)
        assert callable(validator.sanitize_input)



if __name__ == "__main__":
    pytest.main([__file__, "-v"])
