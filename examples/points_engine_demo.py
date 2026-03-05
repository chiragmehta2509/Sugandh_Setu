"""
Demo script for PointsEngine functionality.

This script demonstrates:
- Points calculation
- Points awarding with atomic transactions
- Balance queries
- Points history retrieval
- Milestone progress tracking
"""

import sys
import uuid
from datetime import datetime

from core_module.database.manager import DatabaseManager
from core_module.database.config import DatabaseConfig
from core_module.rewards.points_engine import PointsEngine
from config import Config


def print_section(title: str):
    """Print a section header."""
    print(f"\n{'=' * 60}")
    print(f"  {title}")
    print('=' * 60)


def demo_points_calculation():
    """Demonstrate points calculation."""
    print_section("Points Calculation Demo")
    
    # Initialize engine (no DB needed for calculation)
    # For calculation demo, we don't actually need DB connection
    # Just create a mock config
    config = DatabaseConfig(
        host='localhost',
        port=5432,
        database='test',
        username='test',
        password='test'
    )
    db_manager = DatabaseManager(config)
    engine = PointsEngine(db_manager)
    
    test_weights = [1.0, 2.5, 1.234, 0.01, 10.0, 25.5]
    
    print("\nCalculating points for various weights:")
    print(f"{'Weight (kg)':<15} {'Points':<10}")
    print('-' * 25)
    
    for weight in test_weights:
        points = engine.calculate_points(weight)
        print(f"{weight:<15.2f} {points:<10}")
    
    db_manager.close()


def demo_award_points():
    """Demonstrate awarding points with atomic transactions."""
    print_section("Award Points Demo")
    
    # Initialize
    config = DatabaseConfig.from_env()
    db_manager = DatabaseManager(config)
    engine = PointsEngine(db_manager)
    
    # Create a test user (assuming users table exists)
    user_id = str(uuid.uuid4())
    print(f"\nTest User ID: {user_id}")
    
    # Award points for multiple submissions
    submissions = [
        (2.5, "First submission - 2.5 kg"),
        (5.0, "Second submission - 5.0 kg"),
        (10.0, "Third submission - 10.0 kg"),
        (7.5, "Fourth submission - 7.5 kg")
    ]
    
    print("\nAwarding points for submissions:")
    print(f"{'Submission':<30} {'Weight (kg)':<15} {'Points':<10} {'Balance':<10}")
    print('-' * 65)
    
    for weight, description in submissions:
        submission_id = str(uuid.uuid4())
        
        try:
            transaction = engine.award_points(user_id, submission_id, weight)
            print(
                f"{description:<30} {weight:<15.2f} "
                f"{transaction.points_awarded:<10} {transaction.balance_after:<10}"
            )
        except Exception as e:
            print(f"Error awarding points: {e}")
    
    # Get final balance
    final_balance = engine.get_user_balance(user_id)
    print(f"\nFinal Balance: {final_balance} points")
    
    db_manager.close()


def demo_points_history():
    """Demonstrate points history retrieval."""
    print_section("Points History Demo")
    
    # Initialize
    config = DatabaseConfig.from_env()
    db_manager = DatabaseManager(config)
    engine = PointsEngine(db_manager)
    
    # Create test user and award some points
    user_id = str(uuid.uuid4())
    print(f"\nTest User ID: {user_id}")
    
    # Award points
    for i in range(5):
        submission_id = str(uuid.uuid4())
        weight = (i + 1) * 2.0
        engine.award_points(user_id, submission_id, weight)
    
    # Get history
    print("\nRetrieving points history (page 1, size 10):")
    history = engine.get_points_history(user_id, page=1, page_size=10)
    
    print(f"\n{'Date':<25} {'Points':<10} {'Balance':<10}")
    print('-' * 45)
    
    for transaction in history:
        print(
            f"{transaction.created_at.strftime('%Y-%m-%d %H:%M:%S'):<25} "
            f"{transaction.points_awarded:<10} {transaction.balance_after:<10}"
        )
    
    db_manager.close()


