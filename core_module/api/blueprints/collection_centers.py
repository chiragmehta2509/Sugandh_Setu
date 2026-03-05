"""
Collection Centers API endpoints.

Provides endpoints for collection center discovery and management.
"""

from flask import Blueprint, request, jsonify, make_response, g
import logging
import csv
import io
from typing import Optional

from core_module.api.middleware import require_auth


logger = logging.getLogger(__name__)
collection_centers_bp = Blueprint('collection_centers', __name__)

# Global service instance (will be set by init function)
_collection_center_manager = None


def init_collection_center_service(collection_center_manager):
    """
    Initialize the collection center manager for this blueprint.
    
    Args:
        collection_center_manager: CollectionCenterManager instance
    """
    global _collection_center_manager
    _collection_center_manager = collection_center_manager
    logger.info("Collection center manager initialized for collection_centers blueprint")


def get_collection_center_manager():
    """
    Get the collection center manager instance.
    
    Returns:
        CollectionCenterManager instance
        
    Raises:
        RuntimeError: If collection center manager not initialized
    """
    if _collection_center_manager is None:
        raise RuntimeError("Collection center manager not initialized")
    return _collection_center_manager


def require_admin(f):
    """
    Decorator to require admin role for endpoints.
    
    Must be used after @require_auth decorator.
    """
    from functools import wraps
    
    @wraps(f)
    def decorated_function(*args, **kwargs):
        roles = g.get('roles', [])
        
        if 'admin' not in roles:
            logger.warning(
                f"User {g.get('user_id')} attempted to access admin endpoint without admin role"
            )
            return make_response(jsonify({
                'error': 'Admin access required',
                'error_code': 'ADMIN-001'
            }), 403)
        
        return f(*args, **kwargs)
    
    return decorated_function


@collection_centers_bp.route('', methods=['GET'])
def get_collection_centers():
    """
    Get collection centers with optional GPS proximity sorting.
    
    Query Parameters:
        - latitude (optional): User's latitude for proximity sorting
        - longitude (optional): User's longitude for proximity sorting
        - max_distance_km (optional): Maximum distance filter in kilometers
    
    Response (200 OK):
        {
            "centers": [
                {
                    "center_id": "uuid",
                    "name": "Center Name",
                    "address": "Full Address",
                    "contact_number": "+91-1234567890",
                    "latitude": 28.6139,
                    "longitude": 77.2090,
                    "operating_hours": "Mon-Sat: 9AM-6PM",
                    "distance_km": 2.5
                }
            ],
            "sorted_by": "distance" | "alphabetical"
        }
    
    Rate Limit: 100 requests per hour
    """
    try:
        # Parse query parameters
        user_lat = request.args.get('latitude', type=float)
        user_lon = request.args.get('longitude', type=float)
        max_distance_km = request.args.get('max_distance_km', type=float)
        
        manager = get_collection_center_manager()
        
        # If GPS coordinates provided, sort by proximity
        if user_lat is not None and user_lon is not None:
            # Validate coordinates
            if not (-90 <= user_lat <= 90):
                return make_response(jsonify({
                    'error': 'Latitude must be between -90 and 90',
                    'error_code': 'INVALID_PARAMETER'
                }), 400)
            
            if not (-180 <= user_lon <= 180):
                return make_response(jsonify({
                    'error': 'Longitude must be between -180 and 180',
                    'error_code': 'INVALID_PARAMETER'
                }), 400)
            
            centers_with_distance = manager.get_nearby_centers(
                user_lat=user_lat,
                user_lon=user_lon,
                max_distance_km=max_distance_km
            )
            
            centers_data = [
                {
                    'center_id': str(cwd.center.center_id),
                    'name': cwd.center.name,
                    'address': cwd.center.address,
                    'contact_number': cwd.center.contact_number,
                    'latitude': float(cwd.center.latitude),
                    'longitude': float(cwd.center.longitude),
                    'operating_hours': cwd.center.operating_hours,
                    'distance_km': round(cwd.distance_km, 1)
                }
                for cwd in centers_with_distance
            ]
            
            sorted_by = 'distance'
            logger.info(
                f"Retrieved {len(centers_data)} centers sorted by distance "
                f"from ({user_lat}, {user_lon})"
            )
        else:
            # Fallback to alphabetical sorting
            centers = manager.get_all_centers()
            
            centers_data = [
                {
                    'center_id': str(center.center_id),
                    'name': center.name,
                    'address': center.address,
                    'contact_number': center.contact_number,
                    'latitude': float(center.latitude),
                    'longitude': float(center.longitude),
                    'operating_hours': center.operating_hours
                }
                for center in centers
            ]
            
            sorted_by = 'alphabetical'
            logger.info(f"Retrieved {len(centers_data)} centers sorted alphabetically")
        
        return make_response(jsonify({
            'centers': centers_data,
            'sorted_by': sorted_by
        }), 200)
        
    except ValueError as e:
        logger.warning(f"Invalid parameter: {str(e)}")
        return make_response(jsonify({
            'error': str(e),
            'error_code': 'INVALID_PARAMETER'
        }), 400)
    except Exception as e:
        logger.error(f"Collection centers retrieval error: {str(e)}", exc_info=True)
        return make_response(jsonify({
            'error': 'An error occurred while retrieving collection centers',
            'error_code': 'INTERNAL_ERROR'
        }), 500)


