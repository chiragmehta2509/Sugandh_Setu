#!/usr/bin/env python3
"""
Test script for Admin News Management API endpoints
"""

import requests
import json
from datetime import datetime

BASE_URL = "http://localhost:5000/api/v1"

def test_admin_news_endpoints():
    """Test the admin news management endpoints"""
    
    print("🧪 Testing Admin News Management API Endpoints")
    print("=" * 50)
    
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
    
    # Test GET /admin/news
    print("\n2. Testing GET /admin/news...")
    get_response = requests.get(f"{BASE_URL}/admin/news", headers=headers)
    
    if get_response.status_code == 200:
        news_data = get_response.json()
        print(f"✅ GET /admin/news successful")
        print(f"   Total articles: {news_data.get('total_count', 0)}")
        print(f"   Categories: {news_data.get('categories', [])}")
        print(f"   Statuses: {news_data.get('statuses', [])}")
    else:
        print(f"❌ GET /admin/news failed: {get_response.status_code}")
        print(f"   Response: {get_response.text}")
    
    # Test POST /admin/news (Create)
    print("\n3. Testing POST /admin/news (Create)...")
    new_article = {
        "title": "Test Article: New Agricultural Policy Update",
        "summary": "This is a test article created via API to verify the admin news management system functionality.",
        "content": "This is the full content of the test article. It contains detailed information about the new agricultural policy update that was announced by the government. The policy includes various measures to support farmers and improve agricultural productivity across the country.",
        "category": "agriculture",
        "source": "Test API",
        "published_date": datetime.now().strftime('%Y-%m-%d'),
        "image_url": "https://via.placeholder.com/400x250/4CAF50/white?text=Test+Article",
        "tags": ["test", "agriculture", "policy", "api"],
        "priority": "medium",
        "read_time": "2 min read",
        "status": "draft",
        "related_links": [
            {"title": "Government Portal", "url": "https://example.gov.in"},
            {"title": "Policy Details", "url": "https://example.com/policy"}
        ]
    }
    
    create_response = requests.post(f"{BASE_URL}/admin/news", headers=headers, json=new_article)
    
    if create_response.status_code == 200:
        created_article = create_response.json()
        print(f"✅ POST /admin/news successful")
        print(f"   Article ID: {created_article.get('article', {}).get('id', 'N/A')}")
        print(f"   Title: {created_article.get('article', {}).get('title', 'N/A')}")
        article_id = created_article.get('article', {}).get('id')
    else:
        print(f"❌ POST /admin/news failed: {create_response.status_code}")
        print(f"   Response: {create_response.text}")
        article_id = "news-test-123"  # Fallback for testing
    
    # Test PUT /admin/news/<id> (Update)
    print(f"\n4. Testing PUT /admin/news/{article_id} (Update)...")
    updated_article = {
        **new_article,
        "title": "Updated Test Article: New Agricultural Policy Update",
        "summary": "This is an updated test article to verify the update functionality of the admin news management system.",
        "status": "published"
    }
    
    update_response = requests.put(f"{BASE_URL}/admin/news/{article_id}", headers=headers, json=updated_article)
    
    if update_response.status_code == 200:
        updated_data = update_response.json()
        print(f"✅ PUT /admin/news/{article_id} successful")
        print(f"   Updated title: {updated_data.get('article', {}).get('title', 'N/A')}")
        print(f"   Status: {updated_data.get('article', {}).get('status', 'N/A')}")
    else:
        print(f"❌ PUT /admin/news/{article_id} failed: {update_response.status_code}")
        print(f"   Response: {update_response.text}")
    
    # Test POST /admin/news/<id>/publish
    print(f"\n5. Testing POST /admin/news/{article_id}/publish...")
    publish_response = requests.post(f"{BASE_URL}/admin/news/{article_id}/publish", headers=headers)
    
    if publish_response.status_code == 200:
        publish_data = publish_response.json()
        print(f"✅ POST /admin/news/{article_id}/publish successful")
        print(f"   Status: {publish_data.get('status', 'N/A')}")
        print(f"   Published at: {publish_data.get('published_at', 'N/A')}")
    else:
        print(f"❌ POST /admin/news/{article_id}/publish failed: {publish_response.status_code}")
        print(f"   Response: {publish_response.text}")
    
    # Test DELETE /admin/news/<id>
    print(f"\n6. Testing DELETE /admin/news/{article_id}...")
    delete_response = requests.delete(f"{BASE_URL}/admin/news/{article_id}", headers=headers)
    
    if delete_response.status_code == 200:
        delete_data = delete_response.json()
        print(f"✅ DELETE /admin/news/{article_id} successful")
        print(f"   Message: {delete_data.get('message', 'N/A')}")
    else:
        print(f"❌ DELETE /admin/news/{article_id} failed: {delete_response.status_code}")
        print(f"   Response: {delete_response.text}")
    
    print("\n" + "=" * 50)
    print("🎉 Admin News Management API Test Complete!")
    print("\nNext steps:")
    print("1. Start the backend server: python app_mock.py")
    print("2. Start the frontend server: cd ui && npm run dev")
    print("3. Login as admin1/password123")
    print("4. Navigate to Admin Dashboard -> News")
    print("5. Test creating, editing, and managing news articles")

if __name__ == "__main__":
    try:
        test_admin_news_endpoints()
    except requests.exceptions.ConnectionError:
        print("❌ Connection Error: Make sure the backend server is running on http://localhost:5000")
        print("   Run: python app_mock.py")
    except Exception as e:
        print(f"❌ Unexpected error: {e}")