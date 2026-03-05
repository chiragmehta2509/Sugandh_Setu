"""
Statistics Aggregator Demo

This script demonstrates the usage of the StatisticsAggregator class
for calculating user and platform statistics.

Usage:
    python examples/statistics_aggregator_demo.py
"""

import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from datetime import datetime
from config import get_config
from core_module.database.manager import DatabaseManager
from core_module.statistics import StatisticsAggregator


def print_section(title: str):
    """Print a section header."""
    print("\n" + "=" * 80)
    print(f"  {title}")
    print("=" * 80)


def demo_user_statistics(aggregator: StatisticsAggregator, user_id: str):
    """Demonstrate user statistics retrieval."""
    print_section("User Statistics")
    
    try:
        # Get user statistics
        user_stats = aggregator.get_user_statistics(user_id)
        
        print(f"\nUser ID: {user_id}")
        print(f"Total Waste Submitted: {user_stats.total_waste_kg:.2f} kg")
        print(f"Total Points Earned: {user_stats.total_points}")
        print(f"Total Submissions: {user_stats.total_submissions}")
        
        # Milestone progress
        progress = user_stats.current_milestone_progress
        print(f"\nMilestone Progress:")
        print(f"  Current Points: {progress.current_points}")
        print(f"  Next Milestone: {progress.next_milestone}")
        print(f"  Points Needed: {progress.points_needed}")
        print(f"  Progress: {progress.progress_percentage:.2f}%")
        
        # Submission timeline
        print(f"\nSubmission Timeline (Last 12 Months):")
        print(f"{'Month':<10} {'Submissions':<15} {'Weight (kg)':<15}")
        print("-" * 40)
        
        for point in user_stats.submission_timeline[-6:]:  # Show last 6 months
            print(f"{point.date:<10} {point.submission_count:<15} {point.total_weight_kg:<15.2f}")
        
        if len(user_stats.submission_timeline) > 6:
            print(f"... and {len(user_stats.submission_timeline) - 6} more months")
        
        print("\n✓ User statistics retrieved successfully")
        
    except Exception as e:
        print(f"\n✗ Error retrieving user statistics: {e}")


def demo_platform_statistics(aggregator: StatisticsAggregator):
    """Demonstrate platform statistics retrieval."""
    print_section("Platform Statistics (Admin)")
    
    try:
        # Get platform statistics
        platform_stats = aggregator.get_platform_statistics()
        
        print(f"\nPlatform Overview:")
        print(f"  Total Users: {platform_stats.total_users}")
        print(f"  Total Waste Collected: {platform_stats.total_waste_kg:.2f} kg")
        print(f"  Total Points Distributed: {platform_stats.total_points_distributed}")
        print(f"  Active Collection Centers: {platform_stats.active_collection_centers}")
        print(f"  Daily Active Users (Today): {platform_stats.daily_active_users}")
        
        # Recent submissions
        print(f"\nRecent Submissions:")
        print(f"{'Username':<20} {'Weight (kg)':<15} {'Submitted At':<25}")
        print("-" * 60)
        
        for submission in platform_stats.recent_submissions[:5]:  # Show first 5
            submitted_at = submission.submitted_at.strftime('%Y-%m-%d %H:%M:%S')
            print(f"{submission.username:<20} {submission.weight_kg:<15.2f} {submitted_at:<25}")
        
        if len(platform_stats.recent_submissions) > 5:
            print(f"... and {len(platform_stats.recent_submissions) - 5} more submissions")
        
        print("\n✓ Platform statistics retrieved successfully")
        
    except Exception as e:
        print(f"\n✗ Error retrieving platform statistics: {e}")


def demo_engagement_metrics(aggregator: StatisticsAggregator, days: int = 30):
    """Demonstrate engagement metrics retrieval."""
    print_section(f"User Engagement Metrics (Last {days} Days)")
    
    try:
        # Get engagement metrics
        engagement = aggregator.get_engagement_metrics(days=days)
        
        print(f"\nEngagement Overview:")
        print(f"  Average Submissions per User: {engagement.avg_submissions_per_user:.2f}")
        print(f"  Retention Rate: {engagement.retention_rate:.2f}%")
        print(f"  Avg Time Between Submissions: {engagement.avg_time_between_submissions_days:.2f} days")
        
        # Daily active users
        print(f"\nDaily Active Users (Last 7 Days):")
        print(f"{'Date':<15} {'Active Users':<15}")
        print("-" * 30)
        
        for metric in engagement.daily_active_users[:7]:  # Show last 7 days
            print(f"{metric.date:<15} {metric.value:<15}")
        
        if len(engagement.daily_active_users) > 7:
            print(f"... and {len(engagement.daily_active_users) - 7} more days")
        
        # Users by points tier
        print(f"\nUsers by Points Tier:")
        print(f"{'Tier':<15} {'User Count':<15}")
        print("-" * 30)
        
        for tier in ['1000+', '500-999', '100-499', '0-99']:
            count = engagement.users_by_points_tier.get(tier, 0)
            print(f"{tier:<15} {count:<15}")
        
        print("\n✓ Engagement metrics retrieved successfully")
        
    except Exception as e:
        print(f"\n✗ Error retrieving engagement metrics: {e}")


