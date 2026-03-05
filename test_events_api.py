#!/usr/bin/env python3
import requests
import json

def test_events_api():
    base_url = "http://localhost:5000/api/v1"
    
    print("Testing Events API endpoints...")
    
    # Test 1: Get all events
    try:
        response = requests.get(f"{base_url}/events")
        print(f"GET /events - Status: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"  Events count: {len(data.get('events', []))}")
            print(f"  Upcoming events: {data.get('upcoming_events', 0)}")
            print(f"  Past events: {data.get('past_events', 0)}")
        else:
            print(f"  Error: {response.text}")
    except Exception as e:
        print(f"  Error: {e}")
    
    # Test 2: Get event types
    try:
        response = requests.get(f"{base_url}/events/types")
        print(f"GET /events/types - Status: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"  Event types count: {len(data.get('event_types', []))}")
            for event_type in data.get('event_types', []):
                print(f"    {event_type['icon']} {event_type['label']} ({event_type['value']})")
        else:
            print(f"  Error: {response.text}")
    except Exception as e:
        print(f"  Error: {e}")
    
    # Test 3: Get specific event details
    try:
        response = requests.get(f"{base_url}/events/event-001")
        print(f"GET /events/event-001 - Status: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"  Event title: {data.get('title', 'N/A')}")
            print(f"  Event type: {data.get('event_type', 'N/A')}")
            print(f"  Event date: {data.get('event_date', 'N/A')}")
            print(f"  Registration status: {data.get('registration_status', 'N/A')}")
        else:
            print(f"  Error: {response.text}")
    except Exception as e:
        print(f"  Error: {e}")

if __name__ == "__main__":
    test_events_api()