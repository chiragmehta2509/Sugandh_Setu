"""
Statistics Aggregator for calculating user and platform statistics.

This module handles:
- User statistics (total waste, points, submissions, timeline)
- Platform statistics (total users, waste collected, points distributed)
- User engagement metrics (DAU, retention rate, submission frequency)
- Redis caching (user stats: 5 min TTL, platform stats: 1 min TTL)
- 12-month submission timeline for charts
"""

import logging
import json
from dataclasses import dataclass, asdict
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional

from core_module.database.manager import DatabaseManager
from core_module.rewards.points_engine import MilestoneProgress


logger = logging.getLogger(__name__)


# Constants
USER_STATS_CACHE_TTL = 300  # 5 minutes
PLATFORM_STATS_CACHE_TTL = 60  # 1 minute
TIMELINE_MONTHS = 12


# Data models
@dataclass
class TimelinePoint:
    """Represents a point in the submission timeline."""
    date: str  # YYYY-MM format
    submission_count: int
    total_weight_kg: float


@dataclass
class RecentSubmission:
    """Represents a recent submission for admin dashboard."""
    submission_id: str
    username: str
    weight_kg: float
    submitted_at: datetime


@dataclass
class DailyMetric:
    """Represents a daily metric data point."""
    date: str  # YYYY-MM-DD format
    value: int


@dataclass
class UserStatistics:
    """Comprehensive statistics for a user."""
    total_waste_kg: float
    total_points: int
    total_submissions: int
    current_milestone_progress: MilestoneProgress
    submission_timeline: List[TimelinePoint]


@dataclass
class PlatformStatistics:
    """Platform-wide statistics for admin dashboard."""
    total_users: int
    total_waste_kg: float
    total_points_distributed: int
    active_collection_centers: int
    recent_submissions: List[RecentSubmission]
    daily_active_users: int


@dataclass
class EngagementMetrics:
    """User engagement metrics for admin dashboard."""
    daily_active_users: List[DailyMetric]
    avg_submissions_per_user: float
    retention_rate: float
    avg_time_between_submissions_days: float
    users_by_points_tier: Dict[str, int]


class CacheService:
    """
    Simple in-memory cache service for statistics.
    
    In production, this would integrate with Redis.
    For now, we use a simple dict-based cache with TTL tracking.
    """
    
    def __init__(self):
        """Initialize cache service."""
        self._cache = {}
        self._ttl = {}
        logger.info("CacheService initialized (in-memory implementation)")
    
    def get(self, key: str) -> Optional[str]:
        """
        Get value from cache.
        
        Args:
            key: Cache key
            
        Returns:
            Cached value as JSON string, or None if not found or expired
        """
        if key not in self._cache:
            return None
        
        # Check TTL
        if key in self._ttl:
            if datetime.utcnow().timestamp() > self._ttl[key]:
                # Expired
                del self._cache[key]
                del self._ttl[key]
                return None
        
        return self._cache[key]
    
    def set(self, key: str, value: str, ttl_seconds: int) -> None:
        """
        Set value in cache with TTL.
        
        Args:
            key: Cache key
            value: Value to cache (JSON string)
            ttl_seconds: Time to live in seconds
        """
        self._cache[key] = value
        self._ttl[key] = datetime.utcnow().timestamp() + ttl_seconds
    
    def delete(self, key: str) -> None:
        """
        Delete value from cache.
        
        Args:
            key: Cache key
        """
        if key in self._cache:
            del self._cache[key]
        if key in self._ttl:
            del self._ttl[key]
    
    def clear(self) -> None:
        """Clear all cached values."""
        self._cache.clear()
        self._ttl.clear()


