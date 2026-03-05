"""
Notifications API endpoints.

Provides endpoints for retrieving notifications, marking as read,
and getting unread counts.
"""

from flask import Blueprint, request, jsonify, make_response, g
from datetime import datetime
import logging
from typing import Optional

from core_module.api.middleware import require_auth


logger = logging.getLogger(__name__)
notifications_bp = Blueprint('notifications', __name__)

# Global service instance (will be set by init function)
_notification_service = None


def init_notification_service(notification_service):
    """
    Initialize the notification service for this blueprint.
    
    Args:
        notification_service: NotificationService instance
    """
    global _notification_service
    _notification_service = notification_service
    logger.info("Notification service initialized for notifications blueprint")


def get_notification_service():
    """
    Get the notification service instance.
    
    Returns:
        NotificationService instance
        
    Raises:
        RuntimeError: If notification service not initialized
    """
    if _notification_service is None:
        raise RuntimeError("Notification service not initialized")
    return _notification_service


@notifications_bp.route('', methods=['GET'])
@require_auth
def get_notifications():
    """
    Get paginated notifications for authenticated user.
    
    Request Headers:
        Authorization: Bearer {session_token}
    
    Query Parameters:
        - page (optional): Page number (default: 1)
        - page_size (optional): Items per page (default: 20, max: 50)
        - unread_only (optional): Filter unread only (default: false)
    
    Response (200 OK):
        {
            "notifications": [
                {
                    "notification_id": "uuid",
                    "notification_type": "milestone_achieved",
                    "message": "Congratulations! You've reached 500 points!",
                    "metadata": {
                        "milestone_points": 500,
                        "certificate_id": "uuid"
                    },
                    "is_read": false,
                    "created_at": "2024-01-15T10:30:00Z"
                }
            ],
            "unread_count": 3,
            "page": 1,
            "page_size": 20,
            "total_count": 25
        }
    
    Rate Limit: 100 requests per hour
    """
    try:
        user_id = g.get('user_id')
        
        if not user_id:
            return make_response(jsonify({
                'error': 'User ID not found in session',
                'error_code': 'AUTH-004'
            }), 401)
        
        # Parse query parameters
        page = request.args.get('page', 1, type=int)
        page_size = request.args.get('page_size', 20, type=int)
        unread_only = request.args.get('unread_only', 'false').lower() == 'true'
        
        # Validate parameters
        if page < 1:
            return make_response(jsonify({
                'error': 'Page must be >= 1',
                'error_code': 'INVALID_PARAMETER'
            }), 400)
        
        if page_size < 1 or page_size > 50:
            return make_response(jsonify({
                'error': 'Page size must be between 1 and 50',
                'error_code': 'INVALID_PARAMETER'
            }), 400)
        
        notification_service = get_notification_service()
        
        # Get notifications
        notifications = notification_service.get_user_notifications(
            user_id=user_id,
            page=page,
            page_size=page_size,
            unread_only=unread_only
        )
        
        # Get unread count
        unread_count = notification_service.get_unread_count(user_id)
        
        # Get total count for pagination
        count_query = """
            SELECT COUNT(*) as count
            FROM notifications
            WHERE user_id = %(user_id)s
        """
        
        if unread_only:
            count_query += " AND is_read = FALSE"
        
        count_result = notification_service.db_manager.execute_query(
            count_query,
            {'user_id': user_id}
        )
        
        total_count = count_result.rows[0]['count'] if count_result.rows else 0
        
        # Format notifications for response
        notifications_data = [
            {
                'notification_id': notif.notification_id,
                'notification_type': notif.notification_type.value,
                'message': notif.message,
                'metadata': notif.metadata,
                'is_read': notif.is_read,
                'created_at': notif.created_at.isoformat() + 'Z'
            }
            for notif in notifications
        ]
        
        logger.info(
            f"Retrieved {len(notifications)} notifications for user {user_id} "
            f"(page {page}, unread_only={unread_only})"
        )
        
        return make_response(jsonify({
            'notifications': notifications_data,
            'unread_count': unread_count,
            'page': page,
            'page_size': page_size,
            'total_count': total_count
        }), 200)
        
    except ValueError as e:
        logger.warning(f"Invalid parameter: {str(e)}")
        return make_response(jsonify({
            'error': str(e),
            'error_code': 'INVALID_PARAMETER'
        }), 400)
    except Exception as e:
        logger.error(f"Notifications retrieval error: {str(e)}", exc_info=True)
        return make_response(jsonify({
            'error': 'An error occurred while retrieving notifications',
            'error_code': 'INTERNAL_ERROR'
        }), 500)


@notifications_bp.route('/<notification_id>/read', methods=['PUT'])
@require_auth
def mark_notification_read(notification_id):
    """
    Mark notification as read.
    
    Request Headers:
        Authorization: Bearer {session_token}
    
    Response (200 OK):
        {
            "notification_id": "uuid",
            "is_read": true,
            "read_at": "2024-01-15T11:00:00Z"
        }
    
    Response (404 Not Found):
        {
            "error": "Notification not found",
            "error_code": "NOTIF-001"
        }
    
    Rate Limit: 100 requests per hour
    """
    try:
        user_id = g.get('user_id')
        
        if not user_id:
            return make_response(jsonify({
                'error': 'User ID not found in session',
                'error_code': 'AUTH-004'
            }), 401)
        
        notification_service = get_notification_service()
        
        # Verify notification belongs to user before marking as read
        verify_query = """
            SELECT notification_id, user_id, is_read
            FROM notifications
            WHERE notification_id = %(notification_id)s
        """
        
        verify_result = notification_service.db_manager.execute_query(
            verify_query,
            {'notification_id': notification_id}
        )
        
        if not verify_result.rows:
            logger.warning(f"Notification {notification_id} not found")
            return make_response(jsonify({
                'error': 'Notification not found',
                'error_code': 'NOTIF-001'
            }), 404)
        
        notification_row = verify_result.rows[0]
        
        # Verify ownership
        if str(notification_row['user_id']) != user_id:
            logger.warning(
                f"User {user_id} attempted to access notification {notification_id} "
                f"belonging to user {notification_row['user_id']}"
            )
            return make_response(jsonify({
                'error': 'Access denied',
                'error_code': 'NOTIF-002'
            }), 403)
        
        # Mark as read
        notification_service.mark_as_read(notification_id)
        
        # Get updated notification to return read_at timestamp
        updated_query = """
            SELECT notification_id, is_read, read_at
            FROM notifications
            WHERE notification_id = %(notification_id)s
        """
        
        updated_result = notification_service.db_manager.execute_query(
            updated_query,
            {'notification_id': notification_id}
        )
        
        updated_row = updated_result.rows[0]
        
        logger.info(f"Marked notification {notification_id} as read for user {user_id}")
        
        response_data = {
            'notification_id': str(updated_row['notification_id']),
            'is_read': updated_row['is_read']
        }
        
        if updated_row['read_at']:
            response_data['read_at'] = updated_row['read_at'].isoformat() + 'Z'
        
        return make_response(jsonify(response_data), 200)
        
    except ValueError as e:
        logger.warning(f"Invalid parameter: {str(e)}")
        return make_response(jsonify({
            'error': str(e),
            'error_code': 'INVALID_PARAMETER'
        }), 400)
    except Exception as e:
        logger.error(f"Mark as read error: {str(e)}", exc_info=True)
        return make_response(jsonify({
            'error': 'An error occurred while marking notification as read',
            'error_code': 'INTERNAL_ERROR'
        }), 500)
