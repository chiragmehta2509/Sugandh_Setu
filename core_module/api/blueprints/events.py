"""
Events and Gallery API endpoints.

Provides endpoints for events calendar and photo gallery management.
"""

from flask import Blueprint, request, jsonify, make_response, g, send_file, current_app
from datetime import datetime
import logging
import uuid
import os
from PIL import Image
from functools import wraps

from core_module.api.middleware import require_auth


logger = logging.getLogger(__name__)
events_bp = Blueprint('events', __name__)

# Global database manager instance (will be set by init function)
_db_manager = None


def init_events_service(db_manager):
    """
    Initialize the database manager for this blueprint.
    
    Args:
        db_manager: DatabaseManager instance
    """
    global _db_manager
    _db_manager = db_manager
    logger.info("Database manager initialized for events blueprint")


def get_db_manager():
    """
    Get the database manager instance.
    
    Returns:
        DatabaseManager instance
        
    Raises:
        RuntimeError: If database manager not initialized
    """
    if _db_manager is None:
        raise RuntimeError("Database manager not initialized")
    return _db_manager


def require_admin(f):
    """
    Decorator to require admin role for endpoints.
    
    Must be used after @require_auth decorator.
    """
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


# ============================================================================
# EVENTS ENDPOINTS
# ============================================================================

@events_bp.route('/events', methods=['GET'])
def get_events():
    """
    Get events with optional month/year filtering.
    
    Query Parameters:
        - month (optional): Filter by month (1-12)
        - year (optional): Filter by year (e.g., 2024)
    
    Response (200 OK):
        {
            "events": [
                {
                    "event_id": "uuid",
                    "title": "Community Cleanup Drive",
                    "description": "Join us for...",
                    "event_date": "2024-03-15",
                    "contact_info": "contact@example.com",
                    "created_at": "2024-01-15T10:30:00Z"
                }
            ],
            "count": 10
        }
    """
    try:
        # Parse query parameters
        month = request.args.get('month', type=int)
        year = request.args.get('year', type=int)
        
        # Validate parameters
        if month is not None and (month < 1 or month > 12):
            return make_response(jsonify({
                'error': 'Month must be between 1 and 12',
                'error_code': 'INVALID_PARAMETER'
            }), 400)
        
        if year is not None and (year < 2000 or year > 2100):
            return make_response(jsonify({
                'error': 'Year must be between 2000 and 2100',
                'error_code': 'INVALID_PARAMETER'
            }), 400)
        
        db_manager = get_db_manager()
        
        # Build query
        query = """
            SELECT 
                event_id, title, description, event_date,
                contact_info, created_at
            FROM events
            WHERE 1=1
        """
        
        params = {}
        
        if month is not None:
            query += " AND EXTRACT(MONTH FROM event_date) = %(month)s"
            params['month'] = month
        
        if year is not None:
            query += " AND EXTRACT(YEAR FROM event_date) = %(year)s"
            params['year'] = year
        
        query += " ORDER BY event_date ASC"
        
        result = db_manager.execute_query(query, params)
        
        events = [
            {
                'event_id': str(row['event_id']),
                'title': row['title'],
                'description': row['description'],
                'event_date': row['event_date'].isoformat(),
                'contact_info': row['contact_info'],
                'created_at': row['created_at'].isoformat() + 'Z'
            }
            for row in result.rows
        ]
        
        logger.info(f"Retrieved {len(events)} events (month={month}, year={year})")
        
        return make_response(jsonify({
            'events': events,
            'count': len(events)
        }), 200)
        
    except Exception as e:
        logger.error(f"Events retrieval error: {str(e)}", exc_info=True)
        return make_response(jsonify({
            'error': 'An error occurred while retrieving events',
            'error_code': 'INTERNAL_ERROR'
        }), 500)