@collection_centers_bp.route('/admin', methods=['POST'])
@require_auth
@require_admin
def create_collection_center():
    """
    Create new collection center (admin only).
    
    Request Headers:
        Authorization: Bearer {session_token}
    
    Request Body:
        {
            "name": "Center Name",
            "address": "Full Address",
            "contact_number": "+91-1234567890",
            "latitude": 28.6139,
            "longitude": 77.2090,
            "operating_hours": "Mon-Sat: 9AM-6PM"
        }
    
    Response (201 Created):
        {
            "center_id": "uuid",
            "name": "Center Name",
            "address": "Full Address",
            "contact_number": "+91-1234567890",
            "latitude": 28.6139,
            "longitude": 77.2090,
            "operating_hours": "Mon-Sat: 9AM-6PM",
            "created_at": "2024-01-15T10:30:00Z"
        }
    
    Rate Limit: 1000 requests per hour (admin)
    """
    try:
        data = request.get_json()
        
        if not data:
            return make_response(jsonify({
                'error': 'Request body is required',
                'error_code': 'INVALID_REQUEST'
            }), 400)
        
        # Validate required fields
        required_fields = ['name', 'address', 'contact_number', 'latitude', 'longitude', 'operating_hours']
        missing_fields = [field for field in required_fields if field not in data]
        
        if missing_fields:
            return make_response(jsonify({
                'error': f'Missing required fields: {", ".join(missing_fields)}',
                'error_code': 'MISSING_FIELDS'
            }), 400)
        
        manager = get_collection_center_manager()
        
        # Create center data object
        from core_module.collection_centers.manager import CollectionCenterData
        
        center_data = CollectionCenterData(
            name=data['name'],
            address=data['address'],
            contact_number=data['contact_number'],
            latitude=float(data['latitude']),
            longitude=float(data['longitude']),
            operating_hours=data['operating_hours']
        )
        
        # Create center
        center = manager.create_center(center_data)
        
        logger.info(
            f"Admin {g.get('user_id')} created collection center {center.center_id}"
        )
        
        return make_response(jsonify({
            'center_id': str(center.center_id),
            'name': center.name,
            'address': center.address,
            'contact_number': center.contact_number,
            'latitude': float(center.latitude),
            'longitude': float(center.longitude),
            'operating_hours': center.operating_hours,
            'created_at': center.created_at.isoformat() + 'Z'
        }), 201)
        
    except ValueError as e:
        logger.warning(f"Validation error: {str(e)}")
        return make_response(jsonify({
            'error': str(e),
            'error_code': 'VALIDATION_ERROR'
        }), 400)
    except Exception as e:
        logger.error(f"Collection center creation error: {str(e)}", exc_info=True)
        return make_response(jsonify({
            'error': 'An error occurred while creating collection center',
            'error_code': 'INTERNAL_ERROR'
        }), 500)


@collection_centers_bp.route('/admin/<center_id>', methods=['PUT'])
@require_auth
@require_admin
def update_collection_center(center_id):
    """
    Update collection center (admin only).
    
    Request Headers:
        Authorization: Bearer {session_token}
    
    Request Body:
        {
            "name": "Updated Name",
            "address": "Updated Address",
            "contact_number": "+91-9876543210",
            "latitude": 28.6139,
            "longitude": 77.2090,
            "operating_hours": "Mon-Sun: 8AM-8PM"
        }
    
    Response (200 OK):
        {
            "center_id": "uuid",
            "name": "Updated Name",
            ...
        }
    
    Rate Limit: 1000 requests per hour (admin)
    """
    try:
        data = request.get_json()
        
        if not data:
            return make_response(jsonify({
                'error': 'Request body is required',
                'error_code': 'INVALID_REQUEST'
            }), 400)
        
        manager = get_collection_center_manager()
        
        # Create center data object
        from core_module.collection_centers.manager import CollectionCenterData
        
        center_data = CollectionCenterData(
            name=data.get('name'),
            address=data.get('address'),
            contact_number=data.get('contact_number'),
            latitude=float(data['latitude']) if 'latitude' in data else None,
            longitude=float(data['longitude']) if 'longitude' in data else None,
            operating_hours=data.get('operating_hours')
        )
        
        # Update center
        center = manager.update_center(center_id, center_data)
        
        if not center:
            return make_response(jsonify({
                'error': 'Collection center not found',
                'error_code': 'CENTER-001'
            }), 404)
        
        logger.info(
            f"Admin {g.get('user_id')} updated collection center {center_id}"
        )
        
        return make_response(jsonify({
            'center_id': str(center.center_id),
            'name': center.name,
            'address': center.address,
            'contact_number': center.contact_number,
            'latitude': float(center.latitude),
            'longitude': float(center.longitude),
            'operating_hours': center.operating_hours,
            'updated_at': center.updated_at.isoformat() + 'Z'
        }), 200)
        
    except ValueError as e:
        logger.warning(f"Validation error: {str(e)}")
        return make_response(jsonify({
            'error': str(e),
            'error_code': 'VALIDATION_ERROR'
        }), 400)
    except Exception as e:
        logger.error(f"Collection center update error: {str(e)}", exc_info=True)
        return make_response(jsonify({
            'error': 'An error occurred while updating collection center',
            'error_code': 'INTERNAL_ERROR'
        }), 500)


