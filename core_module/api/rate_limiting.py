"""
Rate limiting configuration for API endpoints.

Provides rate limiting rules for different endpoint categories to prevent abuse
and ensure fair resource allocation.
"""

from typing import Dict, List
from dataclasses import dataclass


@dataclass
class RateLimitRule:
    """
    Rate limit rule configuration.
    
    Attributes:
        requests: Number of requests allowed
        period: Time period in seconds
        scope: Scope of the limit ('user', 'ip', 'global')
    """
    requests: int
    period: int  # seconds
    scope: str = 'user'  # 'user', 'ip', or 'global'
    
    def to_limiter_string(self) -> str:
        """
        Convert to Flask-Limiter format string.
        
        Returns:
            Rate limit string (e.g., "100 per hour")
        """
        if self.period == 3600:
            return f"{self.requests} per hour"
        elif self.period == 60:
            return f"{self.requests} per minute"
        elif self.period == 86400:
            return f"{self.requests} per day"
        else:
            return f"{self.requests} per {self.period} seconds"


# Rate limiting configuration for different endpoint categories
RATE_LIMITS: Dict[str, RateLimitRule] = {
    # User endpoints - standard rate limits
    'points_balance': RateLimitRule(requests=100, period=3600, scope='user'),
    'points_history': RateLimitRule(requests=100, period=3600, scope='user'),
    'milestone_progress': RateLimitRule(requests=100, period=3600, scope='user'),
    'certificate_download': RateLimitRule(requests=20, period=3600, scope='user'),
    
    # Notification endpoints
    'notifications_list': RateLimitRule(requests=100, period=3600, scope='user'),
    'notification_mark_read': RateLimitRule(requests=100, period=3600, scope='user'),
    
    # Collection center endpoints
    'collection_centers_list': RateLimitRule(requests=100, period=3600, scope='user'),
    
    # Submission endpoints - stricter limits
    'submission_create': RateLimitRule(requests=10, period=3600, scope='user'),
    'submission_get': RateLimitRule(requests=50, period=3600, scope='user'),
    
    # Report generation endpoints
    'report_generate': RateLimitRule(requests=20, period=3600, scope='user'),
    
    # Statistics endpoints
    'statistics_user': RateLimitRule(requests=100, period=3600, scope='user'),
    
    # Events and gallery endpoints
    'events_list': RateLimitRule(requests=100, period=3600, scope='ip'),
    'gallery_list': RateLimitRule(requests=100, period=3600, scope='ip'),
    'gallery_image': RateLimitRule(requests=200, period=3600, scope='ip'),
    'gallery_thumbnail': RateLimitRule(requests=300, period=3600, scope='ip'),
    
    # Admin endpoints - higher limits
    'admin_statistics': RateLimitRule(requests=1000, period=3600, scope='user'),
    'admin_engagement': RateLimitRule(requests=1000, period=3600, scope='user'),
    'admin_collection_center_create': RateLimitRule(requests=1000, period=3600, scope='user'),
    'admin_collection_center_update': RateLimitRule(requests=1000, period=3600, scope='user'),
    'admin_collection_center_delete': RateLimitRule(requests=1000, period=3600, scope='user'),
    'admin_collection_center_bulk_import': RateLimitRule(requests=100, period=3600, scope='user'),
    'admin_event_create': RateLimitRule(requests=1000, period=3600, scope='user'),
    'admin_event_update': RateLimitRule(requests=1000, period=3600, scope='user'),
    'admin_event_delete': RateLimitRule(requests=1000, period=3600, scope='user'),
    'admin_gallery_upload': RateLimitRule(requests=500, period=3600, scope='user'),
    'admin_gallery_delete': RateLimitRule(requests=1000, period=3600, scope='user'),
}


def get_rate_limit(endpoint_key: str) -> str:
    """
    Get rate limit string for an endpoint.
    
    Args:
        endpoint_key: Key identifying the endpoint
        
    Returns:
        Rate limit string in Flask-Limiter format
    """
    rule = RATE_LIMITS.get(endpoint_key)
    if rule:
        return rule.to_limiter_string()
    
    # Default rate limit if not specified
    return "100 per hour"