@events_bp.route('/admin/events', methods=['POST'])
@require_auth
@require_admin
def create_event():
    """
    Create new event (admin only).
    
    Request Headers:
        Authorization: Bearer {session_token}
    
    Request Body:
        {
            "title": "Event Title",
            "description": "Event description",
            "event_date": "2024-03-15",
            "contact_info": "contact@example.com"
        }
    
    Response (201 Created):
        {
            "event_id": "uuid",
            "title": "Event Title",
            ...
        }
    """
    try:
        data = request.get_json()
        
        if not data:
            return make_response(jsonify({
                'error': 'Request body is required',
                'error_code': 'INVALID_REQUEST'
            }), 400)
        
        # Validate required fields
        required_fields = ['title', 'description', 'event_date']
        missing_fields = [field for field in required_fields if field not in data]
        
        if missing_fields:
            return make_response(jsonify({
                'error': f'Missing required fields: {", ".join(missing_fields)}',
                'error_code': 'MISSING_FIELDS'
            }), 400)
        
        # Validate date format
        try:
            datetime.fromisoformat(data['event_date'])
        except ValueError:
            return make_response(jsonify({
                'error': 'event_date must be in ISO format (YYYY-MM-DD)',
                'error_code': 'INVALID_DATE_FORMAT'
            }), 400)
        
        db_manager = get_db_manager()
        
        # Insert event
        event_id = str(uuid.uuid4())
        
        insert_query = """
            INSERT INTO events (
                event_id, title, description, event_date, contact_info
            ) VALUES (
                %(event_id)s, %(title)s, %(description)s, %(event_date)s, %(contact_info)s
            )
            RETURNING event_id, title, description, event_date, contact_info, created_at
        """
        
        result = db_manager.execute_query(insert_query, {
            'event_id': event_id,
            'title': data['title'],
            'description': data['description'],
            'event_date': data['event_date'],
            'contact_info': data.get('contact_info')
        })
        
        row = result.rows[0]
        
        logger.info(f"Admin {g.get('user_id')} created event {event_id}")
        
        return make_response(jsonify({
            'event_id': str(row['event_id']),
            'title': row['title'],
            'description': row['description'],
            'event_date': row['event_date'].isoformat(),
            'contact_info': row['contact_info'],
            'created_at': row['created_at'].isoformat() + 'Z'
        }), 201)
        
    except Exception as e:
        logger.error(f"Event creation error: {str(e)}", exc_info=True)
        return make_response(jsonify({
            'error': 'An error occurred while creating event',
            'error_code': 'INTERNAL_ERROR'
        }), 500)


@events_bp.route('/admin/events/<event_id>', methods=['PUT'])
@require_auth
@require_admin
def update_event(event_id):
    """
    Update event (admin only).
    
    Request Headers:
        Authorization: Bearer {session_token}
    
    Request Body:
        {
            "title": "Updated Title",
            "description": "Updated description",
            "event_date": "2024-03-20",
            "contact_info": "new@example.com"
        }
    
    Response (200 OK):
        {
            "event_id": "uuid",
            "title": "Updated Title",
            ...
        }
    """
    try:
        data = request.get_json()
        
        if not data:
            return make_response(jsonify({
                'error': 'Request body is required',
                'error_code': 'INVALID_REQUEST'
            }), 400)
        
        # Validate date format if provided
        if 'event_date' in data:
            try:
                datetime.fromisoformat(data['event_date'])
            except ValueError:
                return make_response(jsonify({
                    'error': 'event_date must be in ISO format (YYYY-MM-DD)',
                    'error_code': 'INVALID_DATE_FORMAT'
                }), 400)
        
        db_manager = get_db_manager()
        
        # Build update query
        update_fields = []
        params = {'event_id': event_id}
        
        if 'title' in data:
            update_fields.append("title = %(title)s")
            params['title'] = data['title']
        
        if 'description' in data:
            update_fields.append("description = %(description)s")
            params['description'] = data['description']
        
        if 'event_date' in data:
            update_fields.append("event_date = %(event_date)s")
            params['event_date'] = data['event_date']
        
        if 'contact_info' in data:
            update_fields.append("contact_info = %(contact_info)s")
            params['contact_info'] = data['contact_info']
        
        if not update_fields:
            return make_response(jsonify({
                'error': 'No fields to update',
                'error_code': 'INVALID_REQUEST'
            }), 400)
        
        update_fields.append("updated_at = NOW()")
        
        update_query = f"""
            UPDATE events
            SET {', '.join(update_fields)}
            WHERE event_id = %(event_id)s
            RETURNING event_id, title, description, event_date, contact_info, updated_at
        """
        
        result = db_manager.execute_query(update_query, params)
        
        if not result.rows:
            return make_response(jsonify({
                'error': 'Event not found',
                'error_code': 'EVENT-001'
            }), 404)
        
        row = result.rows[0]
        
        logger.info(f"Admin {g.get('user_id')} updated event {event_id}")
        
        return make_response(jsonify({
            'event_id': str(row['event_id']),
            'title': row['title'],
            'description': row['description'],
            'event_date': row['event_date'].isoformat(),
            'contact_info': row['contact_info'],
            'updated_at': row['updated_at'].isoformat() + 'Z'
        }), 200)
        
    except Exception as e:
        logger.error(f"Event update error: {str(e)}", exc_info=True)
        return make_response(jsonify({
            'error': 'An error occurred while updating event',
            'error_code': 'INTERNAL_ERROR'
        }), 500)