def demo_milestone_progress():
    """Demonstrate milestone progress tracking."""
    print_section("Milestone Progress Demo")
    
    # Initialize
    config = DatabaseConfig.from_env()
    db_manager = DatabaseManager(config)
    engine = PointsEngine(db_manager)
    
    # Create test user
    user_id = str(uuid.uuid4())
    print(f"\nTest User ID: {user_id}")
    
    # Award points to reach milestones
    test_scenarios = [
        (10.0, "Initial submission"),
        (15.0, "Building up points"),
        (5.0, "Approaching first milestone (500 points)"),
        (25.0, "Crossing 500 point milestone!"),
        (20.0, "Approaching second milestone (1000 points)")
    ]
    
    print("\nAwarding points and tracking milestone progress:")
    print(f"{'Scenario':<40} {'Points':<10} {'Balance':<10} {'Progress':<15}")
    print('-' * 75)
    
    for weight, description in test_scenarios:
        submission_id = str(uuid.uuid4())
        transaction = engine.award_points(user_id, submission_id, weight)
        
        # Get milestone progress
        progress = engine.get_milestone_progress(user_id)
        
        print(
            f"{description:<40} {transaction.points_awarded:<10} "
            f"{transaction.balance_after:<10} "
            f"{progress.progress_percentage:.1f}% to {progress.next_milestone}"
        )
        
        # Check if milestone was achieved
        if progress.achieved_milestones:
            for milestone in progress.achieved_milestones:
                print(f"  🏆 Milestone Achieved: {milestone.reward_type} at {milestone.points_threshold} points!")
    
    # Final progress summary
    final_progress = engine.get_milestone_progress(user_id)
    print(f"\nFinal Progress Summary:")
    print(f"  Current Points: {final_progress.current_points}")
    print(f"  Next Milestone: {final_progress.next_milestone}")
    print(f"  Points Needed: {final_progress.points_needed}")
    print(f"  Progress: {final_progress.progress_percentage:.1f}%")
    print(f"  Achieved Milestones: {len(final_progress.achieved_milestones)}")
    
    db_manager.close()


def demo_duplicate_prevention():
    """Demonstrate duplicate submission prevention."""
    print_section("Duplicate Prevention Demo")
    
    # Initialize
    config = DatabaseConfig.from_env()
    db_manager = DatabaseManager(config)
    engine = PointsEngine(db_manager)
    
    # Create test user
    user_id = str(uuid.uuid4())
    submission_id = str(uuid.uuid4())
    
    print(f"\nTest User ID: {user_id}")
    print(f"Submission ID: {submission_id}")
    
    # Award points for first time
    print("\nFirst attempt - should succeed:")
    try:
        transaction = engine.award_points(user_id, submission_id, 5.0)
        print(f"✓ Success! Awarded {transaction.points_awarded} points")
        print(f"  Balance: {transaction.balance_after}")
    except Exception as e:
        print(f"✗ Error: {e}")
    
    # Try to award points again with same submission_id
    print("\nSecond attempt (duplicate) - should fail:")
    try:
        transaction = engine.award_points(user_id, submission_id, 5.0)
        print(f"✓ Success! Awarded {transaction.points_awarded} points")
        print(f"  Balance: {transaction.balance_after}")
    except Exception as e:
        print(f"✓ Correctly prevented duplicate: {type(e).__name__}")
        print(f"  (This is expected behavior)")
    
    db_manager.close()


def main():
    """Run all demos."""
    print("\n" + "=" * 60)
    print("  PointsEngine Demo")
    print("  Enhanced User Features & Rewards System")
    print("=" * 60)
    
    try:
        # Run demos
        demo_points_calculation()
        
        # Note: The following demos require database connection
        # Uncomment to run if database is available
        # demo_award_points()
        # demo_points_history()
        # demo_milestone_progress()
        # demo_duplicate_prevention()
        
        print("\n" + "=" * 60)
        print("  Demo completed successfully!")
        print("=" * 60 + "\n")
        
    except Exception as e:
        print(f"\n✗ Demo failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == '__main__':
    main()
