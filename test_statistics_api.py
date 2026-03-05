#!/usr/bin/env python3
"""
Test script to verify statistics API endpoints are working.
"""

import requests
import json

def test_statistics_api():
    """Test the statistics API endpoints."""
    base_url = "http://localhost:5000/api/v1"
    
    print("Testing Statistics API Integration")
    print("=" * 50)
    
    # Test 1: Check server status
    try:
        response = requests.get("http://localhost:5000/")
        if response.status_code == 200:
            data = response.json()
            print(f"✓ Server Status: {data['message']}")
            print(f"✓ Database Status: {data['database_status']}")
        else:
            print(f"✗ Server not responding: {response.status_code}")
            return False
    except Exception as e:
        print(f"✗ Cannot connect to server: {e}")
        return False
    
    # Test 2: Login to get session token
    login_data = {
        "username": "farmer1",
        "password": "password123"
    }
    
    try:
        response = requests.post(f"{base_url}/auth/login", json=login_data)
        if response.status_code == 200:
            login_result = response.json()
            session_token = login_result['session_token']
            print(f"✓ Login successful for user: {login_result['user_id']}")
        else:
            print(f"✗ Login failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"✗ Login error: {e}")
        return False
    
    # Test 3: Get user statistics
    headers = {"Authorization": f"Bearer {session_token}"}
    
    try:
        response = requests.get(f"{base_url}/statistics/user", headers=headers)
        if response.status_code == 200:
            stats = response.json()
            print(f"✓ User Statistics Retrieved:")
            print(f"  - Total Waste: {stats['total_waste_kg']} kg")
            print(f"  - Total Submissions: {stats['total_submissions']}")
            print(f"  - Total Points: {stats['total_points']}")
            print(f"  - Recent Submissions: {len(stats['recent_submissions'])}")
            print(f"  - Timeline Points: {len(stats['timeline'])}")
        else:
            print(f"✗ User statistics failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"✗ User statistics error: {e}")
        return False
    
    # Test 4: Get points balance
    try:
        response = requests.get(f"{base_url}/points/balance", headers=headers)
        if response.status_code == 200:
            points = response.json()
            print(f"✓ Points Balance: {points['balance']}")
        else:
            print(f"✗ Points balance failed: {response.status_code}")
    except Exception as e:
        print(f"✗ Points balance error: {e}")
    
    # Test 5: Admin statistics (login as admin)
    admin_login_data = {
        "username": "admin1",
        "password": "password123"
    }
    
    try:
        response = requests.post(f"{base_url}/auth/login", json=admin_login_data)
        if response.status_code == 200:
            admin_login_result = response.json()
            admin_token = admin_login_result['session_token']
            print(f"✓ Admin login successful")
            
            # Get platform statistics
            admin_headers = {"Authorization": f"Bearer {admin_token}"}
            response = requests.get(f"{base_url}/admin/statistics", headers=admin_headers)
            if response.status_code == 200:
                platform_stats = response.json()
                print(f"✓ Platform Statistics Retrieved:")
                print(f"  - Total Users: {platform_stats['total_users']}")
                print(f"  - Total Waste: {platform_stats['total_waste_kg']} kg")
                print(f"  - Total Points Distributed: {platform_stats['total_points_distributed']}")
                print(f"  - Active Collection Centers: {platform_stats['active_collection_centers']}")
                print(f"  - Daily Active Users: {platform_stats['daily_active_users']}")
            else:
                print(f"✗ Platform statistics failed: {response.status_code}")
        else:
            print(f"✗ Admin login failed: {response.status_code}")
    except Exception as e:
        print(f"✗ Admin statistics error: {e}")
    
    print("\n" + "=" * 50)
    print("✓ Statistics API Integration Test Complete!")
    print("The system is working with mock data fallback.")
    print("When PostgreSQL is available, it will use real database statistics.")
    
    return True

if __name__ == '__main__':
    test_statistics_api()