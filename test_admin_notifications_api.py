#!/usr/bin/env python3
"""
Test script for Admin Notification Management API endpoints
"""

import requests
import json
from datetime import datetime, timedelta

BASE_URL = "http://localhost:5000/api/v1"

def test_admin_notification_endpoints():
    """Test the admin notification management endpoints"""
    
    print("🧪 Testing Admin Notification Management API Endpoints")
    print("=" * 60)
    
    # First, login as admin to get session token
    print("1. Logging in as admin...")
    login_response = requests.post(f"{BASE_URL}/auth/login", json={
        "username": "admin1",
        "password": "password123"
    })
    
    if login_response.status_code != 200:
        print(f"❌ Login failed: {login_response.status_code}")
        return
    
    login_data = login_response.json()
    session_token = login_data.get('session_token')
    print(f"✅ Login successful, token: {session_token[:20]}...")
    
    headers = {
        "Authorization": f"Bearer {session_token}",
        "Content-Type": "application/json"
    }
    
    # Test GET /admin/notifications
    print("\n2. Testing GET /admin/notifications...")
    get_response = requests.get(f"{BASE_URL}/admin/notifications", headers=headers)
    
    if get_response.status_code == 200:
        notifications_data = get_response.json()
        print(f"✅ GET /admin/notifications successful")
        print(f"   Total notifications: {notifications_data.get('total_count', 0)}")
        print(f"   Types available: {notifications_data.get('types', [])}")
        print(f"   Statuses available: {notifications_data.get('statuses', [])}")
        print(f"   Target audiences: {notifications_data.get('target_audiences', [])}")
    else:
        print(f"❌ GET /admin/notifications failed: {get_response.status_code}")
        print(f"   Response: {get_response.text}")
    
    # Test GET /admin/notifications/analytics
    print("\n3. Testing GET /admin/notifications/analytics...")
    analytics_response = requests.get(f"{BASE_URL}/admin/notifications/analytics", headers=headers)
    
    if analytics_response.status_code == 200:
        analytics_data = analytics_response.json()
        print(f"✅ GET /admin/notifications/analytics successful")
        print(f"   Total notifications: {analytics_data.get('total_notifications', 0)}")
        print(f"   Sent notifications: {analytics_data.get('sent_notifications', 0)}")
        print(f"   Open rate: {analytics_data.get('open_rate', 0)}%")
        print(f"   Click rate: {analytics_data.get('click_rate', 0)}%")
    else:
        print(f"❌ GET /admin/notifications/analytics failed: {analytics_response.status_code}")
        print(f"   Response: {analytics_response.text}")
    
    # Test POST /admin/notifications (Create)
    print("\n4. Testing POST /admin/notifications (Create)...")
    new_notification = {
        "title": "Test Notification: Platform Update",
        "message": "This is a test notification created via API to verify the admin notification management system functionality. The platform has been updated with new features and improvements.",
        "type": "announcement",
        "priority": "medium",
        "status": "draft",
        "target_audience": "all_users",
        "scheduled_date": (datetime.now() + timedelta(days=1)).isoformat(),
        "tags": ["test", "platform", "update", "api"]
    }
    
    create_response = requests.post(f"{BASE_URL}/admin/notifications", headers=headers, json=new_notification)
    
    if create_response.status_code == 200:
        created_notification = create_response.json()
        print(f"✅ POST /admin/notifications successful")
        print(f"   Notification ID: {created_notification.get('notification', {}).get('id', 'N/A')}")
        print(f"   Title: {created_notification.get('notification', {}).get('title', 'N/A')}")
        notification_id = created_notification.get('notification', {}).get('id')
    else:
        print(f"❌ POST /admin/notifications failed: {create_response.status_code}")
        print(f"   Response: {create_response.text}")
        notification_id = "admin-notif-test-123"  # Fallback for testing
    
    # Test PUT /admin/notifications/<id> (Update)
    print(f"\n5. Testing PUT /admin/notifications/{notification_id} (Update)...")
    updated_notification = {
        **new_notification,
        "title": "Updated Test Notification: Platform Update",
        "message": "This is an updated test notification to verify the update functionality of the admin notification management system.",
        "priority": "high",
        "status": "scheduled"
    }
    
    update_response = requests.put(f"{BASE_URL}/admin/notifications/{notification_id}", headers=headers, json=updated_notification)
    
    if update_response.status_code == 200:
        updated_data = update_response.json()
        print(f"✅ PUT /admin/notifications/{notification_id} successful")
        print(f"   Updated title: {updated_data.get('notification', {}).get('title', 'N/A')}")
        print(f"   Priority: {updated_data.get('notification', {}).get('priority', 'N/A')}")
        print(f"   Status: {updated_data.get('notification', {}).get('status', 'N/A')}")
    else:
        print(f"❌ PUT /admin/notifications/{notification_id} failed: {update_response.status_code}")
        print(f"   Response: {update_response.text}")
    
    # Test POST /admin/notifications/<id>/send
    print(f"\n6. Testing POST /admin/notifications/{notification_id}/send...")
    send_response = requests.post(f"{BASE_URL}/admin/notifications/{notification_id}/send", headers=headers)
    
    if send_response.status_code == 200:
        send_data = send_response.json()
        print(f"✅ POST /admin/notifications/{notification_id}/send successful")
        print(f"   Status: {send_data.get('status', 'N/A')}")
        print(f"   Recipients: {send_data.get('recipients_count', 'N/A')}")
        print(f"   Sent at: {send_data.get('sent_at', 'N/A')}")
    else:
        print(f"❌ POST /admin/notifications/{notification_id}/send failed: {send_response.status_code}")
        print(f"   Response: {send_response.text}")
    
    # Test POST /admin/notifications/<id>/schedule
    print(f"\n7. Testing POST /admin/notifications/{notification_id}/schedule...")
    schedule_data = {
        "scheduled_date": (datetime.now() + timedelta(hours=2)).isoformat()
    }
    schedule_response = requests.post(f"{BASE_URL}/admin/notifications/{notification_id}/schedule", headers=headers, json=schedule_data)
    
    if schedule_response.status_code == 200:
        schedule_result = schedule_response.json()
        print(f"✅ POST /admin/notifications/{notification_id}/schedule successful")
        print(f"   Status: {schedule_result.get('status', 'N/A')}")
        print(f"   Scheduled date: {schedule_result.get('scheduled_date', 'N/A')}")
    else:
        print(f"❌ POST /admin/notifications/{notification_id}/schedule failed: {schedule_response.status_code}")
        print(f"   Response: {schedule_response.text}")
    
    # Test DELETE /admin/notifications/<id>
    print(f"\n8. Testing DELETE /admin/notifications/{notification_id}...")
    delete_response = requests.delete(f"{BASE_URL}/admin/notifications/{notification_id}", headers=headers)
    
    if delete_response.status_code == 200:
        delete_data = delete_response.json()
        print(f"✅ DELETE /admin/notifications/{notification_id} successful")
        print(f"   Message: {delete_data.get('message', 'N/A')}")
    else:
        print(f"❌ DELETE /admin/notifications/{notification_id} failed: {delete_response.status_code}")
        print(f"   Response: {delete_response.text}")
    
    print("\n" + "=" * 60)
    print("🎉 Admin Notification Management API Test Complete!")
    print("\nNext steps:")
    print("1. Start the backend server: python app_mock.py")
    print("2. Start the frontend server: cd ui && npm run dev")
    print("3. Login as admin1/password123")
    print("4. Navigate to Admin Dashboard -> Notifications")
    print("5. Test creating, editing, and managing notifications")
    print("\nFeatures to test:")
    print("- Create notifications with different types and priorities")
    print("- Schedule notifications for future delivery")
    print("- Send notifications immediately")
    print("- View analytics and engagement metrics")
    print("- Filter notifications by type, status, and priority")

if __name__ == "__main__":
    try:
        test_admin_notification_endpoints()
    except requests.exceptions.ConnectionError:
        print("❌ Connection Error: Make sure the backend server is running on http://localhost:5000")
        print("   Run: python app_mock.py")
    except Exception as e:
        print(f"❌ Unexpected error: {e}")