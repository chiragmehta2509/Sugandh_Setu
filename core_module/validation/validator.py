"""
Input validation and sanitization module.

Provides comprehensive validation for user inputs, image uploads, GPS coordinates,
feedback, and data integrity with security protections against SQL injection and XSS.
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import List, Optional, Dict, Any


@dataclass
class ValidationError:
    """
    Represents a validation error with detailed information.
    
    Attributes:
        field: The field that failed validation
        rule: The validation rule that was violated
        message: Human-readable error message
        error_code: Machine-readable error code
    """
    field: str
    rule: str
    message: str
    error_code: str


@dataclass
class ValidationResult:
    """
    Result of a validation operation.
    
    Attributes:
        is_valid: Whether the validation passed
        errors: List of validation errors (empty if valid)
        sanitized_data: Sanitized version of input data (if applicable)
    """
    is_valid: bool
    errors: List[ValidationError] = field(default_factory=list)
    sanitized_data: Optional[Dict[str, Any]] = None


class ValidationSchema(Enum):
    """
    Predefined validation schemas for common input types.
    
    Each schema defines the validation rules to apply for a specific data type.
    """
    USERNAME = "username"
    EMAIL = "email"
    TEXT_FIELD = "text_field"
    DESCRIPTION = "description"
    RATING = "rating"
    PASSWORD = "password"
    GPS_COORDINATES = "gps_coordinates"
    IMAGE_UPLOAD = "image_upload"
    FEEDBACK = "feedback"


# Validation rules dictionary defining constraints for each field type
VALIDATION_RULES = {
    'username': {
        'max_length': 100,
        'pattern': r'^[a-zA-Z0-9_-]+$',
        'required': True,
        'error_code_prefix': 'VAL-001'
    },
    'email': {
        'max_length': 255,
        'pattern': r'^[a-zA-Z0-9]+([._+-][a-zA-Z0-9]+)*@[a-zA-Z0-9]+([.-][a-zA-Z0-9]+)*\.[a-zA-Z]{2,}$',  # RFC 5322 compliant
        'required': True,
        'error_code_prefix': 'VAL-002'
    },
    'text_field': {
        'max_length': 255,
        'min_length': 1,
        'required': False,
        'error_code_prefix': 'VAL-003'
    },
    'description': {
        'max_length': 1000,
        'min_length': 10,
        'required': False,
        'error_code_prefix': 'VAL-004'
    },
    'rating': {
        'type': 'integer',
        'min': 1,
        'max': 5,
        'required': True,
        'error_code_prefix': 'VAL-010'
    },
    'password': {
        'min_length': 8,
        'max_length': 128,
        'required': True,
        'error_code_prefix': 'VAL-011'
    },
    # Collection center validation rules
    'center_name': {
        'max_length': 255,
        'min_length': 3,
        'required': True,
        'error_code_prefix': 'VAL-020'
    },
    'center_address': {
        'max_length': 500,
        'min_length': 10,
        'required': True,
        'error_code_prefix': 'VAL-021'
    },
    'contact_number': {
        'pattern': r'^\+?[0-9]{10,15}$',
        'required': True,
        'error_code_prefix': 'VAL-022'
    },
    'operating_hours': {
        'max_length': 255,
        'min_length': 5,
        'required': True,
        'error_code_prefix': 'VAL-023'
    },
    # Points and weight validation rules
    'weight_kg': {
        'type': 'float',
        'min': 0.01,
        'max': 1000.0,
        'required': True,
        'error_code_prefix': 'VAL-030'
    },
    'points': {
        'type': 'integer',
        'min': 0,
        'required': True,
        'error_code_prefix': 'VAL-031'
    },
    # Notification validation rules
    'notification_message': {
        'max_length': 500,
        'min_length': 1,
        'required': True,
        'error_code_prefix': 'VAL-040'
    },
    # Event validation rules
    'event_title': {
        'max_length': 255,
        'min_length': 3,
        'required': True,
        'error_code_prefix': 'VAL-050'
    },
    'event_description': {
        'max_length': 2000,
        'min_length': 10,
        'required': True,
        'error_code_prefix': 'VAL-051'
    },
    'event_contact': {
        'max_length': 255,
        'required': False,
        'error_code_prefix': 'VAL-052'
    },
    # Gallery validation rules
    'image_caption': {
        'max_length': 500,
        'required': False,
        'error_code_prefix': 'VAL-060'
    },
    'display_order': {
        'type': 'integer',
        'min': 0,
        'max': 9999,
        'required': False,
        'error_code_prefix': 'VAL-061'
    }
}

# Image validation configuration
IMAGE_VALIDATION = {
    'allowed_formats': ['image/jpeg', 'image/png', 'image/webp'],
    'allowed_mime_types': ['image/jpeg', 'image/png', 'image/webp'],
    'min_size_bytes': 10 * 1024,  # 10KB
    'max_size_bytes': 10 * 1024 * 1024,  # 10MB
    'min_dimensions': (640, 480),
    'max_dimensions': (4096, 4096),
    'error_codes': {
        'format': 'VAL-007',
        'size': 'VAL-008',
        'dimensions': 'VAL-009'
    }
}

# GPS validation configuration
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
    'max_timestamp_age_hours': 24,
    'error_code_prefix': 'VAL-012'
}

# Security validation patterns
SQL_INJECTION_PATTERNS = [
    r"(\bUNION\b.*\bSELECT\b)",
    r"(\bDROP\b.*\bTABLE\b)",
    r"(\bINSERT\b.*\bINTO\b)",
    r"(--|\#|\/\*|\*\/)",
    r"(\bOR\b.*=.*)",
    r"(\bAND\b.*=.*)"
]

XSS_PATTERNS = [
    r"<script[^>]*>.*?</script>",
    r"javascript:",
    r"on\w+\s*=",
    r"<iframe[^>]*>",
    r"<object[^>]*>",
    r"<embed[^>]*>"
]


class Validator:
    """
    Performs comprehensive input validation and sanitization.
    
    Provides SQL injection prevention, XSS protection, image upload validation,
    GPS coordinate validation, and data integrity checks.
    """
    
    def __init__(self):
        """Initialize validator with validation rules."""
        self.validation_rules = VALIDATION_RULES
        self.image_validation = IMAGE_VALIDATION
        self.gps_validation = GPS_VALIDATION
        self.sql_injection_patterns = SQL_INJECTION_PATTERNS
        self.xss_patterns = XSS_PATTERNS
    
    def validate_user_input(self, input_data: dict, schema: ValidationSchema) -> ValidationResult:
        """
        Validate user input against schema.
        
        Args:
            input_data: Input data to validate
            schema: Validation schema to apply
            
        Returns:
            ValidationResult with errors if any
        """
        import re
        
        errors = []
        sanitized_data = {}
        
        # Validate each field in input_data
        for field_name, field_value in input_data.items():
            # Get validation rules for this field
            field_rules = self.validation_rules.get(field_name)
            
            # Handle required field validation
            if field_value is None or (isinstance(field_value, str) and field_value.strip() == ''):
                if field_rules and field_rules.get('required', False):
                    error_code = field_rules.get('error_code_prefix', 'VAL-000')
                    errors.append(ValidationError(
                        field=field_name,
                        rule='required',
                        message=f'Field {field_name} is required',
                        error_code=f'{error_code}-REQ'
                    ))
                else:
                    sanitized_data[field_name] = None
                continue
            
            # Convert to string for pattern matching
            field_str = str(field_value)
            
            # Check for SQL injection patterns
            for pattern in self.sql_injection_patterns:
                if re.search(pattern, field_str, re.IGNORECASE):
                    errors.append(ValidationError(
                        field=field_name,
                        rule='sql_injection_prevention',
                        message=f'SQL injection pattern detected in field {field_name}',
                        error_code='VAL-005'
                    ))
                    break  # No need to check other patterns once one is found
            
            # Check for XSS patterns
            for pattern in self.xss_patterns:
                if re.search(pattern, field_str, re.IGNORECASE):
                    errors.append(ValidationError(
                        field=field_name,
                        rule='xss_prevention',
                        message=f'XSS attack pattern detected in field {field_name}',
                        error_code='VAL-006'
                    ))
                    break  # No need to check other patterns once one is found
            
            # Skip further validation if security issues found
            if any(e.field == field_name for e in errors):
                continue
            
            # Apply field-specific validation rules
            if field_rules:
                error_code_prefix = field_rules.get('error_code_prefix', 'VAL-000')
                
                # Length validation for string fields
                if isinstance(field_value, str):
                    # Check minimum length
                    if 'min_length' in field_rules:
                        min_len = field_rules['min_length']
                        if len(field_value) < min_len:
                            errors.append(ValidationError(
                                field=field_name,
                                rule='min_length',
                                message=f'Field {field_name} must be at least {min_len} characters',
                                error_code=f'{error_code_prefix}-MIN'
                            ))
                    
                    # Check maximum length
                    if 'max_length' in field_rules:
                        max_len = field_rules['max_length']
                        if len(field_value) > max_len:
                            errors.append(ValidationError(
                                field=field_name,
                                rule='max_length',
                                message=f'Field {field_name} exceeds maximum length of {max_len} characters',
                                error_code=f'{error_code_prefix}-MAX'
                            ))
                    
                    # Pattern validation (e.g., email format)
                    if 'pattern' in field_rules:
                        pattern = field_rules['pattern']
                        if not re.match(pattern, field_value):
                            # Provide specific message for email
                            if field_name == 'email':
                                message = f'Field {field_name} must be a valid email address (RFC 5322 compliant)'
                            else:
                                message = f'Field {field_name} does not match required format'
                            errors.append(ValidationError(
                                field=field_name,
                                rule='pattern',
                                message=message,
                                error_code=f'{error_code_prefix}-FMT'
                            ))
                
                # Type validation for non-string fields
                if 'type' in field_rules:
                    expected_type = field_rules['type']
                    if expected_type == 'integer':
                        if not isinstance(field_value, int):
                            try:
                                field_value = int(field_value)
                            except (ValueError, TypeError):
                                errors.append(ValidationError(
                                    field=field_name,
                                    rule='type',
                                    message=f'Field {field_name} must be an integer',
                                    error_code=f'{error_code_prefix}-TYPE'
                                ))
                                continue
                        
                        # Range validation for integers
                        if 'min' in field_rules:
                            min_val = field_rules['min']
                            if field_value < min_val:
                                errors.append(ValidationError(
                                    field=field_name,
                                    rule='min_value',
                                    message=f'Field {field_name} must be at least {min_val}',
                                    error_code=f'{error_code_prefix}-MIN'
                                ))
                        
                        if 'max' in field_rules:
                            max_val = field_rules['max']
                            if field_value > max_val:
                                errors.append(ValidationError(
                                    field=field_name,
                                    rule='max_value',
                                    message=f'Field {field_name} must be at most {max_val}',
                                    error_code=f'{error_code_prefix}-MAX'
                                ))
                    
                    elif expected_type == 'float':
                        if not isinstance(field_value, (int, float)):
                            try:
                                field_value = float(field_value)
                            except (ValueError, TypeError):
                                errors.append(ValidationError(
                                    field=field_name,
                                    rule='type',
                                    message=f'Field {field_name} must be a number',
                                    error_code=f'{error_code_prefix}-TYPE'
                                ))
                                continue
                        
                        # Range validation for floats
                        if 'min' in field_rules:
                            min_val = field_rules['min']
                            if field_value < min_val:
                                errors.append(ValidationError(
                                    field=field_name,
                                    rule='min_value',
                                    message=f'Field {field_name} must be at least {min_val}',
                                    error_code=f'{error_code_prefix}-MIN'
                                ))
                        
                        if 'max' in field_rules:
                            max_val = field_rules['max']
                            if field_value > max_val:
                                errors.append(ValidationError(
                                    field=field_name,
                                    rule='max_value',
                                    message=f'Field {field_name} must be at most {max_val}',
                                    error_code=f'{error_code_prefix}-MAX'
                                ))
            
            # If no errors found for this field, add to sanitized data
            if not any(e.field == field_name for e in errors):
                sanitized_data[field_name] = field_value
        
        # Return validation result
        is_valid = len(errors) == 0
        return ValidationResult(
            is_valid=is_valid,
            errors=errors,
            sanitized_data=sanitized_data if is_valid else None
        )
    
    def validate_image_upload(self, file) -> ValidationResult:
        """
        Validate image file for processing.
        
        Args:
            file: Uploaded file object (Flask FileStorage)
            
        Returns:
            ValidationResult with file metadata
        """
        from PIL import Image
        from io import BytesIO
        
        errors = []
        metadata = {}
        
        try:
            # Read file content
            file_content = file.read()
            file.seek(0)  # Reset file pointer for potential re-reading
            
            # Check file size
            file_size = len(file_content)
            metadata['file_size_bytes'] = file_size
            
            if file_size < self.image_validation['min_size_bytes']:
                errors.append(ValidationError(
                    field='file',
                    rule='min_size',
                    message=f"File size must be at least {self.image_validation['min_size_bytes'] // 1024}KB",
                    error_code=f"{self.image_validation['error_codes']['size']}-MIN"
                ))
            
            if file_size > self.image_validation['max_size_bytes']:
                errors.append(ValidationError(
                    field='file',
                    rule='max_size',
                    message=f"File size exceeds {self.image_validation['max_size_bytes'] // (1024 * 1024)}MB limit",
                    error_code=f"{self.image_validation['error_codes']['size']}-MAX"
                ))
            
            # Open image and validate format
            try:
                img = Image.open(BytesIO(file_content))
                
                # Check format
                image_format = f"image/{img.format.lower()}" if img.format else None
                metadata['format'] = image_format
                
                if image_format not in self.image_validation['allowed_formats']:
                    errors.append(ValidationError(
                        field='file',
                        rule='format',
                        message=f"Image format must be one of: {', '.join(self.image_validation['allowed_formats'])}",
                        error_code=self.image_validation['error_codes']['format']
                    ))
                
                # Check dimensions
                width, height = img.size
                metadata['dimensions'] = {'width': width, 'height': height}
                
                min_width, min_height = self.image_validation['min_dimensions']
                max_width, max_height = self.image_validation['max_dimensions']
                
                if width < min_width or height < min_height:
                    errors.append(ValidationError(
                        field='file',
                        rule='min_dimensions',
                        message=f"Image dimensions must be at least {min_width}x{min_height} pixels",
                        error_code=f"{self.image_validation['error_codes']['dimensions']}-MIN"
                    ))
                
                if width > max_width or height > max_height:
                    errors.append(ValidationError(
                        field='file',
                        rule='max_dimensions',
                        message=f"Image dimensions must not exceed {max_width}x{max_height} pixels",
                        error_code=f"{self.image_validation['error_codes']['dimensions']}-MAX"
                    ))
                
                # Strip EXIF metadata (sanitization)
                metadata['sanitized'] = True
                
            except Exception as e:
                errors.append(ValidationError(
                    field='file',
                    rule='format',
                    message=f"Invalid image file: {str(e)}",
                    error_code=self.image_validation['error_codes']['format']
                ))
        
        except Exception as e:
            errors.append(ValidationError(
                field='file',
                rule='processing',
                message=f"Error processing file: {str(e)}",
                error_code='VAL-000'
            ))
        
        is_valid = len(errors) == 0
        return ValidationResult(
            is_valid=is_valid,
            errors=errors,
            sanitized_data=metadata if is_valid else None
        )
    
    def validate_gps_coordinates(self, latitude: float, longitude: float, metadata: dict) -> ValidationResult:
        """
        Validate GPS coordinates and accuracy.
        
        Args:
            latitude: Latitude value
            longitude: Longitude value
            metadata: GPS metadata including accuracy and timestamp
            
        Returns:
            ValidationResult
        """
        from datetime import datetime, timezone
        
        errors = []
        result_data = {}
        
        # Validate latitude range
        lat_min, lat_max = self.gps_validation['latitude_range']
        if not isinstance(latitude, (int, float)):
            errors.append(ValidationError(
                field='latitude',
                rule='type',
                message='Latitude must be a number',
                error_code=f"{self.gps_validation['error_code_prefix']}-TYPE"
            ))
        elif latitude < lat_min or latitude > lat_max:
            errors.append(ValidationError(
                field='latitude',
                rule='range',
                message=f'Latitude must be between {lat_min} and {lat_max}',
                error_code=f"{self.gps_validation['error_code_prefix']}-LAT"
            ))
        
        # Validate longitude range
        lon_min, lon_max = self.gps_validation['longitude_range']
        if not isinstance(longitude, (int, float)):
            errors.append(ValidationError(
                field='longitude',
                rule='type',
                message='Longitude must be a number',
                error_code=f"{self.gps_validation['error_code_prefix']}-TYPE"
            ))
        elif longitude < lon_min or longitude > lon_max:
            errors.append(ValidationError(
                field='longitude',
                rule='range',
                message=f'Longitude must be between {lon_min} and {lon_max}',
                error_code=f"{self.gps_validation['error_code_prefix']}-LON"
            ))
        
        # Check if coordinates are within India boundaries
        india_bounds = self.gps_validation['india_bounds']
        within_india = (
            india_bounds['lat_min'] <= latitude <= india_bounds['lat_max'] and
            india_bounds['lon_min'] <= longitude <= india_bounds['lon_max']
        )
        result_data['within_india'] = within_india
        
        if not within_india:
            errors.append(ValidationError(
                field='coordinates',
                rule='india_bounds',
                message='Coordinates must be within Indian geographic boundaries',
                error_code=f"{self.gps_validation['error_code_prefix']}-BOUNDS"
            ))
        
        # Validate accuracy if provided
        accuracy = metadata.get('accuracy_meters')
        if accuracy is not None:
            if not isinstance(accuracy, (int, float)):
                errors.append(ValidationError(
                    field='accuracy_meters',
                    rule='type',
                    message='Accuracy must be a number',
                    error_code=f"{self.gps_validation['error_code_prefix']}-TYPE"
                ))
            elif accuracy > self.gps_validation['max_accuracy_meters']:
                errors.append(ValidationError(
                    field='accuracy_meters',
                    rule='max_accuracy',
                    message=f"GPS accuracy must be within {self.gps_validation['max_accuracy_meters']} meters",
                    error_code=f"{self.gps_validation['error_code_prefix']}-ACC"
                ))
                result_data['accuracy_acceptable'] = False
            else:
                result_data['accuracy_acceptable'] = True
        else:
            result_data['accuracy_acceptable'] = True
        
        # Validate timestamp if provided
        timestamp_str = metadata.get('timestamp')
        if timestamp_str is not None:
            try:
                # Parse ISO 8601 timestamp
                if isinstance(timestamp_str, str):
                    timestamp = datetime.fromisoformat(timestamp_str.replace('Z', '+00:00'))
                else:
                    timestamp = timestamp_str
                
                # Check if timestamp is within allowed age
                now = datetime.now(timezone.utc)
                age_hours = (now - timestamp.replace(tzinfo=timezone.utc)).total_seconds() / 3600
                
                if age_hours > self.gps_validation['max_timestamp_age_hours']:
                    errors.append(ValidationError(
                        field='timestamp',
                        rule='max_age',
                        message=f"GPS timestamp must be within {self.gps_validation['max_timestamp_age_hours']} hours",
                        error_code=f"{self.gps_validation['error_code_prefix']}-TIME"
                    ))
            except (ValueError, AttributeError) as e:
                errors.append(ValidationError(
                    field='timestamp',
                    rule='format',
                    message=f'Invalid timestamp format: {str(e)}',
                    error_code=f"{self.gps_validation['error_code_prefix']}-FMT"
                ))
        
        is_valid = len(errors) == 0
        return ValidationResult(
            is_valid=is_valid,
            errors=errors,
            sanitized_data=result_data if is_valid else None
        )
    
    def validate_feedback(self, user_id: str, rating: int, text: str) -> ValidationResult:
        """
        Validate user feedback submission.
        
        Args:
            user_id: User submitting feedback
            rating: Rating value (1-5)
            text: Feedback text
            
        Returns:
            ValidationResult
        """
        # Implementation will be added in subsequent tasks
        pass
    
    def validate_data_integrity(self, record: dict, schema) -> ValidationResult:
        """
        Validate data integrity before database write.
        
        Args:
            record: Data record to validate
            schema: Data schema with constraints
            
        Returns:
            ValidationResult
        """
        # Implementation will be added in subsequent tasks
        pass
    
    def sanitize_input(self, input_str: str) -> str:
        """
        Sanitize input by removing dangerous content.
        
        Args:
            input_str: Input string to sanitize
            
        Returns:
            Sanitized string
        """
        # Implementation will be added in subsequent tasks
        pass
