"""
Script to create test users for the SugandhSetu platform.

This script creates test users with different roles for testing the UI.
"""

import os
import sys
import psycopg2
from core_module.auth.password import hash_password


def create_test_users():
    """Create test users in the database."""
    
    # Database configuration
    db_config = {
        'host': os.getenv('DB_HOST', 'localhost'),
        'port': os.getenv('DB_PORT', '5432'),
        'database': os.getenv('DB_NAME', 'sugandhsetu'),
        'user': os.getenv('DB_USER', 'postgres'),
        'password': os.getenv('DB_PASSWORD', '')
    }
    
    # Test users to create
    test_users = [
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
        }
    ]
    
    try:
        print(f"Connecting to database {db_config['database']} at {db_config['host']}:{db_config['port']}")
        connection = psycopg2.connect(**db_config)
        cursor = connection.cursor()
        
        print("\nCreating test users...")
        
        for user in test_users:
            # Hash password
            password_hash = hash_password(user['password'])
            
            # Insert user
            insert_query = """
                INSERT INTO users (username, email, password_hash, roles, created_at, updated_at)
                VALUES (%s, %s, %s, %s, NOW(), NOW())
                ON CONFLICT (username) DO UPDATE
                SET password_hash = EXCLUDED.password_hash,
                    roles = EXCLUDED.roles,
                    updated_at = NOW()
                RETURNING user_id;
            """
            
            cursor.execute(insert_query, (
                user['username'],
                user['email'],
                password_hash,
                user['roles']
            ))
            
            user_id = cursor.fetchone()[0]
            
            print(f"  ✓ Created user: {user['username']} (roles: {', '.join(user['roles'])})")
        
        connection.commit()
        cursor.close()
        connection.close()
        
        print("\n" + "="*60)
        print("Test Users Created Successfully!")
        print("="*60)
        print("\nYou can now login with these credentials:")
        print("\n1. Farmer Account:")
        print("   Username: farmer1")
        print("   Password: password123")
        print("   Roles: farmer")
        print("   Permissions: upload_image, view_own_results, submit_feedback")
        
        print("\n2. Cooperative Admin Account:")
        print("   Username: admin1")
        print("   Password: password123")
        print("   Roles: cooperative_admin")
        print("   Permissions: view_activity_reports, manage_members, view_statistics")
        
        print("\n3. Stakeholder Account:")
        print("   Username: stakeholder1")
        print("   Password: password123")
        print("   Roles: stakeholder")
        print("   Permissions: view_environmental_reports, view_aggregate_stats, view_trends")
        
        print("\n" + "="*60)
        
    except psycopg2.Error as e:
        print(f"\nDatabase error: {e}")
        print("\nMake sure:")
        print("  1. PostgreSQL is running")
        print("  2. Database 'sugandhsetu' exists")
        print("  3. Users table has been created (run: python core_module/auth/init_db.py)")
        print("  4. DB_PASSWORD environment variable is set")
        sys.exit(1)
    except Exception as e:
        print(f"\nError: {e}")
        sys.exit(1)


if __name__ == '__main__':
    create_test_users()