def get_rate_limit_headers(endpoint_key: str, remaining: int, reset_time: int) -> Dict[str, str]:
    """
    Generate rate limit headers for response.
    
    Args:
        endpoint_key: Key identifying the endpoint
        remaining: Number of requests remaining
        reset_time: Unix timestamp when limit resets
        
    Returns:
        Dictionary of rate limit headers
    """
    rule = RATE_LIMITS.get(endpoint_key)
    if not rule:
        rule = RateLimitRule(requests=100, period=3600)
    
    return {
        'X-RateLimit-Limit': str(rule.requests),
        'X-RateLimit-Remaining': str(remaining),
        'X-RateLimit-Reset': str(reset_time)
    }


# Endpoint to rate limit key mapping
ENDPOINT_RATE_LIMIT_MAP = {
    # Points endpoints
    'points.get_balance': 'points_balance',
    'points.get_history': 'points_history',
    'points.get_milestone_progress': 'milestone_progress',
    'points.download_certificate': 'certificate_download',
    
    # Notification endpoints
    'notifications.get_notifications': 'notifications_list',
    'notifications.mark_notification_read': 'notification_mark_read',
    
    # Collection center endpoints
    'collection_centers.get_collection_centers': 'collection_centers_list',
    'collection_centers.create_collection_center': 'admin_collection_center_create',
    'collection_centers.update_collection_center': 'admin_collection_center_update',
    'collection_centers.delete_collection_center': 'admin_collection_center_delete',
    'collection_centers.bulk_import_centers': 'admin_collection_center_bulk_import',
    
    # Submission endpoints
    'submissions.create_submission': 'submission_create',
    'submissions.get_submission': 'submission_get',
    
    # Report endpoints
    'reports.generate_submission_report': 'report_generate',
    
    # Statistics endpoints
    'statistics.get_user_statistics': 'statistics_user',
    
    # Events endpoints
    'events.get_events': 'events_list',
    'events.create_event': 'admin_event_create',
    'events.update_event': 'admin_event_update',
    'events.delete_event': 'admin_event_delete',
    
    # Gallery endpoints
    'events.get_gallery_images': 'gallery_list',
    'events.get_gallery_image': 'gallery_image',
    'events.get_gallery_thumbnail': 'gallery_thumbnail',
    'events.upload_gallery_image': 'admin_gallery_upload',
    'events.delete_gallery_image': 'admin_gallery_delete',
    
    # Admin endpoints
    'admin.get_platform_statistics': 'admin_statistics',
    'admin.get_engagement_metrics': 'admin_engagement',
}


def apply_rate_limits(app, limiter):
    """
    Apply rate limits to Flask application using Flask-Limiter.
    
    Args:
        app: Flask application instance
        limiter: Flask-Limiter instance
        
    Example:
        from flask_limiter import Limiter
        from flask_limiter.util import get_remote_address
        
        limiter = Limiter(
            app,
            key_func=get_remote_address,
            default_limits=["200 per day", "50 per hour"]
        )
        
        apply_rate_limits(app, limiter)
    """
    # Apply rate limits to each endpoint
    for endpoint, rate_limit_key in ENDPOINT_RATE_LIMIT_MAP.items():
        rate_limit = get_rate_limit(rate_limit_key)
        
        # Apply limit to endpoint
        try:
            limiter.limit(rate_limit)(app.view_functions[endpoint])
        except KeyError:
            # Endpoint not registered yet, will be applied when registered
            pass


def setup_rate_limiting(app):
    """
    Setup rate limiting for Flask application.
    
    Args:
        app: Flask application instance
        
    Returns:
        Configured Flask-Limiter instance
    """
    try:
        from flask_limiter import Limiter
        from flask_limiter.util import get_remote_address
        
        # Create limiter instance
        limiter = Limiter(
            app=app,
            key_func=get_remote_address,
            default_limits=["200 per day", "50 per hour"],
            storage_uri=app.config.get('RATELIMIT_STORAGE_URL', 'memory://'),
            strategy='fixed-window'
        )
        
        # Apply rate limits
        apply_rate_limits(app, limiter)
        
        return limiter
        
    except ImportError:
        # Flask-Limiter not installed, return None
        import logging
        logger = logging.getLogger(__name__)
        logger.warning("Flask-Limiter not installed. Rate limiting disabled.")
        return None
