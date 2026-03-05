"""
Statistics API endpoints.

Provides endpoints for user statistics and timeline data.
"""

from flask import Blueprint, request, jsonify, make_response, g
import logging

from core_module.api.middleware import require_auth


logger = logging.getLogger(__name__)
statistics_bp = Blueprint('statistics', __name__)

# Global service instance (will be set by init function)
_statistics_aggregator = None


def init_statistics_service(statistics_aggregator):
    """
    Initialize the statistics aggregator for this blueprint.
    
    Args:
        statistics_aggregator: StatisticsAggregator instance
    """
    global _statistics_aggregator
    _statistics_aggregator = statistics_aggregator
    logger.info("Statistics aggregator initialized for statistics blueprint")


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


@statistics_bp.route('/user', methods=['GET'])
@require_auth
def get_user_statistics():
    """
    Get comprehensive statistics for authenticated user.
    
    Request Headers:
        Authorization: Bearer {session_token}
    
    Response (200 OK):
        {
            "total_waste_kg": 125.5,
            "total_points": 2510,
            "total_submissions": 63,
            "current_milestone_progress": {
                "current_points": 2510,
                "next_milestone": 3000,
                "points_needed": 490,
                "progress_percentage": 83.67,
                "achieved_milestones": [
                    {
                        "milestone_id": "uuid",
                        "points_threshold": 500,
                        "reward_type": "certificate",
                        "achieved_at": "2024-01-10T14:20:00Z"
                    }
                ]
            },
            "submission_timeline": [
                {
                    "date": "2024-01",
                    "submission_count": 5,
                    "total_weight_kg": 10.5
                },
                {
                    "date": "2024-02",
                    "submission_count": 8,
                    "total_weight_kg": 16.0
                }
            ]
        }
    
    Response Time: <200ms (cached)
    Cache TTL: 5 minutes
    """
    try:
        user_id = g.get('user_id')
        
        if not user_id:
            return make_response(jsonify({
                'error': 'User ID not found in session',
                'error_code': 'AUTH-004'
            }), 401)
        
        aggregator = get_statistics_aggregator()
        
        # Get user statistics (cached for 5 minutes)
        stats = aggregator.get_user_statistics(user_id)
        
        # Format milestone progress
        milestone_progress = {
            'current_points': stats.current_milestone_progress.current_points,
            'next_milestone': stats.current_milestone_progress.next_milestone,
            'points_needed': stats.current_milestone_progress.points_needed,
            'progress_percentage': round(stats.current_milestone_progress.progress_percentage, 2),
            'achieved_milestones': []
        }
        
        # Get achievement dates for milestones
        for milestone in stats.current_milestone_progress.achieved_milestones:
            # Query achievement date
            achievement_query = """
                SELECT achieved_at
                FROM user_milestones
                WHERE user_id = %(user_id)s AND milestone_id = %(milestone_id)s
            """
            
            achievement_result = aggregator.db_manager.execute_query(
                achievement_query,
                {
                    'user_id': user_id,
                    'milestone_id': milestone.milestone_id
                }
            )
            
            achieved_at = None
            if achievement_result.rows:
                achieved_at = achievement_result.rows[0]['achieved_at'].isoformat() + 'Z'
            
            milestone_progress['achieved_milestones'].append({
                'milestone_id': milestone.milestone_id,
                'points_threshold': milestone.points_threshold,
                'reward_type': milestone.reward_type,
                'achieved_at': achieved_at
            })
        
        # Format timeline
        timeline = [
            {
                'date': point.date,
                'submission_count': point.submission_count,
                'total_weight_kg': float(point.total_weight_kg)
            }
            for point in stats.submission_timeline
        ]
        
        logger.info(f"Retrieved statistics for user {user_id}")
        
        return make_response(jsonify({
            'total_waste_kg': float(stats.total_waste_kg),
            'total_points': stats.total_points,
            'total_submissions': stats.total_submissions,
            'current_milestone_progress': milestone_progress,
            'submission_timeline': timeline
        }), 200)
        
    except Exception as e:
        logger.error(f"User statistics retrieval error: {str(e)}", exc_info=True)
        return make_response(jsonify({
            'error': 'An error occurred while retrieving statistics',
            'error_code': 'INTERNAL_ERROR'
        }), 500)