@events_bp.route('/admin/events/<event_id>', methods=['DELETE'])
@require_auth
@require_admin
def delete_event(event_id):
    """
    Delete event (admin only).
    
    Request Headers:
        Authorization: Bearer {session_token}
    
    Response (204 No Content):
        (empty body)
    """
    try:
        db_manager = get_db_manager()
        
        delete_query = "DELETE FROM events WHERE event_id = %(event_id)s"
        db_manager.execute_query(delete_query, {'event_id': event_id})
        
        logger.info(f"Admin {g.get('user_id')} deleted event {event_id}")
        
        return make_response('', 204)
        
    except Exception as e:
        logger.error(f"Event deletion error: {str(e)}", exc_info=True)
        return make_response(jsonify({
            'error': 'An error occurred while deleting event',
            'error_code': 'INTERNAL_ERROR'
        }), 500)


# ============================================================================
# GALLERY ENDPOINTS
# ============================================================================

@events_bp.route('/gallery', methods=['GET'])
def get_gallery_images():
    """
    Get gallery images with pagination.
    
    Query Parameters:
        - page (optional): Page number (default: 1)
        - page_size (optional): Items per page (default: 20, max: 100)
    
    Response (200 OK):
        {
            "images": [
                {
                    "image_id": "uuid",
                    "caption": "Image caption",
                    "thumbnail_url": "/api/v1/gallery/thumbnails/{image_id}",
                    "image_url": "/api/v1/gallery/images/{image_id}",
                    "display_order": 1,
                    "created_at": "2024-01-15T10:30:00Z"
                }
            ],
            "page": 1,
            "page_size": 20,
            "total_count": 150
        }
    """
    try:
        # Parse query parameters
        page = request.args.get('page', 1, type=int)
        page_size = request.args.get('page_size', 20, type=int)
        
        # Validate parameters
        if page < 1:
            return make_response(jsonify({
                'error': 'Page must be >= 1',
                'error_code': 'INVALID_PARAMETER'
            }), 400)
        
        if page_size < 1 or page_size > 100:
            return make_response(jsonify({
                'error': 'Page size must be between 1 and 100',
                'error_code': 'INVALID_PARAMETER'
            }), 400)
        
        db_manager = get_db_manager()
        
        # Get images
        offset = (page - 1) * page_size
        
        query = """
            SELECT 
                image_id, caption, display_order, created_at
            FROM gallery_images
            ORDER BY display_order ASC, created_at DESC
            LIMIT %(limit)s OFFSET %(offset)s
        """
        
        result = db_manager.execute_query(query, {
            'limit': page_size,
            'offset': offset
        })
        
        images = [
            {
                'image_id': str(row['image_id']),
                'caption': row['caption'],
                'thumbnail_url': f"/api/v1/gallery/thumbnails/{row['image_id']}",
                'image_url': f"/api/v1/gallery/images/{row['image_id']}",
                'display_order': row['display_order'],
                'created_at': row['created_at'].isoformat() + 'Z'
            }
            for row in result.rows
        ]
        
        # Get total count
        count_query = "SELECT COUNT(*) as count FROM gallery_images"
        count_result = db_manager.execute_query(count_query, {})
        total_count = count_result.rows[0]['count'] if count_result.rows else 0
        
        logger.info(f"Retrieved {len(images)} gallery images (page {page})")
        
        return make_response(jsonify({
            'images': images,
            'page': page,
            'page_size': page_size,
            'total_count': total_count
        }), 200)
        
    except Exception as e:
        logger.error(f"Gallery images retrieval error: {str(e)}", exc_info=True)
        return make_response(jsonify({
            'error': 'An error occurred while retrieving gallery images',
            'error_code': 'INTERNAL_ERROR'
        }), 500)


