# Statistics Module

The Statistics module provides comprehensive statistics aggregation for both users and administrators in the SugandhSetu platform.

## Overview

The `StatisticsAggregator` class calculates and caches various statistics including:
- User statistics (waste submitted, points earned, submission timeline)
- Platform-wide statistics (total users, waste collected, points distributed)
- User engagement metrics (DAU, retention rate, submission frequency)

## Components

### StatisticsAggregator

Main class for aggregating statistics with database and cache dependencies.

**Key Features:**
- User statistics with 12-month submission timeline
- Platform statistics for admin dashboard
- User engagement metrics (DAU, retention, submission frequency)
- Redis caching with appropriate TTL (user: 5 min, platform: 1 min)
- Support for date range filtering

### Data Models

- **UserStatistics**: Total waste, points, submissions, milestone progress, timeline
- **PlatformStatistics**: Total users, waste, points, collection centers, recent submissions, DAU
- **EngagementMetrics**: Daily active users, avg submissions, retention rate, time between submissions, users by points tier
- **TimelinePoint**: Monthly submission count and total weight
- **RecentSubmission**: Recent submission details for admin dashboard
- **DailyMetric**: Daily metric data point

## Usage

### Initialize Statistics Aggregator

```python
from core_module.database.manager import DatabaseManager
from core_module.statistics import StatisticsAggregator

# Initialize with database manager
db_manager = DatabaseManager(config)
stats_aggregator = StatisticsAggregator(db_manager)

# Or with custom cache service
from core_module.statistics.aggregator import CacheService
cache_service = CacheService()
stats_aggregator = StatisticsAggregator(db_manager, cache_service)
```

### Get User Statistics

```python
# Get comprehensive user statistics
user_stats = stats_aggregator.get_user_statistics(user_id)

print(f"Total waste: {user_stats.total_waste_kg} kg")
print(f"Total points: {user_stats.total_points}")
print(f"Total submissions: {user_stats.total_submissions}")
print(f"Milestone progress: {user_stats.current_milestone_progress.progress_percentage}%")

# Access submission timeline
for point in user_stats.submission_timeline:
    print(f"{point.date}: {point.submission_count} submissions, {point.total_weight_kg} kg")
```

### Get Platform Statistics (Admin)

```python
# Get platform-wide statistics
platform_stats = stats_aggregator.get_platform_statistics()

print(f"Total users: {platform_stats.total_users}")
print(f"Total waste collected: {platform_stats.total_waste_kg} kg")
print(f"Total points distributed: {platform_stats.total_points_distributed}")
print(f"Active collection centers: {platform_stats.active_collection_centers}")
print(f"Daily active users: {platform_stats.daily_active_users}")

# Access recent submissions
for submission in platform_stats.recent_submissions:
    print(f"{submission.username}: {submission.weight_kg} kg at {submission.submitted_at}")
```

### Get Engagement Metrics (Admin)

```python
# Get user engagement metrics for past 30 days
engagement = stats_aggregator.get_engagement_metrics(days=30)

print(f"Average submissions per user: {engagement.avg_submissions_per_user}")
print(f"Retention rate: {engagement.retention_rate}%")
print(f"Avg time between submissions: {engagement.avg_time_between_submissions_days} days")

# Access daily active users
for metric in engagement.daily_active_users:
    print(f"{metric.date}: {metric.value} active users")

# Access users by points tier
for tier, count in engagement.users_by_points_tier.items():
    print(f"{tier} points: {count} users")
```

### Get Submission Timeline

```python
# Get 12-month submission timeline for charts
timeline = stats_aggregator.get_submission_timeline(user_id, months=12)

for point in timeline:
    print(f"{point.date}: {point.submission_count} submissions, {point.total_weight_kg} kg")
```

## Caching

The Statistics Aggregator uses Redis caching to improve performance:

- **User Statistics**: 5-minute TTL
- **Platform Statistics**: 1-minute TTL
- **Engagement Metrics**: Not cached (calculated on demand)

Cache keys:
- User statistics: `user_stats:{user_id}`
- Platform statistics: `platform_stats`

## Database Queries

The module executes optimized database queries:

### User Statistics
- Aggregates submissions by user_id
- Sums points from points_transactions
- Generates 12-month timeline with monthly grouping

### Platform Statistics
- Counts total users from users table
- Sums total waste from submissions table
- Sums total points from points_transactions table
- Counts active collection centers
- Retrieves 10 most recent submissions with user details
- Counts daily active users (distinct users with submissions today)

### Engagement Metrics
- Daily active users: Groups submissions by date, counts distinct users
- Average submissions per user: Calculates mean of user submission counts
- Retention rate: Percentage of users with submissions in last 30 days
- Average time between submissions: Calculates mean interval between consecutive submissions per user
- Users by points tier: Groups users into tiers (0-99, 100-499, 500-999, 1000+)

## Performance Considerations

- All queries use indexes on user_id, created_at, and other frequently queried columns
- Caching reduces database load for frequently accessed statistics
- Timeline queries use date truncation for efficient monthly grouping
- Engagement metrics use window functions for efficient interval calculations

## Error Handling

The module handles common errors:
- Missing user data (returns zero values)
- Empty result sets (returns empty lists or zero values)
- Cache misses (falls back to database queries)
- Database connection errors (propagated to caller)

## Integration

The Statistics Aggregator integrates with:
- **Database Manager**: For executing queries and managing connections
- **Cache Service**: For caching statistics with TTL
- **Points Engine**: For milestone progress calculation (via MilestoneProgress data model)

## Testing

See `tests/test_statistics_aggregator.py` for comprehensive unit tests covering:
- User statistics calculation
- Platform statistics aggregation
- Engagement metrics calculation
- Timeline generation
- Cache behavior
- Error handling

## Future Enhancements

Potential improvements:
- Real-time statistics updates using database triggers
- More granular caching (e.g., cache individual metrics)
- Additional engagement metrics (e.g., user cohort analysis)
- Export functionality for statistics reports
- Visualization helpers for charts and graphs
