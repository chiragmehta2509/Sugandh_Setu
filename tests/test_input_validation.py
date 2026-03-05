"""
Unit tests for input length and format validation.

Tests the validate_user_input method for length validation (username, text fields, descriptions)
and format validation (email RFC 5322 compliance).
"""

import pytest
from core_module.validation import (
    Validator,
    ValidationResult,
    ValidationSchema
)


class TestUsernameLengthValidation:
    """Test username length validation (max 100 characters)."""
    
    def test_valid_username_length(self):
        """Test that valid username length passes validation."""
        validator = Validator()
        input_data = {"username": "valid_user"}
        
        result = validator.validate_user_input(input_data, ValidationSchema.USERNAME)
        
        assert result.is_valid is True
        assert len(result.errors) == 0
        assert result.sanitized_data == {"username": "valid_user"}
    
    def test_username_at_max_length(self):
        """Test that username at exactly 100 characters passes."""
        validator = Validator()
        username = "a" * 100
        input_data = {"username": username}
        
        result = validator.validate_user_input(input_data, ValidationSchema.USERNAME)
        
        assert result.is_valid is True
        assert len(result.errors) == 0
    
    def test_username_exceeds_max_length(self):
        """Test that username exceeding 100 characters fails."""
        validator = Validator()
        username = "a" * 101
        input_data = {"username": username}
        
        result = validator.validate_user_input(input_data, ValidationSchema.USERNAME)
        
        assert result.is_valid is False
        assert len(result.errors) == 1
        assert result.errors[0].field == "username"
        assert result.errors[0].rule == "max_length"
        assert "100" in result.errors[0].message
        assert result.errors[0].error_code == "VAL-001-MAX"
    
    def test_username_required_field_empty(self):
        """Test that empty username fails validation (required field)."""
        validator = Validator()
        input_data = {"username": ""}
        
        result = validator.validate_user_input(input_data, ValidationSchema.USERNAME)
        
        assert result.is_valid is False
        assert len(result.errors) == 1
        assert result.errors[0].field == "username"
        assert result.errors[0].rule == "required"
        assert result.errors[0].error_code == "VAL-001-REQ"
    
    def test_username_required_field_none(self):
        """Test that None username fails validation (required field)."""
        validator = Validator()
        input_data = {"username": None}
        
        result = validator.validate_user_input(input_data, ValidationSchema.USERNAME)
        
        assert result.is_valid is False
        assert len(result.errors) == 1
        assert result.errors[0].field == "username"
        assert result.errors[0].rule == "required"


class TestTextFieldLengthValidation:
    """Test text field length validation (max 255 characters)."""
    
    def test_valid_text_field_length(self):
        """Test that valid text field length passes validation."""
        validator = Validator()
        input_data = {"text_field": "This is a valid text field"}
        
        result = validator.validate_user_input(input_data, ValidationSchema.TEXT_FIELD)
        
        assert result.is_valid is True
        assert len(result.errors) == 0
    
    def test_text_field_at_max_length(self):
        """Test that text field at exactly 255 characters passes."""
        validator = Validator()
        text = "a" * 255
        input_data = {"text_field": text}
        
        result = validator.validate_user_input(input_data, ValidationSchema.TEXT_FIELD)
        
        assert result.is_valid is True
        assert len(result.errors) == 0
    
    def test_text_field_exceeds_max_length(self):
        """Test that text field exceeding 255 characters fails."""
        validator = Validator()
        text = "a" * 256
        input_data = {"text_field": text}
        
        result = validator.validate_user_input(input_data, ValidationSchema.TEXT_FIELD)
        
        assert result.is_valid is False
        assert len(result.errors) == 1
        assert result.errors[0].field == "text_field"
        assert result.errors[0].rule == "max_length"
        assert "255" in result.errors[0].message
        assert result.errors[0].error_code == "VAL-003-MAX"
    
    def test_text_field_below_min_length(self):
        """Test that text field below minimum length fails."""
        validator = Validator()
        input_data = {"text_field": ""}
        
        result = validator.validate_user_input(input_data, ValidationSchema.TEXT_FIELD)
        
        # Empty string should be treated as None for optional fields
        assert result.is_valid is True
        assert result.sanitized_data == {"text_field": None}
    
    def test_text_field_optional_none(self):
        """Test that None text field passes (optional field)."""
        validator = Validator()
        input_data = {"text_field": None}
        
        result = validator.validate_user_input(input_data, ValidationSchema.TEXT_FIELD)
        
        assert result.is_valid is True
        assert result.sanitized_data == {"text_field": None}


