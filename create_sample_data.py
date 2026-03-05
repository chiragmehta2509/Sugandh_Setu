#!/usr/bin/env python3
"""
Create sample data for testing statistics functionality.

This script creates sample users, submissions, and points transactions
to demonstrate the real database statistics integration.
"""

import os
import sys
import uuid
import random
from datetime import datetime, timedelta
from decimal import Decimal

# Add the project root to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config import get_config
from core_module.database.config import DatabaseConfig
from core_module.database.manager import DatabaseManager
from core_module.auth.password import PasswordService


def create_sample_data():
    """Create sample data for testing."""
    print("Creating sample data for statistics testing...")
    
    try:
        # Initialize database connection
        config = get_config()
        db_config = DatabaseConfig(
            host=config.DB_HOST,
            port=config.DB_PORT,
            database=config.DB_NAME,
            username=config.DB_USER,
            password=config.DB_PASSWORD,
            min_connections=5,
            max_connections=20
        )
        
        db_manager = DatabaseManager(db_config)
        password_service = PasswordService()
        
        print("Database connection established")
        
        # Create sample users if they don't exist
        sample_users = [
            {
                'username': 'farmer1',
                'email': 'farmer1@example.com',
                'password': 'password123',
                'roles': ['farmer']
            },
            {
                'username': 'admin1',
                'email': 'admin1@example.com',
                'password': 'password123',
                'roles': ['cooperative_admin']
            },
            {
                'username': 'stakeholder1',
                'email': 'stakeholder1@example.com',
                'password': 'password123',
                'roles': ['stakeholder']
            },
            {
                'username': 'farmer2',
                'email': 'farmer2@example.com',
                'password': 'password123',
                'roles': ['farmer']
            },
            {
                'username': 'farmer3',
                'email': 'farmer3@example.com',
                'password': 'password123',
                'roles': ['farmer']
            }
        ]
        
        user_ids = {}
        
        for user_data in sample_users:
            # Check if user exists
            check_query = "SELECT user_id FROM users WHERE username = %(username)s"
            result = db_manager.execute_query(check_query, {'username': user_data['username']})
            
            if result.rows:
                user_ids[user_data['username']] = result.rows[0]['user_id']
                print(f"User {user_data['username']} already exists")
            else:
                # Create new user
                user_id = str(uuid.uuid4())
                password_hash = password_service.hash_password(user_data['password'])
                
                insert_query = """
                    INSERT INTO users (user_id, username, email, password_hash, roles)
                    VALUES (%(user_id)s, %(username)s, %(email)s, %(password_hash)s, %(roles)s)
                """
                
                db_manager.execute_query(insert_query, {
                    'user_id': user_id,
                    'username': user_data['username'],
                    'email': user_data['email'],
                    'password_hash': password_hash,
                    'roles': user_data['roles']
                })
                
                user_ids[user_data['username']] = user_id
                print(f"Created user {user_data['username']}")
        
        # Create sample submissions for the past 6 months
        print("Creating sample submissions...")
        
        waste_types = ['citrus_fruit', 'non_citrus_fruit']
        submission_count = 0
        
        for username, user_id in user_ids.items():
            if 'farmer' in username:  # Only farmers make submissions
                # Create 10-30 submissions per farmer over 6 months
                num_submissions = random.randint(10, 30)
                
                for i in range(num_submissions):
                    # Random date in the past 6 months
                    days_ago = random.randint(1, 180)
                    submission_date = datetime.now() - timedelta(days=days_ago)
                    
                    # Random submission data
                    weight_kg = round(random.uniform(0.5, 5.0), 2)
                    waste_type = random.choice(waste_types)
                    confidence = round(random.uniform(0.7, 0.99), 4)
                    
                    # Random GPS coordinates (somewhere in India)
                    latitude = round(random.uniform(8.0, 37.0), 6)
                    longitude = round(random.uniform(68.0, 97.0), 6)
                    
                    submission_id = str(uuid.uuid4())
                    
                    # Insert submission
                    submission_query = """
                        INSERT INTO submissions (
                            submission_id, user_id, image_path, weight_kg, 
                            latitude, longitude, waste_type, classification_confidence,
                            needs_review, created_at
                        ) VALUES (
                            %(submission_id)s, %(user_id)s, %(image_path)s, %(weight_kg)s,
                            %(latitude)s, %(longitude)s, %(waste_type)s, %(confidence)s,
                            %(needs_review)s, %(created_at)s
                        )
                    """
                    
                    db_manager.execute_query(submission_query, {
                        'submission_id': submission_id,
                        'user_id': user_id,
                        'image_path': f'/uploads/{submission_id}.jpg',
                        'weight_kg': weight_kg,
                        'latitude': latitude,
                        'longitude': longitude,
                        'waste_type': waste_type,
                        'confidence': confidence,
                        'needs_review': confidence < 0.8,
                        'created_at': submission_date
                    })
                    
                    # Calculate points (20 points per kg)
                    points_awarded = int(weight_kg * 20)
                    
                    # Get current balance
                    balance_query = """
                        SELECT COALESCE(SUM(points_awarded), 0) as current_balance
                        FROM points_transactions
                        WHERE user_id = %(user_id)s
                    """
                    balance_result = db_manager.execute_query(balance_query, {'user_id': user_id})
                    current_balance = balance_result.rows[0]['current_balance'] if balance_result.rows else 0
                    new_balance = current_balance + points_awarded
                    
                    # Insert points transaction
                    points_query = """
                        INSERT INTO points_transactions (
                            user_id, submission_id, points_awarded, balance_after, created_at
                        ) VALUES (
                            %(user_id)s, %(submission_id)s, %(points_awarded)s, %(balance_after)s, %(created_at)s
                        )
                    """
                    
                    db_manager.execute_query(points_query, {
                        'user_id': user_id,
                        'submission_id': submission_id,
                        'points_awarded': points_awarded,
                        'balance_after': new_balance,
                        'created_at': submission_date
                    })
                    
                    submission_count += 1
        
        print(f"Created {submission_count} sample submissions with points transactions")
        
        # Create some sample collection centers
        print("Creating sample collection centers...")
        
        sample_centers = [
            {
                'name': 'Central Collection Hub',
                'address': '123 Main Street, Delhi',
                'contact_number': '+91-9876543210',
                'latitude': 28.6139,
                'longitude': 77.2090,
                'operating_hours': '9:00 AM - 6:00 PM'
            },
            {
                'name': 'Green Valley Center',
                'address': '456 Green Road, Mumbai',
                'contact_number': '+91-9876543211',
                'latitude': 19.0760,
                'longitude': 72.8777,
                'operating_hours': '8:00 AM - 7:00 PM'
            },
            {
                'name': 'Eco Waste Hub',
                'address': '789 Eco Street, Bangalore',
                'contact_number': '+91-9876543212',
                'latitude': 12.9716,
                'longitude': 77.5946,
                'operating_hours': '9:00 AM - 5:00 PM'
            }
        ]
        
        for center in sample_centers:
            # Check if center exists
            check_query = "SELECT center_id FROM collection_centers WHERE name = %(name)s"
            result = db_manager.execute_query(check_query, {'name': center['name']})
            
            if not result.rows:
                center_query = """
                    INSERT INTO collection_centers (
                        name, address, contact_number, latitude, longitude, operating_hours
                    ) VALUES (
                        %(name)s, %(address)s, %(contact_number)s, %(latitude)s, %(longitude)s, %(operating_hours)s
                    )
                """
                
                db_manager.execute_query(center_query, center)
                print(f"Created collection center: {center['name']}")
            else:
                print(f"Collection center {center['name']} already exists")
        
        # Create some sample events
        print("Creating sample events...")
        
        sample_events = [
            {
                'title': 'Community Cleanup Drive',
                'description': 'Join us for a community-wide cleanup initiative to collect agricultural waste.',
                'event_date': datetime.now() + timedelta(days=7),
                'contact_info': 'coordinator@sugandhsetu.org'
            },
            {
                'title': 'Sustainable Farming Workshop',
                'description': 'Learn about sustainable farming practices and waste management techniques.',
                'event_date': datetime.now() + timedelta(days=14),
                'contact_info': 'workshop@sugandhsetu.org'
            },
            {
                'title': 'Rewards Distribution Ceremony',
                'description': 'Celebrate our top contributors and distribute rewards for milestone achievements.',
                'event_date': datetime.now() + timedelta(days=21),
                'contact_info': 'rewards@sugandhsetu.org'
            }
        ]
        
        for event in sample_events:
            # Check if event exists
            check_query = "SELECT event_id FROM events WHERE title = %(title)s"
            result = db_manager.execute_query(check_query, {'title': event['title']})
            
            if not result.rows:
                event_query = """
                    INSERT INTO events (title, description, event_date, contact_info)
                    VALUES (%(title)s, %(description)s, %(event_date)s, %(contact_info)s)
                """
                
                db_manager.execute_query(event_query, event)
                print(f"Created event: {event['title']}")
            else:
                print(f"Event {event['title']} already exists")
        
        # Refresh materialized view
        print("Refreshing user points balance materialized view...")
        try:
            db_manager.execute_query("REFRESH MATERIALIZED VIEW user_points_balance")
            print("Materialized view refreshed successfully")
        except Exception as e:
            print(f"Warning: Could not refresh materialized view: {e}")
        
        print("\nSample data creation completed successfully!")
        print(f"Created users: {len(user_ids)}")
        print(f"Created submissions: {submission_count}")
        print(f"Created collection centers: {len(sample_centers)}")
        print(f"Created events: {len(sample_events)}")
        
        # Show some statistics
        print("\nCurrent statistics:")
        stats_query = """
            SELECT 
                COUNT(DISTINCT u.user_id) as total_users,
                COUNT(DISTINCT s.submission_id) as total_submissions,
                COALESCE(SUM(s.weight_kg), 0) as total_waste_kg,
                COALESCE(SUM(pt.points_awarded), 0) as total_points
            FROM users u
            LEFT JOIN submissions s ON u.user_id = s.user_id
            LEFT JOIN points_transactions pt ON s.submission_id = pt.submission_id
        """
        
        stats_result = db_manager.execute_query(stats_query)
        if stats_result.rows:
            stats = stats_result.rows[0]
            print(f"  Total users: {stats['total_users']}")
            print(f"  Total submissions: {stats['total_submissions']}")
            print(f"  Total waste collected: {stats['total_waste_kg']} kg")
            print(f"  Total points awarded: {stats['total_points']}")
        
        db_manager.close()
        
    except Exception as e:
        print(f"Error creating sample data: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    return True


if __name__ == '__main__':
    success = create_sample_data()
    sys.exit(0 if success else 1)