class StatisticsAggregator:
    """
    Statistics Aggregator for calculating user and platform statistics.
    
    Responsibilities:
    - Calculate user statistics (total waste, points, submissions, timeline)
    - Calculate platform statistics (total users, waste collected, points distributed)
    - Calculate user engagement metrics (DAU, retention rate, submission frequency)
    - Cache statistics with appropriate TTL (user: 5 min, platform: 1 min)
    - Support date range filtering
    - Generate timeline charts for 12-month submission history
    """
    
    def __init__(self, db_manager: DatabaseManager, cache_service: Optional[CacheService] = None):
        """
        Initialize statistics aggregator.
        
        Args:
            db_manager: DatabaseManager instance for database operations
            cache_service: Optional CacheService for caching (creates default if None)
        """
        self.db_manager = db_manager
        self.cache_service = cache_service or CacheService()
        logger.info("StatisticsAggregator initialized")
    
    def get_user_statistics(self, user_id: str) -> UserStatistics:
        """
        Get comprehensive statistics for user.
        
        Includes total waste, points, submissions, milestone progress, and 12-month timeline.
        Results are cached for 5 minutes.
        
        Args:
            user_id: User UUID
            
        Returns:
            UserStatistics object with comprehensive user statistics
        """
        # Check cache
        cache_key = f"user_stats:{user_id}"
        cached = self.cache_service.get(cache_key)
        
        if cached:
            logger.debug(f"Cache hit for user statistics: {user_id}")
            cached_data = json.loads(cached)
            
            # Reconstruct MilestoneProgress
            milestone_data = cached_data['current_milestone_progress']
            milestone_progress = MilestoneProgress(
                current_points=milestone_data['current_points'],
                next_milestone=milestone_data['next_milestone'],
                points_needed=milestone_data['points_needed'],
                progress_percentage=milestone_data['progress_percentage'],
                achieved_milestones=[]  # Simplified for cache
            )
            
            # Reconstruct TimelinePoints
            timeline = [
                TimelinePoint(**point)
                for point in cached_data['submission_timeline']
            ]
            
            return UserStatistics(
                total_waste_kg=cached_data['total_waste_kg'],
                total_points=cached_data['total_points'],
                total_submissions=cached_data['total_submissions'],
                current_milestone_progress=milestone_progress,
                submission_timeline=timeline
            )
        
        # Query database for user statistics
        stats_query = """
            SELECT 
                COALESCE(SUM(weight_kg), 0) as total_waste_kg,
                COUNT(*) as total_submissions
            FROM submissions
            WHERE user_id = %(user_id)s
        """
        
        stats_result = self.db_manager.execute_query(
            stats_query,
            {'user_id': user_id}
        )
        
        if stats_result.rows:
            total_waste_kg = float(stats_result.rows[0]['total_waste_kg'])
            total_submissions = stats_result.rows[0]['total_submissions']
        else:
            total_waste_kg = 0.0
            total_submissions = 0
        
        # Get total points from points_transactions
        points_query = """
            SELECT COALESCE(SUM(points_awarded), 0) as total_points
            FROM points_transactions
            WHERE user_id = %(user_id)s
        """
        
        points_result = self.db_manager.execute_query(
            points_query,
            {'user_id': user_id}
        )
        
        total_points = points_result.rows[0]['total_points'] if points_result.rows else 0
        
        # Get milestone progress (simplified - would normally use PointsEngine)
        milestone_progress = self._get_milestone_progress_simple(user_id, total_points)
        
        # Get submission timeline
        submission_timeline = self.get_submission_timeline(user_id, TIMELINE_MONTHS)
        
        logger.info(
            f"Retrieved user statistics for {user_id}: "
            f"{total_waste_kg:.2f} kg, {total_points} points, {total_submissions} submissions"
        )
        
        user_stats = UserStatistics(
            total_waste_kg=total_waste_kg,
            total_points=total_points,
            total_submissions=total_submissions,
            current_milestone_progress=milestone_progress,
            submission_timeline=submission_timeline
        )
        
        # Cache results
        cache_data = {
            'total_waste_kg': total_waste_kg,
            'total_points': total_points,
            'total_submissions': total_submissions,
            'current_milestone_progress': {
                'current_points': milestone_progress.current_points,
                'next_milestone': milestone_progress.next_milestone,
                'points_needed': milestone_progress.points_needed,
                'progress_percentage': milestone_progress.progress_percentage,
                'achieved_milestones': []
            },
            'submission_timeline': [asdict(point) for point in submission_timeline]
        }
        self.cache_service.set(cache_key, json.dumps(cache_data), USER_STATS_CACHE_TTL)
        
        return user_stats
    
    def get_platform_statistics(self) -> PlatformStatistics:
        """
        Get platform-wide statistics (admin only).
        
        Includes total users, waste collected, points distributed, active collection centers,
        recent submissions, and daily active users.
        Results are cached for 1 minute.
        
        Returns:
            PlatformStatistics object with platform-wide statistics
        """
        # Check cache
        cache_key = "platform_stats"
        cached = self.cache_service.get(cache_key)
        
        if cached:
            logger.debug("Cache hit for platform statistics")
            cached_data = json.loads(cached)
            
            # Reconstruct RecentSubmissions
            recent_submissions = [
                RecentSubmission(
                    submission_id=sub['submission_id'],
                    username=sub['username'],
                    weight_kg=sub['weight_kg'],
                    submitted_at=datetime.fromisoformat(sub['submitted_at'])
                )
                for sub in cached_data['recent_submissions']
            ]
            
            return PlatformStatistics(
                total_users=cached_data['total_users'],
                total_waste_kg=cached_data['total_waste_kg'],
                total_points_distributed=cached_data['total_points_distributed'],
                active_collection_centers=cached_data['active_collection_centers'],
                recent_submissions=recent_submissions,
                daily_active_users=cached_data['daily_active_users']
            )
        
        # Query database for platform statistics
        
        # Total users
        users_query = "SELECT COUNT(*) as total_users FROM users"
        users_result = self.db_manager.execute_query(users_query)
        total_users = users_result.rows[0]['total_users'] if users_result.rows else 0
        
        # Total waste collected
        waste_query = "SELECT COALESCE(SUM(weight_kg), 0) as total_waste_kg FROM submissions"
        waste_result = self.db_manager.execute_query(waste_query)
        total_waste_kg = float(waste_result.rows[0]['total_waste_kg']) if waste_result.rows else 0.0
        
        # Total points distributed
        points_query = "SELECT COALESCE(SUM(points_awarded), 0) as total_points FROM points_transactions"
        points_result = self.db_manager.execute_query(points_query)
        total_points_distributed = points_result.rows[0]['total_points'] if points_result.rows else 0
        
        # Active collection centers
        centers_query = "SELECT COUNT(*) as active_centers FROM collection_centers"
        centers_result = self.db_manager.execute_query(centers_query)
        active_collection_centers = centers_result.rows[0]['active_centers'] if centers_result.rows else 0
        
        # Recent submissions (10 most recent)
        recent_query = """
            SELECT 
                s.submission_id,
                u.name as username,
                s.weight_kg,
                s.created_at as submitted_at
            FROM submissions s
            JOIN users u ON s.user_id = u.user_id
            ORDER BY s.created_at DESC
            LIMIT 10
        """
        recent_result = self.db_manager.execute_query(recent_query)
        
        recent_submissions = [
            RecentSubmission(
                submission_id=str(row['submission_id']),
                username=row['username'],
                weight_kg=float(row['weight_kg']),
                submitted_at=row['submitted_at']
            )
            for row in recent_result.rows
        ]
        
        # Daily active users (today)
        dau_query = """
            SELECT COUNT(DISTINCT user_id) as dau
            FROM submissions
            WHERE created_at >= CURRENT_DATE
        """
        dau_result = self.db_manager.execute_query(dau_query)
        daily_active_users = dau_result.rows[0]['dau'] if dau_result.rows else 0
        
        logger.info(
            f"Retrieved platform statistics: "
            f"{total_users} users, {total_waste_kg:.2f} kg, {total_points_distributed} points"
        )
        
        platform_stats = PlatformStatistics(
            total_users=total_users,
            total_waste_kg=total_waste_kg,
            total_points_distributed=total_points_distributed,
            active_collection_centers=active_collection_centers,
            recent_submissions=recent_submissions,
            daily_active_users=daily_active_users
        )
        
        # Cache results
        cache_data = {
            'total_users': total_users,
            'total_waste_kg': total_waste_kg,
            'total_points_distributed': total_points_distributed,
            'active_collection_centers': active_collection_centers,
            'recent_submissions': [
                {
                    'submission_id': sub.submission_id,
                    'username': sub.username,
                    'weight_kg': sub.weight_kg,
                    'submitted_at': sub.submitted_at.isoformat()
                }
                for sub in recent_submissions
            ],
            'daily_active_users': daily_active_users
        }
        self.cache_service.set(cache_key, json.dumps(cache_data), PLATFORM_STATS_CACHE_TTL)
        
        return platform_stats
    
    def get_engagement_metrics(self, days: int = 30) -> EngagementMetrics:
        """
        Get user engagement metrics (admin only).
        
        Includes daily active users, average submissions per user, retention rate,
        average time between submissions, and users by points tier.
        
        Args:
            days: Number of days to analyze (default: 30)
            
        Returns:
            EngagementMetrics object with user engagement metrics
        """
        # Daily active users for the past N days
        dau_query = """
            SELECT 
                DATE(created_at) as date,
                COUNT(DISTINCT user_id) as dau
            FROM submissions
            WHERE created_at >= CURRENT_DATE - INTERVAL '%(days)s days'
            GROUP BY DATE(created_at)
            ORDER BY date DESC
        """
        
        dau_result = self.db_manager.execute_query(
            dau_query,
            {'days': days}
        )
        
        daily_active_users = [
            DailyMetric(
                date=row['date'].strftime('%Y-%m-%d'),
                value=row['dau']
            )
            for row in dau_result.rows
        ]
        
        # Average submissions per user
        avg_submissions_query = """
            SELECT 
                COALESCE(AVG(submission_count), 0) as avg_submissions
            FROM (
                SELECT user_id, COUNT(*) as submission_count
                FROM submissions
                GROUP BY user_id
            ) user_submissions
        """
        
        avg_submissions_result = self.db_manager.execute_query(avg_submissions_query)
        avg_submissions_per_user = float(avg_submissions_result.rows[0]['avg_submissions']) if avg_submissions_result.rows else 0.0
        
        # Retention rate (users who submitted in last 30 days / total users)
        retention_query = """
            SELECT 
                COUNT(DISTINCT CASE WHEN s.created_at >= CURRENT_DATE - INTERVAL '30 days' 
                    THEN s.user_id END) as active_users,
                COUNT(DISTINCT u.user_id) as total_users
            FROM users u
            LEFT JOIN submissions s ON u.user_id = s.user_id
        """
        
        retention_result = self.db_manager.execute_query(retention_query)
        
        if retention_result.rows and retention_result.rows[0]['total_users'] > 0:
            active_users = retention_result.rows[0]['active_users']
            total_users = retention_result.rows[0]['total_users']
            retention_rate = (active_users / total_users) * 100.0
        else:
            retention_rate = 0.0
        
        # Average time between submissions per user
        avg_time_query = """
            SELECT 
                COALESCE(AVG(avg_days_between), 0) as avg_time_between
            FROM (
                SELECT 
                    user_id,
                    AVG(EXTRACT(EPOCH FROM (created_at - LAG(created_at) OVER (PARTITION BY user_id ORDER BY created_at))) / 86400) as avg_days_between
                FROM submissions
                GROUP BY user_id
                HAVING COUNT(*) > 1
            ) user_intervals
        """
        
        avg_time_result = self.db_manager.execute_query(avg_time_query)
        avg_time_between_submissions_days = float(avg_time_result.rows[0]['avg_time_between']) if avg_time_result.rows else 0.0
        
        # Users by points tier
        tiers_query = """
            SELECT 
                CASE 
                    WHEN total_points >= 1000 THEN '1000+'
                    WHEN total_points >= 500 THEN '500-999'
                    WHEN total_points >= 100 THEN '100-499'
                    ELSE '0-99'
                END as tier,
                COUNT(*) as user_count
            FROM (
                SELECT 
                    user_id,
                    COALESCE(SUM(points_awarded), 0) as total_points
                FROM points_transactions
                GROUP BY user_id
            ) user_points
            GROUP BY tier
            ORDER BY tier DESC
        """
        
        tiers_result = self.db_manager.execute_query(tiers_query)
        
        users_by_points_tier = {
            row['tier']: row['user_count']
            for row in tiers_result.rows
        }
        
        # Ensure all tiers are present
        for tier in ['0-99', '100-499', '500-999', '1000+']:
            if tier not in users_by_points_tier:
                users_by_points_tier[tier] = 0
        
        logger.info(
            f"Retrieved engagement metrics: "
            f"{avg_submissions_per_user:.2f} avg submissions, {retention_rate:.2f}% retention"
        )
        
        return EngagementMetrics(
            daily_active_users=daily_active_users,
            avg_submissions_per_user=round(avg_submissions_per_user, 2),
            retention_rate=round(retention_rate, 2),
            avg_time_between_submissions_days=round(avg_time_between_submissions_days, 2),
            users_by_points_tier=users_by_points_tier
        )
    
    def get_submission_timeline(self, user_id: str, months: int = 12) -> List[TimelinePoint]:
        """
        Get submission timeline for chart.
        
        Returns monthly submission counts and total weight for the past N months.
        
        Args:
            user_id: User UUID
            months: Number of months to include (default: 12)
            
        Returns:
            List of TimelinePoint objects with monthly data
        """
        # Query for monthly submission data
        timeline_query = """
            SELECT 
                TO_CHAR(created_at, 'YYYY-MM') as date,
                COUNT(*) as submission_count,
                COALESCE(SUM(weight_kg), 0) as total_weight_kg
            FROM submissions
            WHERE user_id = %(user_id)s
              AND created_at >= CURRENT_DATE - INTERVAL '%(months)s months'
            GROUP BY TO_CHAR(created_at, 'YYYY-MM')
            ORDER BY date DESC
        """
        
        result = self.db_manager.execute_query(
            timeline_query,
            {
                'user_id': user_id,
                'months': months
            }
        )
        
        timeline = [
            TimelinePoint(
                date=row['date'],
                submission_count=row['submission_count'],
                total_weight_kg=float(row['total_weight_kg'])
            )
            for row in result.rows
        ]
        
        # Fill in missing months with zero values
        timeline_dict = {point.date: point for point in timeline}
        
        complete_timeline = []
        current_date = datetime.utcnow()
        
        for i in range(months):
            month_date = current_date - timedelta(days=30 * i)
            month_str = month_date.strftime('%Y-%m')
            
            if month_str in timeline_dict:
                complete_timeline.append(timeline_dict[month_str])
            else:
                complete_timeline.append(
                    TimelinePoint(
                        date=month_str,
                        submission_count=0,
                        total_weight_kg=0.0
                    )
                )
        
        # Reverse to get chronological order
        complete_timeline.reverse()
        
        logger.debug(
            f"Retrieved {len(complete_timeline)} timeline points for user {user_id}"
        )
        
        return complete_timeline
    
    # Private helper methods
    
    def _get_milestone_progress_simple(self, user_id: str, current_points: int) -> MilestoneProgress:
        """
        Get simplified milestone progress without full PointsEngine dependency.
        
        Args:
            user_id: User UUID
            current_points: Current points balance
            
        Returns:
            MilestoneProgress object
        """
        # Define milestone thresholds
        milestones = [500, 1000]
        
        # Find next milestone
        next_milestone = None
        for threshold in milestones:
            if current_points < threshold:
                next_milestone = threshold
                break
        
        if next_milestone is None:
            # All milestones achieved
            next_milestone = milestones[-1]
            points_needed = 0
            progress_percentage = 100.0
        else:
            points_needed = next_milestone - current_points
            
            # Calculate progress percentage from last milestone
            previous_milestone = 0
            for threshold in milestones:
                if threshold < next_milestone:
                    previous_milestone = threshold
            
            milestone_range = next_milestone - previous_milestone
            points_from_last = current_points - previous_milestone
            progress_percentage = (points_from_last / milestone_range * 100.0) if milestone_range > 0 else 0.0
        
        return MilestoneProgress(
            current_points=current_points,
            next_milestone=next_milestone,
            points_needed=points_needed,
            progress_percentage=round(progress_percentage, 2),
            achieved_milestones=[]  # Simplified - not querying database for achieved milestones
        )