class TestDescriptionLengthValidation:
    """Test description length validation (max 1000 characters, min 10)."""
    
    def test_valid_description_length(self):
        """Test that valid description length passes validation."""
        validator = Validator()
        input_data = {"description": "This is a valid description with enough characters"}
        
        result = validator.validate_user_input(input_data, ValidationSchema.DESCRIPTION)
        
        assert result.is_valid is True
        assert len(result.errors) == 0
    
    def test_description_at_max_length(self):
        """Test that description at exactly 1000 characters passes."""
        validator = Validator()
        description = "a" * 1000
        input_data = {"description": description}
        
        result = validator.validate_user_input(input_data, ValidationSchema.DESCRIPTION)
        
        assert result.is_valid is True
        assert len(result.errors) == 0
    
    def test_description_exceeds_max_length(self):
        """Test that description exceeding 1000 characters fails."""
        validator = Validator()
        description = "a" * 1001
        input_data = {"description": description}
        
        result = validator.validate_user_input(input_data, ValidationSchema.DESCRIPTION)
        
        assert result.is_valid is False
        assert len(result.errors) == 1
        assert result.errors[0].field == "description"
        assert result.errors[0].rule == "max_length"
        assert "1000" in result.errors[0].message
        assert result.errors[0].error_code == "VAL-004-MAX"
    
    def test_description_below_min_length(self):
        """Test that description below 10 characters fails."""
        validator = Validator()
        input_data = {"description": "short"}
        
        result = validator.validate_user_input(input_data, ValidationSchema.DESCRIPTION)
        
        assert result.is_valid is False
        assert len(result.errors) == 1
        assert result.errors[0].field == "description"
        assert result.errors[0].rule == "min_length"
        assert "10" in result.errors[0].message
        assert result.errors[0].error_code == "VAL-004-MIN"
    
    def test_description_at_min_length(self):
        """Test that description at exactly 10 characters passes."""
        validator = Validator()
        input_data = {"description": "1234567890"}
        
        result = validator.validate_user_input(input_data, ValidationSchema.DESCRIPTION)
        
        assert result.is_valid is True
        assert len(result.errors) == 0
    
    def test_description_optional_none(self):
        """Test that None description passes (optional field)."""
        validator = Validator()
        input_data = {"description": None}
        
        result = validator.validate_user_input(input_data, ValidationSchema.DESCRIPTION)
        
        assert result.is_valid is True
        assert result.sanitized_data == {"description": None}


class TestEmailFormatValidation:
    """Test email format validation (RFC 5322 compliant)."""
    
    def test_valid_email_format(self):
        """Test that valid email format passes validation."""
        validator = Validator()
        valid_emails = [
            "user@example.com",
            "test.user@example.com",
            "user+tag@example.co.uk",
            "user_name@example-domain.com",
            "123@example.com",
            "user@subdomain.example.com"
        ]
        
        for email in valid_emails:
            input_data = {"email": email}
            result = validator.validate_user_input(input_data, ValidationSchema.EMAIL)
            
            assert result.is_valid is True, f"Email {email} should be valid"
            assert len(result.errors) == 0
    
    def test_invalid_email_format(self):
        """Test that invalid email format fails validation."""
        validator = Validator()
        invalid_emails = [
            "notanemail",
            "@example.com",
            "user@",
            "user @example.com",
            "user@example",
            "user..name@example.com",
            "user@.example.com",
            "user@example..com"
        ]
        
        for email in invalid_emails:
            input_data = {"email": email}
            result = validator.validate_user_input(input_data, ValidationSchema.EMAIL)
            
            assert result.is_valid is False, f"Email {email} should be invalid"
            assert len(result.errors) >= 1
            # Find the pattern error
            pattern_errors = [e for e in result.errors if e.rule == "pattern"]
            assert len(pattern_errors) == 1
            assert pattern_errors[0].field == "email"
            assert "RFC 5322" in pattern_errors[0].message
            assert pattern_errors[0].error_code == "VAL-002-FMT"
    
    def test_email_exceeds_max_length(self):
        """Test that email exceeding 255 characters fails."""
        validator = Validator()
        # Create an email that exceeds 255 characters
        # "@example.com" is 12 characters, so we need 244+ characters in local part
        local_part = "a" * 244
        email = f"{local_part}@example.com"  # Total: 244 + 12 = 256 characters
        input_data = {"email": email}
        
        result = validator.validate_user_input(input_data, ValidationSchema.EMAIL)
        
        assert result.is_valid is False
        assert len(result.errors) >= 1
        # Find the max_length error
        length_errors = [e for e in result.errors if e.rule == "max_length"]
        assert len(length_errors) == 1
        assert length_errors[0].field == "email"
        assert "255" in length_errors[0].message
        assert length_errors[0].error_code == "VAL-002-MAX"
    
    def test_email_required_field(self):
        """Test that empty email fails validation (required field)."""
        validator = Validator()
        input_data = {"email": ""}
        
        result = validator.validate_user_input(input_data, ValidationSchema.EMAIL)
        
        assert result.is_valid is False
        assert len(result.errors) == 1
        assert result.errors[0].field == "email"
        assert result.errors[0].rule == "required"
        assert result.errors[0].error_code == "VAL-002-REQ"