@events_bp.route('/gallery/thumbnails/<image_id>', methods=['GET'])
def get_gallery_thumbnail(image_id):
    """
    Get gallery image thumbnail.
    
    Response (200 OK):
        Content-Type: image/jpeg
        [Image binary data]
    """
    try:
        db_manager = get_db_manager()
        
        # Get image path
        query = "SELECT image_path FROM gallery_images WHERE image_id = %(image_id)s"
        result = db_manager.execute_query(query, {'image_id': image_id})
        
        if not result.rows:
            return make_response(jsonify({
                'error': 'Image not found',
                'error_code': 'IMAGE-001'
            }), 404)
        
        image_path = result.rows[0]['image_path']
        
        # Generate thumbnail path
        thumbnail_dir = current_app.config.get('THUMBNAIL_FOLDER', 'thumbnails')
        os.makedirs(thumbnail_dir, exist_ok=True)
        thumbnail_path = os.path.join(thumbnail_dir, f"{image_id}_thumb.jpg")
        
        # Generate thumbnail if not exists
        if not os.path.exists(thumbnail_path):
            with Image.open(image_path) as img:
                img.thumbnail((300, 300))
                img.save(thumbnail_path, 'JPEG', quality=85)
        
        return send_file(thumbnail_path, mimetype='image/jpeg')
        
    except FileNotFoundError:
        logger.error(f"Image file not found: {image_id}")
        return make_response(jsonify({
            'error': 'Image file not found',
            'error_code': 'IMAGE-002'
        }), 404)
    except Exception as e:
        logger.error(f"Thumbnail retrieval error: {str(e)}", exc_info=True)
        return make_response(jsonify({
            'error': 'An error occurred while retrieving thumbnail',
            'error_code': 'INTERNAL_ERROR'
        }), 500)


@events_bp.route('/gallery/images/<image_id>', methods=['GET'])
def get_gallery_image(image_id):
    """
    Get full-size gallery image.
    
    Response (200 OK):
        Content-Type: image/jpeg
        [Image binary data]
    """
    try:
        db_manager = get_db_manager()
        
        # Get image path
        query = "SELECT image_path FROM gallery_images WHERE image_id = %(image_id)s"
        result = db_manager.execute_query(query, {'image_id': image_id})
        
        if not result.rows:
            return make_response(jsonify({
                'error': 'Image not found',
                'error_code': 'IMAGE-001'
            }), 404)
        
        image_path = result.rows[0]['image_path']
        
        return send_file(image_path, mimetype='image/jpeg')
        
    except FileNotFoundError:
        logger.error(f"Image file not found: {image_id}")
        return make_response(jsonify({
            'error': 'Image file not found',
            'error_code': 'IMAGE-002'
        }), 404)
    except Exception as e:
        logger.error(f"Image retrieval error: {str(e)}", exc_info=True)
        return make_response(jsonify({
            'error': 'An error occurred while retrieving image',
            'error_code': 'INTERNAL_ERROR'
        }), 500)