@collection_centers_bp.route('/admin/<center_id>', methods=['DELETE'])
@require_auth
@require_admin
def delete_collection_center(center_id):
    """
    Delete collection center (admin only).
    
    Request Headers:
        Authorization: Bearer {session_token}
    
    Response (204 No Content):
        (empty body)
    
    Response (409 Conflict):
        {
            "error": "Cannot delete center referenced in submissions",
            "error_code": "CENTER-002"
        }
    
    Rate Limit: 1000 requests per hour (admin)
    """
    try:
        manager = get_collection_center_manager()
        
        # Delete center (will raise error if referenced)
        manager.delete_center(center_id)
        
        logger.info(
            f"Admin {g.get('user_id')} deleted collection center {center_id}"
        )
        
        return make_response('', 204)
        
    except ValueError as e:
        logger.warning(f"Cannot delete center: {str(e)}")
        return make_response(jsonify({
            'error': str(e),
            'error_code': 'CENTER-002'
        }), 409)
    except Exception as e:
        logger.error(f"Collection center deletion error: {str(e)}", exc_info=True)
        return make_response(jsonify({
            'error': 'An error occurred while deleting collection center',
            'error_code': 'INTERNAL_ERROR'
        }), 500)


@collection_centers_bp.route('/admin/bulk-import', methods=['POST'])
@require_auth
@require_admin
def bulk_import_centers():
    """
    Bulk import collection centers from CSV (admin only).
    
    Request Headers:
        Authorization: Bearer {session_token}
        Content-Type: multipart/form-data
    
    Request Body:
        file: CSV file with columns: name, address, contact_number, latitude, longitude, operating_hours
    
    Response (200 OK):
        {
            "success_count": 10,
            "error_count": 2,
            "errors": [
                {
                    "row": 3,
                    "error": "Invalid latitude value"
                }
            ]
        }
    
    Rate Limit: 1000 requests per hour (admin)
    """
    try:
        # Check if file is present
        if 'file' not in request.files:
            return make_response(jsonify({
                'error': 'No file provided',
                'error_code': 'MISSING_FILE'
            }), 400)
        
        file = request.files['file']
        
        if file.filename == '':
            return make_response(jsonify({
                'error': 'No file selected',
                'error_code': 'MISSING_FILE'
            }), 400)
        
        if not file.filename.endswith('.csv'):
            return make_response(jsonify({
                'error': 'File must be CSV format',
                'error_code': 'INVALID_FILE_TYPE'
            }), 400)
        
        # Read CSV file
        stream = io.StringIO(file.stream.read().decode('utf-8'), newline=None)
        csv_reader = csv.DictReader(stream)
        
        # Validate CSV headers
        required_columns = ['name', 'address', 'contact_number', 'latitude', 'longitude', 'operating_hours']
        if not all(col in csv_reader.fieldnames for col in required_columns):
            return make_response(jsonify({
                'error': f'CSV must contain columns: {", ".join(required_columns)}',
                'error_code': 'INVALID_CSV_FORMAT'
            }), 400)
        
        manager = get_collection_center_manager()
        from core_module.collection_centers.manager import CollectionCenterData
        
        success_count = 0
        error_count = 0
        errors = []
        
        # Process each row
        for row_num, row in enumerate(csv_reader, start=2):  # Start at 2 (header is row 1)
            try:
                center_data = CollectionCenterData(
                    name=row['name'].strip(),
                    address=row['address'].strip(),
                    contact_number=row['contact_number'].strip(),
                    latitude=float(row['latitude']),
                    longitude=float(row['longitude']),
                    operating_hours=row['operating_hours'].strip()
                )
                
                manager.create_center(center_data)
                success_count += 1
                
            except Exception as e:
                error_count += 1
                errors.append({
                    'row': row_num,
                    'error': str(e)
                })
                logger.warning(f"Error importing row {row_num}: {str(e)}")
        
        logger.info(
            f"Admin {g.get('user_id')} bulk imported {success_count} centers "
            f"({error_count} errors)"
        )
        
        return make_response(jsonify({
            'success_count': success_count,
            'error_count': error_count,
            'errors': errors
        }), 200)
        
    except Exception as e:
        logger.error(f"Bulk import error: {str(e)}", exc_info=True)
        return make_response(jsonify({
            'error': 'An error occurred during bulk import',
            'error_code': 'INTERNAL_ERROR'
        }), 500)
