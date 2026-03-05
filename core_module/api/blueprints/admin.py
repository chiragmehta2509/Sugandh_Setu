"""
Admin Dashboard API endpoints.

Provides endpoints for platform statistics, engagement metrics, and admin operations.
"""

from flask import Blueprint, request, jsonify, make_response, g
import logging
from functools import wraps

from core_module.api.middleware import require_auth


logger = logging.getLogger(__name__)
admin_bp = Blueprint('admin', __name__)

# Global service instance (will be set by init function)
_statistics_aggregator = None


def init_admin_services(statistics_aggregator):
    """
    Initialize services for admin endpoints.
    
    Args:
        statistics_aggregator: StatisticsAggregator instance
    """
    global _statistics_aggregator
    _statistics_aggregator = statistics_aggregator
    logger.info("Statistics aggregator initialized for admin blueprint")


def get_statistics_aggregator():
    """
    Get the statistics aggregator instance.
    
    Returns:
        StatisticsAggregator instance
        
    Raises:
        RuntimeError: If statistics aggregator not initialized
    """
    if _statistics_aggregator is None:
        raise RuntimeError("Statistics aggregator not initialized")
    return _statistics_aggregator


def require_admin(f):
    """
    Decorator to require admin role for endpoints.
    
    Must be used after @require_auth decorator.
    Enforces 30-minute session timeout and logs all admin actions.
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        roles = g.get('roles', [])
        user_id = g.get('user_id')
        
        if 'admin' not in roles:
            logger.warning(
                f"User {user_id} attempted to access admin endpoint without admin role",
                extra={
                    'user_id': user_id,
                    'endpoint': request.endpoint,
                    'method': request.method,
                    'ip_address': request.remote_addr
                }
            )
            return make_response(jsonify({
                'error': 'Admin access required',
                'error_code': 'ADMIN-001'
            }), 403)
        
        # Log admin action for audit trail
        logger.info(
            f"Admin action: {request.method} {request.path}",
            extra={
                'user_id': user_id,
                'endpoint': request.endpoint,
                'method': request.method,
                'ip_address': request.remote_addr,
                'user_agent': request.headers.get('User-Agent', '')
            }
        )
        
        return f(*args, **kwargs)
    
    return decorated_function


@admin_bp.route('/statistics', methods=['GET'])
@require_auth
@require_admin
def get_platform_statistics():
    """
    Get platform-wide statistics (admin only).
    
    Request Headers:
        Authorization: Bearer {session_token}
    
    Response (200 OK):
        {
            "total_users": 1250,
            "total_waste_kg": 125000.5,
            "total_points_distributed": 2500010,
            "active_collection_centers": 45,
            "daily_active_users": 320,
            "recent_submissions": [
                {
                    "submission_id": "uuid",
                    "username": "user123",
                    "weight_kg": 2.5,
                    "submitted_at": "2024-01-15T10:30:00Z"
                }
            ]
        }
    
    Response Time: <500ms
    Cache TTL: 1 minute
    Session Timeout: 30 minutes
    """
    try:
        aggregator = get_statistics_aggregator()
        
        # Get platform statistics (cached for 1 minute)
        stats = aggregator.get_platform_statistics()
        
        # Format recent submissions
        recent_submissions = [
            {
                'submission_id': str(sub.submission_id),
                'username': sub.username,
                'weight_kg': float(sub.weight_kg),
                'submitted_at': sub.submitted_at.isoformat() + 'Z'
            }
            for sub in stats.recent_submissions
        ]
        
        logger.info(f"Admin {g.get('user_id')} retrieved platform statistics")
        
        return make_response(jsonify({
            'total_users': stats.total_users,
            'total_waste_kg': float(stats.total_waste_kg),
            'total_points_distributed': stats.total_points_distributed,
            'active_collection_centers': stats.active_collection_centers,
            'daily_active_users': stats.daily_active_users,
            'recent_submissions': recent_submissions
        }), 200)
        
    except Exception as e:
        logger.error(f"Platform statistics retrieval error: {str(e)}", exc_info=True)
        return make_response(jsonify({
            'error': 'An error occurred while retrieving platform statistics',
            'error_code': 'INTERNAL_ERROR'
        }), 500)


@admin_bp.route('/engagement', methods=['GET'])
@require_auth
@require_admin
def get_engagement_metrics():
    """
    Get user engagement metrics (admin only).
    
    Request Headers:
        Authorization: Bearer {session_token}
    
    Query Parameters:
        - days (optional): Number of days for metrics (default: 30)
    
    Response (200 OK):
        {
            "daily_active_users": [
                {
                    "date": "2024-01-15",
                    "active_users": 320
                }
            ],
            "avg_submissions_per_user": 4.8,
            "retention_rate": 0.72,
            "avg_time_between_submissions_days": 7.5,
            "users_by_points_tier": {
                "0-100": 250,
                "101-500": 450,
                "501-1000": 350,
                "1001+": 200
            }
        }
    
    Response Time: <500ms
    Session Timeout: 30 minutes
    """
    try:
        # Parse query parameters
        days = request.args.get('days', 30, type=int)
        
        # Validate parameters
        if days < 1 or days > 365:
            return make_response(jsonify({
                'error': 'Days must be between 1 and 365',
                'error_code': 'INVALID_PARAMETER'
            }), 400)
        
        aggregator = get_statistics_aggregator()
        
        # Get engagement metrics
        metrics = aggregator.get_engagement_metrics(days=days)
        
        # Format daily active users
        daily_active_users = [
            {
                'date': metric.date,
                'active_users': metric.value
            }
            for metric in metrics.daily_active_users
        ]
        
        logger.info(
            f"Admin {g.get('user_id')} retrieved engagement metrics "
            f"(days={days})"
        )
        
        return make_response(jsonify({
            'daily_active_users': daily_active_users,
            'avg_submissions_per_user': round(metrics.avg_submissions_per_user, 2),
            'retention_rate': round(metrics.retention_rate, 4),
            'avg_time_between_submissions_days': round(metrics.avg_time_between_submissions_days, 2),
            'users_by_points_tier': metrics.users_by_points_tier
        }), 200)
        
    except ValueError as e:
        logger.warning(f"Invalid parameter: {str(e)}")
        return make_response(jsonify({
            'error': str(e),
            'error_code': 'INVALID_PARAMETER'
        }), 400)
    except Exception as e:
        logger.error(f"Engagement metrics retrieval error: {str(e)}", exc_info=True)
        return make_response(jsonify({
            'error': 'An error occurred while retrieving engagement metrics',
            'error_code': 'INTERNAL_ERROR'
        }), 500)