@events_bp.route('/admin/gallery', methods=['POST'])
@require_auth
@require_admin
def upload_gallery_image():
    """
    Upload gallery image (admin only).
    
    Request Headers:
        Authorization: Bearer {session_token}
        Content-Type: multipart/form-data
    
    Request Body:
        - image: Image file (required)
        - caption: Image caption (optional)
        - display_order: Display order (optional, default: 0)
    
    Response (201 Created):
        {
            "image_id": "uuid",
            "caption": "Image caption",
            "display_order": 0,
            "created_at": "2024-01-15T10:30:00Z"
        }
    """
    try:
        # Check if file is present
        if 'image' not in request.files:
            return make_response(jsonify({
                'error': 'Image file is required',
                'error_code': 'MISSING_FILE'
            }), 400)
        
        image_file = request.files['image']
        
        if image_file.filename == '':
            return make_response(jsonify({
                'error': 'No file selected',
                'error_code': 'MISSING_FILE'
            }), 400)
        
        # Validate file type
        allowed_extensions = {'.jpg', '.jpeg', '.png', '.gif'}
        file_ext = os.path.splitext(image_file.filename)[1].lower()
        
        if file_ext not in allowed_extensions:
            return make_response(jsonify({
                'error': 'File must be an image (jpg, jpeg, png, gif)',
                'error_code': 'INVALID_FILE_TYPE'
            }), 400)
        
        # Get optional parameters
        caption = request.form.get('caption')
        display_order = request.form.get('display_order', 0, type=int)
        
        # Generate image ID
        image_id = str(uuid.uuid4())
        
        # Save image file
        gallery_dir = current_app.config.get('GALLERY_FOLDER', 'gallery')
        os.makedirs(gallery_dir, exist_ok=True)
        
        image_filename = f"{image_id}{file_ext}"
        image_path = os.path.join(gallery_dir, image_filename)
        image_file.save(image_path)
        
        # Optimize image
        with Image.open(image_path) as img:
            # Convert to RGB if necessary
            if img.mode in ('RGBA', 'P'):
                img = img.convert('RGB')
            
            # Resize if too large
            max_size = (1920, 1920)
            img.thumbnail(max_size, Image.Resampling.LANCZOS)
            
            # Save optimized
            img.save(image_path, 'JPEG', quality=85, optimize=True)
        
        db_manager = get_db_manager()
        
        # Insert into database
        insert_query = """
            INSERT INTO gallery_images (
                image_id, image_path, caption, display_order
            ) VALUES (
                %(image_id)s, %(image_path)s, %(caption)s, %(display_order)s
            )
            RETURNING image_id, caption, display_order, created_at
        """
        
        result = db_manager.execute_query(insert_query, {
            'image_id': image_id,
            'image_path': image_path,
            'caption': caption,
            'display_order': display_order
        })
        
        row = result.rows[0]
        
        logger.info(f"Admin {g.get('user_id')} uploaded gallery image {image_id}")
        
        return make_response(jsonify({
            'image_id': str(row['image_id']),
            'caption': row['caption'],
            'display_order': row['display_order'],
            'created_at': row['created_at'].isoformat() + 'Z'
        }), 201)
        
    except Exception as e:
        logger.error(f"Gallery image upload error: {str(e)}", exc_info=True)
        return make_response(jsonify({
            'error': 'An error occurred while uploading image',
            'error_code': 'INTERNAL_ERROR'
        }), 500)


@events_bp.route('/admin/gallery/<image_id>', methods=['DELETE'])
@require_auth
@require_admin
def delete_gallery_image(image_id):
    """
    Delete gallery image (admin only).
    
    Request Headers:
        Authorization: Bearer {session_token}
    
    Response (204 No Content):
        (empty body)
    """
    try:
        db_manager = get_db_manager()
        
        # Get image path before deleting
        query = "SELECT image_path FROM gallery_images WHERE image_id = %(image_id)s"
        result = db_manager.execute_query(query, {'image_id': image_id})
        
        if result.rows:
            image_path = result.rows[0]['image_path']
            
            # Delete file
            if os.path.exists(image_path):
                os.remove(image_path)
            
            # Delete thumbnail if exists
            thumbnail_dir = current_app.config.get('THUMBNAIL_FOLDER', 'thumbnails')
            thumbnail_path = os.path.join(thumbnail_dir, f"{image_id}_thumb.jpg")
            if os.path.exists(thumbnail_path):
                os.remove(thumbnail_path)
        
        # Delete from database
        delete_query = "DELETE FROM gallery_images WHERE image_id = %(image_id)s"
        db_manager.execute_query(delete_query, {'image_id': image_id})
        
        logger.info(f"Admin {g.get('user_id')} deleted gallery image {image_id}")
        
        return make_response('', 204)
        
    except Exception as e:
        logger.error(f"Gallery image deletion error: {str(e)}", exc_info=True)
        return make_response(jsonify({
            'error': 'An error occurred while deleting image',
            'error_code': 'INTERNAL_ERROR'
        }), 500)