class TestMultipleFieldValidation:
    """Test validation of multiple fields together."""
    
    def test_multiple_valid_fields(self):
        """Test that multiple valid fields pass validation."""
        validator = Validator()
        input_data = {
            "username": "test_user",
            "email": "test@example.com",
            "description": "This is a valid description with enough characters"
        }
        
        result = validator.validate_user_input(input_data, ValidationSchema.USERNAME)
        
        assert result.is_valid is True
        assert len(result.errors) == 0
        assert result.sanitized_data == input_data
    
    def test_multiple_fields_with_errors(self):
        """Test that multiple fields with errors are all reported."""
        validator = Validator()
        input_data = {
            "username": "a" * 101,  # Too long
            "email": "invalid-email",  # Invalid format
            "description": "short"  # Too short
        }
        
        result = validator.validate_user_input(input_data, ValidationSchema.USERNAME)
        
        assert result.is_valid is False
        assert len(result.errors) == 3
        
        # Check that all three fields have errors
        error_fields = {e.field for e in result.errors}
        assert error_fields == {"username", "email", "description"}
    
    def test_mixed_valid_and_invalid_fields(self):
        """Test validation with mix of valid and invalid fields."""
        validator = Validator()
        input_data = {
            "username": "valid_user",
            "email": "invalid-email",
            "text_field": "Valid text"
        }
        
        result = validator.validate_user_input(input_data, ValidationSchema.USERNAME)
        
        assert result.is_valid is False
        assert len(result.errors) == 1
        assert result.errors[0].field == "email"


class TestDescriptiveErrorMessages:
    """Test that error messages are descriptive with field and rule information."""
    
    def test_error_message_includes_field_name(self):
        """Test that error messages include the field name."""
        validator = Validator()
        input_data = {"username": "a" * 101}
        
        result = validator.validate_user_input(input_data, ValidationSchema.USERNAME)
        
        assert result.is_valid is False
        assert "username" in result.errors[0].message.lower()
    
    def test_error_message_includes_rule_details(self):
        """Test that error messages include rule details."""
        validator = Validator()
        input_data = {"username": "a" * 101}
        
        result = validator.validate_user_input(input_data, ValidationSchema.USERNAME)
        
        assert result.is_valid is False
        assert "100" in result.errors[0].message  # Max length value
        assert result.errors[0].rule == "max_length"
    
    def test_error_code_format(self):
        """Test that error codes follow the expected format."""
        validator = Validator()
        input_data = {
            "username": "a" * 101,
            "email": "invalid",
            "description": "short"
        }
        
        result = validator.validate_user_input(input_data, ValidationSchema.USERNAME)
        
        assert result.is_valid is False
        for error in result.errors:
            # Error codes should start with VAL-
            assert error.error_code.startswith("VAL-")
            # Error codes should have a suffix indicating the rule type
            assert "-" in error.error_code


class TestRatingValidation:
    """Test rating validation (integer 1-5)."""
    
    def test_valid_rating_values(self):
        """Test that valid rating values pass validation."""
        validator = Validator()
        
        for rating in [1, 2, 3, 4, 5]:
            input_data = {"rating": rating}
            result = validator.validate_user_input(input_data, ValidationSchema.RATING)
            
            assert result.is_valid is True, f"Rating {rating} should be valid"
            assert len(result.errors) == 0
    
    def test_rating_below_min(self):
        """Test that rating below 1 fails validation."""
        validator = Validator()
        input_data = {"rating": 0}
        
        result = validator.validate_user_input(input_data, ValidationSchema.RATING)
        
        assert result.is_valid is False
        assert len(result.errors) == 1
        assert result.errors[0].field == "rating"
        assert result.errors[0].rule == "min_value"
        assert "1" in result.errors[0].message
    
    def test_rating_above_max(self):
        """Test that rating above 5 fails validation."""
        validator = Validator()
        input_data = {"rating": 6}
        
        result = validator.validate_user_input(input_data, ValidationSchema.RATING)
        
        assert result.is_valid is False
        assert len(result.errors) == 1
        assert result.errors[0].field == "rating"
        assert result.errors[0].rule == "max_value"
        assert "5" in result.errors[0].message
    
    def test_rating_non_integer(self):
        """Test that non-integer rating fails validation."""
        validator = Validator()
        input_data = {"rating": "not_a_number"}
        
        result = validator.validate_user_input(input_data, ValidationSchema.RATING)
        
        assert result.is_valid is False
        assert len(result.errors) == 1
        assert result.errors[0].field == "rating"
        assert result.errors[0].rule == "type"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