def demo_submission_timeline(aggregator: StatisticsAggregator, user_id: str, months: int = 12):
    """Demonstrate submission timeline retrieval."""
    print_section(f"Submission Timeline (Last {months} Months)")
    
    try:
        # Get submission timeline
        timeline = aggregator.get_submission_timeline(user_id, months=months)
        
        print(f"\nUser ID: {user_id}")
        print(f"\nMonthly Submission Data:")
        print(f"{'Month':<10} {'Submissions':<15} {'Weight (kg)':<15}")
        print("-" * 40)
        
        for point in timeline:
            print(f"{point.date:<10} {point.submission_count:<15} {point.total_weight_kg:<15.2f}")
        
        # Calculate totals
        total_submissions = sum(point.submission_count for point in timeline)
        total_weight = sum(point.total_weight_kg for point in timeline)
        
        print("-" * 40)
        print(f"{'TOTAL':<10} {total_submissions:<15} {total_weight:<15.2f}")
        
        print("\n✓ Submission timeline retrieved successfully")
        
    except Exception as e:
        print(f"\n✗ Error retrieving submission timeline: {e}")


def demo_caching(aggregator: StatisticsAggregator, user_id: str):
    """Demonstrate caching behavior."""
    print_section("Caching Demonstration")
    
    try:
        import time
        
        print("\nFirst call (cache miss):")
        start_time = time.time()
        user_stats1 = aggregator.get_user_statistics(user_id)
        elapsed1 = (time.time() - start_time) * 1000
        print(f"  Time: {elapsed1:.2f} ms")
        print(f"  Total Points: {user_stats1.total_points}")
        
        print("\nSecond call (cache hit):")
        start_time = time.time()
        user_stats2 = aggregator.get_user_statistics(user_id)
        elapsed2 = (time.time() - start_time) * 1000
        print(f"  Time: {elapsed2:.2f} ms")
        print(f"  Total Points: {user_stats2.total_points}")
        
        speedup = elapsed1 / elapsed2 if elapsed2 > 0 else 0
        print(f"\nCache speedup: {speedup:.2f}x faster")
        
        print("\n✓ Caching demonstration completed")
        
    except Exception as e:
        print(f"\n✗ Error demonstrating caching: {e}")


def main():
    """Main demo function."""
    print("\n" + "=" * 80)
    print("  Statistics Aggregator Demo")
    print("  SugandhSetu Platform")
    print("=" * 80)
    
    # Initialize database manager
    print("\nInitializing database connection...")
    config = get_config()
    db_manager = DatabaseManager(config.database)
    
    # Initialize statistics aggregator
    print("Initializing statistics aggregator...")
    aggregator = StatisticsAggregator(db_manager)
    
    print("\n✓ Initialization complete")
    
    # Get a sample user ID from database
    try:
        result = db_manager.execute_query(
            "SELECT user_id FROM users LIMIT 1"
        )
        
        if result.rows:
            sample_user_id = str(result.rows[0]['user_id'])
            print(f"\nUsing sample user ID: {sample_user_id}")
        else:
            print("\n⚠ No users found in database. Some demos will be skipped.")
            sample_user_id = None
    except Exception as e:
        print(f"\n⚠ Error getting sample user: {e}")
        sample_user_id = None
    
    # Run demos
    if sample_user_id:
        demo_user_statistics(aggregator, sample_user_id)
        demo_submission_timeline(aggregator, sample_user_id, months=12)
        demo_caching(aggregator, sample_user_id)
    
    demo_platform_statistics(aggregator)
    demo_engagement_metrics(aggregator, days=30)
    
    # Summary
    print_section("Demo Summary")
    print("\nThe Statistics Aggregator provides:")
    print("  ✓ User statistics with 12-month timeline")
    print("  ✓ Platform-wide statistics for admin dashboard")
    print("  ✓ User engagement metrics (DAU, retention, submission frequency)")
    print("  ✓ Redis caching with appropriate TTL (user: 5 min, platform: 1 min)")
    print("  ✓ Support for date range filtering")
    print("\nFor more information, see core_module/statistics/README.md")
    print("\n" + "=" * 80)


if __name__ == "__main__":
    main()
