"""
Validation API endpoints.

Provides endpoints for validating images, GPS coordinates, and other inputs.
"""

from flask import Blueprint, request, jsonify, make_response
import logging

from core_module.api.middleware import require_auth
from core_module.validation.validator import Validator


logger = logging.getLogger(__name__)
validation_bp = Blueprint('validation', __name__)

# Initialize validator instance
validator = Validator()


@validation_bp.route('/image', methods=['POST'])
@require_auth
def validate_image():
    """
    Validate image upload before processing.
    
    Request:
        Content-Type: multipart/form-data
        file: binary (image file)
    
    Response (200 OK):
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
    
    Response (400 Bad Request):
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
    """
    try:
        # Check if file is present
        if 'file' not in request.files:
            return make_response(jsonify({
                'valid': False,
                'errors': [{
                    'field': 'file',
                    'rule': 'required',
                    'message': 'No file provided',
                    'error_code': 'MISSING_FILE'
                }]
            }), 400)
        
        file = request.files['file']
        
        if file.filename == '':
            return make_response(jsonify({
                'valid': False,
                'errors': [{
                    'field': 'file',
                    'rule': 'required',
                    'message': 'No file selected',
                    'error_code': 'EMPTY_FILENAME'
                }]
            }), 400)
        
        # Validate image using Validator
        logger.info(f"Image validation request: {file.filename}")
        result = validator.validate_image_upload(file)
        
        if result.is_valid:
            return make_response(jsonify({
                'valid': True,
                **result.sanitized_data
            }), 200)
        else:
            return make_response(jsonify({
                'valid': False,
                'errors': [
                    {
                        'field': error.field,
                        'rule': error.rule,
                        'message': error.message,
                        'error_code': error.error_code
                    }
                    for error in result.errors
                ]
            }), 400)
        
    except Exception as e:
        logger.error(f"Image validation error: {str(e)}", exc_info=True)
        return make_response(jsonify({
            'valid': False,
            'error': 'An error occurred during image validation',
            'error_code': 'INTERNAL_ERROR'
        }), 500)


@validation_bp.route('/gps', methods=['POST'])
@require_auth
def validate_gps():
    """
    Validate GPS coordinates.
    
    Request:
        {
            "latitude": 28.6139,
            "longitude": 77.2090,
            "accuracy_meters": 15,
            "timestamp": "2024-01-15T10:30:00Z"
        }
    
    Response (200 OK):
        {
            "valid": true,
            "within_india": true,
            "accuracy_acceptable": true
        }
    
    Response (400 Bad Request):
        {
            "valid": false,
            "errors": [
                {
                    "field": "latitude",
                    "rule": "range",
                    "message": "Latitude must be between -90 and 90",
                    "error_code": "INVALID_LATITUDE"
                }
            ]
        }
    """
    try:
        data = request.get_json()
        
        if not data:
            return make_response(jsonify({
                'valid': False,
                'error': 'Request body must be JSON',
                'error_code': 'INVALID_REQUEST'
            }), 400)
        
        latitude = data.get('latitude')
        longitude = data.get('longitude')
        
        if latitude is None or longitude is None:
            return make_response(jsonify({
                'valid': False,
                'errors': [{
                    'field': 'coordinates',
                    'rule': 'required',
                    'message': 'Both latitude and longitude are required',
                    'error_code': 'MISSING_COORDINATES'
                }]
            }), 400)
        
        # Validate GPS coordinates using Validator
        logger.info(f"GPS validation request: lat={latitude}, lon={longitude}")
        
        # Extract metadata
        metadata = {
            'accuracy_meters': data.get('accuracy_meters'),
            'timestamp': data.get('timestamp')
        }
        
        result = validator.validate_gps_coordinates(latitude, longitude, metadata)
        
        if result.is_valid:
            return make_response(jsonify({
                'valid': True,
                **result.sanitized_data
            }), 200)
        else:
            return make_response(jsonify({
                'valid': False,
                'errors': [
                    {
                        'field': error.field,
                        'rule': error.rule,
                        'message': error.message,
                        'error_code': error.error_code
                    }
                    for error in result.errors
                ]
            }), 400)
        
    except Exception as e:
        logger.error(f"GPS validation error: {str(e)}", exc_info=True)
        return make_response(jsonify({
            'valid': False,
            'error': 'An error occurred during GPS validation',
            'error_code': 'INTERNAL_ERROR'
        }), 500)


@validation_bp.route('/feedback', methods=['POST'])
@require_auth
def validate_feedback():
    """
    Validate user feedback submission.
    
    Request:
        {
            "rating": 4,
            "text": "Great platform for waste analysis!",
            "analysis_id": "uuid"
        }
    
    Response (200 OK):
        {
            "valid": true,
            "sanitized_text": "Great platform for waste analysis!",
            "flagged_for_moderation": false
        }
    
    Response (400 Bad Request):
        {
            "valid": false,
            "errors": [
                {
                    "field": "rating",
                    "rule": "range",
                    "message": "Rating must be between 1 and 5",
                    "error_code": "INVALID_RATING"
                }
            ]
        }
    """
    try:
        data = request.get_json()
        
        if not data:
            return make_response(jsonify({
                'valid': False,
                'error': 'Request body must be JSON',
                'error_code': 'INVALID_REQUEST'
            }), 400)
        
        rating = data.get('rating')
        text = data.get('text')
        
        if rating is None:
            return make_response(jsonify({
                'valid': False,
                'errors': [{
                    'field': 'rating',
                    'rule': 'required',
                    'message': 'Rating is required',
                    'error_code': 'MISSING_RATING'
                }]
            }), 400)
        
        if not text:
            return make_response(jsonify({
                'valid': False,
                'errors': [{
                    'field': 'text',
                    'rule': 'required',
                    'message': 'Feedback text is required',
                    'error_code': 'MISSING_TEXT'
                }]
            }), 400)
        
        # TODO: Integrate with Validator component
        logger.info(f"Feedback validation request: rating={rating}")
        
        return make_response(jsonify({
            'valid': False,
            'error': 'Feedback validation not yet implemented',
            'error_code': 'NOT_IMPLEMENTED'
        }), 501)
        
    except Exception as e:
        logger.error(f"Feedback validation error: {str(e)}", exc_info=True)
        return make_response(jsonify({
            'valid': False,
            'error': 'An error occurred during feedback validation',
            'error_code': 'INTERNAL_ERROR'
        }), 500)
