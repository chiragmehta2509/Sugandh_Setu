"""
Mock Flask API for testing the UI without database/Redis.

This provides a simple API that returns mock data for testing the frontend.
Now integrates with real database for statistics data.
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import secrets
from datetime import datetime, timedelta
import logging
import os

# Import database components
from config import get_config
from core_module.database.config import DatabaseConfig
from core_module.database.manager import DatabaseManager
from core_module.statistics.aggregator import StatisticsAggregator

app = Flask(__name__)
CORS(app)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize database connection
try:
    config = get_config()
    db_config = DatabaseConfig(
        host=config.DB_HOST,
        port=config.DB_PORT,
        database=config.DB_NAME,
        username=config.DB_USER,
        password=config.DB_PASSWORD,
        min_connections=5,  # Smaller pool for mock server
        max_connections=20
    )
    db_manager = DatabaseManager(db_config)
    stats_aggregator = StatisticsAggregator(db_manager)
    logger.info("Database connection initialized successfully")
    DATABASE_AVAILABLE = True
except Exception as e:
    logger.warning(f"Database connection failed, using mock data: {e}")
    db_manager = None
    stats_aggregator = None
    DATABASE_AVAILABLE = False

# Mock session storage
sessions = {}

# Mock gallery storage
uploaded_images = []

# Mock users
MOCK_USERS = {
    'farmer1': {
        'password': 'password123',
        'user_id': 'user-001',
        'roles': ['farmer'],
        'username': 'farmer1'
    },
    'admin1': {
        'password': 'password123',
        'user_id': 'user-002',
        'roles': ['cooperative_admin'],
        'username': 'admin1'
    },
    'stakeholder1': {
        'password': 'password123',
        'user_id': 'user-003',
        'roles': ['stakeholder'],
        'username': 'stakeholder1'
    }
}


@app.route('/', methods=['GET'])
def root():
    """Root endpoint with helpful message."""
    return jsonify({
        'message': 'SugandhSetu Mock API Server',
        'frontend_url': 'http://localhost:3000',
        'database_status': 'connected' if DATABASE_AVAILABLE else 'disconnected (using mock data)',
        'api_endpoints': {
            'health': '/api/v1/health',
            'login': '/api/v1/auth/login',
            'reports': '/api/v1/reports',
            'statistics': '/api/v1/statistics/user'
        },
        'note': 'This is an API server. Please use the frontend at http://localhost:3000'
    })


@app.route('/api/v1/health', methods=['GET'])
def health():
    """Health check endpoint."""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.utcnow().isoformat(),
        'version': '1.0.0'
    })


@app.route('/api/v1/auth/login', methods=['POST'])
def login():
    """Mock login endpoint."""
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')
    
    # Check credentials
    user = MOCK_USERS.get(username)
    if not user or user['password'] != password:
        return jsonify({
            'success': False,
            'error_code': 'AUTH-001',
            'message': 'Invalid username or password'
        }), 401
    
    # Generate session token
    session_token = secrets.token_urlsafe(32)
    expires_at = datetime.utcnow() + timedelta(hours=24)
    
    # Store session
    sessions[session_token] = {
        'user_id': user['user_id'],
        'username': user['username'],
        'roles': user['roles'],
        'expires_at': expires_at
    }
    
    return jsonify({
        'success': True,
        'session_token': session_token,
        'user_id': user['user_id'],
        'roles': user['roles'],
        'expires_at': expires_at.isoformat()
    })


@app.route('/api/v1/auth/logout', methods=['POST'])
def logout():
    """Mock logout endpoint."""
    auth_header = request.headers.get('Authorization', '')
    token = auth_header.replace('Bearer ', '')
    
    if token in sessions:
        del sessions[token]
    
    return jsonify({
        'success': True,
        'message': 'Logged out successfully'
    })


@app.route('/api/v1/auth/validate', methods=['GET'])
def validate():
    """Mock session validation endpoint."""
    auth_header = request.headers.get('Authorization', '')
    token = auth_header.replace('Bearer ', '')
    
    session = sessions.get(token)
    if not session:
        return jsonify({
            'valid': False,
            'error': 'Invalid session'
        }), 401
    
    # Check expiration
    if datetime.utcnow() > session['expires_at']:
        del sessions[token]
        return jsonify({
            'valid': False,
            'error': 'Session expired'
        }), 401
    
    return jsonify({
        'valid': True,
        'user_id': session['user_id'],
        'username': session['username'],
        'roles': session['roles']
    })


@app.route('/api/v1/reports/analysis', methods=['POST'])
def generate_analysis_report():
    """Mock analysis report endpoint."""
    return jsonify({
        'success': True,
        'report_id': 'report-001',
        'message': 'Report generation started'
    })


@app.route('/api/v1/reports/activity', methods=['POST'])
def generate_activity_report():
    """Mock activity report endpoint."""
    return jsonify({
        'success': True,
        'report_id': 'report-002',
        'message': 'Activity report generation started'
    })


@app.route('/api/v1/reports/environmental', methods=['POST'])
def generate_environmental_report():
    """Mock environmental report endpoint."""
    return jsonify({
        'success': True,
        'report_id': 'report-003',
        'message': 'Environmental report generation started'
    })


@app.route('/api/v1/reports', methods=['GET'])
def list_reports():
    """Mock reports list endpoint."""
    import random
    from datetime import datetime, timedelta
    
    # Generate mock reports
    report_types = ['analysis', 'activity', 'environmental']
    formats = ['pdf', 'json', 'csv']
    statuses = ['completed', 'pending', 'failed']
    
    reports = []
    for i in range(1, 26):  # Generate 25 mock reports
        report_date = datetime.now() - timedelta(days=random.randint(0, 30))
        reports.append({
            'report_id': f'report-{i:03d}',
            'report_type': random.choice(report_types),
            'format': random.choice(formats),
            'status': random.choice(statuses) if i > 3 else 'completed',  # First 3 always completed
            'size_bytes': random.randint(50000, 500000),
            'generated_at': report_date.isoformat(),
            'version': '1.0'
        })
    
    # Apply filters
    type_filter = request.args.get('type')
    format_filter = request.args.get('format')
    status_filter = request.args.get('status')
    
    if type_filter:
        reports = [r for r in reports if r['report_type'] == type_filter]
    if format_filter:
        reports = [r for r in reports if r['format'] == format_filter]
    if status_filter:
        reports = [r for r in reports if r['status'] == status_filter]
    
    # Apply sorting
    sort_by = request.args.get('sort_by', 'date')
    sort_order = request.args.get('sort_order', 'desc')
    
    if sort_by == 'date':
        reports.sort(key=lambda x: x['generated_at'], reverse=(sort_order == 'desc'))
    elif sort_by == 'type':
        reports.sort(key=lambda x: x['report_type'], reverse=(sort_order == 'desc'))
    elif sort_by == 'size':
        reports.sort(key=lambda x: x['size_bytes'], reverse=(sort_order == 'desc'))
    
    # Apply pagination
    page = int(request.args.get('page', 1))
    page_size = int(request.args.get('page_size', 20))
    
    total_records = len(reports)
    total_pages = (total_records + page_size - 1) // page_size
    
    start_idx = (page - 1) * page_size
    end_idx = start_idx + page_size
    paginated_reports = reports[start_idx:end_idx]
    
    return jsonify({
        'reports': paginated_reports,
        'total_records': total_records,
        'total_pages': total_pages,
        'current_page': page,
        'page_size': page_size
    })


@app.route('/api/v1/reports/<report_id>', methods=['GET'])
def get_report(report_id):
    """Mock get report by ID endpoint."""
    return jsonify({
        'report_id': report_id,
        'report_type': 'analysis',
        'format': 'pdf',
        'status': 'completed',
        'size_bytes': 245678,
        'generated_at': '2024-01-15T10:30:00Z',
        'version': '1.0'
    })


@app.route('/api/v1/reports/download/<report_id>', methods=['GET'])
def download_report(report_id):
    """Mock report download endpoint."""
    # Return a simple text file as mock download
    from flask import make_response
    
    content = f"Mock Report Content for {report_id}\n\nThis is a sample report generated by the mock API."
    response = make_response(content)
    response.headers['Content-Type'] = 'application/octet-stream'
    response.headers['Content-Disposition'] = f'attachment; filename=report_{report_id}.txt'
    return response


@app.route('/api/v1/validate/image', methods=['POST'])
def validate_image():
    """Mock image validation endpoint."""
    return jsonify({
        'valid': True,
        'message': 'Image validation passed'
    })


@app.route('/api/v1/validate/gps', methods=['POST'])
def validate_gps():
    """Mock GPS validation endpoint."""
    return jsonify({
        'valid': True,
        'message': 'GPS coordinates valid'
    })


@app.route('/api/v1/feedback', methods=['POST'])
def submit_feedback():
    """Mock feedback submission endpoint."""
    data = request.get_json()
    
    return jsonify({
        'success': True,
        'feedback_id': 'feedback-001',
        'message': 'Thank you for your feedback! It has been recorded.',
        'timestamp': datetime.utcnow().isoformat()
    })


# Statistics endpoints
@app.route('/api/v1/statistics/user', methods=['GET'])
def get_user_statistics():
    """Get user statistics from database."""
    if not DATABASE_AVAILABLE or not stats_aggregator:
        # Fallback to mock data if database not available
        logger.info("Using mock statistics data (database not available)")
        return get_user_statistics_mock()
    
    try:
        # Get user ID from session (simplified for mock)
        auth_header = request.headers.get('Authorization', '')
        token = auth_header.replace('Bearer ', '')
        session = sessions.get(token)
        
        if not session:
            return jsonify({'error': 'Authentication required'}), 401
        
        user_id = session['user_id']
        
        # Get real statistics from database
        user_stats = stats_aggregator.get_user_statistics(user_id)
        
        # Convert to API format
        recent_submissions = []
        for i, timeline_point in enumerate(user_stats.submission_timeline[-5:]):  # Last 5 months
            if timeline_point.submission_count > 0:
                recent_submissions.append({
                    'id': f'sub-{i+1:03d}',
                    'created_at': f'{timeline_point.date}-01T10:00:00Z',  # Mock timestamp
                    'weight_kg': round(timeline_point.total_weight_kg, 2),
                    'points_earned': timeline_point.submission_count * 10  # Estimate points
                })
        
        # Convert timeline to API format
        timeline = []
        for point in user_stats.submission_timeline:
            timeline.append({
                'date': point.date,
                'waste_kg': point.total_weight_kg,
                'points': point.submission_count * 10  # Estimate points
            })
        
        return jsonify({
            'total_waste_kg': user_stats.total_waste_kg,
            'total_submissions': user_stats.total_submissions,
            'total_points': user_stats.total_points,
            'recent_submissions': recent_submissions,
            'timeline': timeline
        })
        
    except Exception as e:
        logger.error(f"Error getting user statistics: {e}")
        # Fallback to mock data on error
        return get_user_statistics_mock()


def get_user_statistics_mock():
    """Fallback mock user statistics."""
    import random
    from datetime import datetime, timedelta
    
    # Generate mock recent submissions
    recent_submissions = []
    for i in range(5):
        date = datetime.now() - timedelta(days=i)
        recent_submissions.append({
            'id': f'sub-{i+1:03d}',
            'created_at': date.isoformat(),
            'weight_kg': round(random.uniform(0.5, 5.0), 2),
            'points_earned': random.randint(10, 50)
        })
    
    return jsonify({
        'total_waste_kg': 45.67,
        'total_submissions': 23,
        'total_points': 1250,
        'recent_submissions': recent_submissions,
        'timeline': [
            {'date': '2024-01-01', 'waste_kg': 2.5, 'points': 25},
            {'date': '2024-01-02', 'waste_kg': 3.2, 'points': 32},
            {'date': '2024-01-03', 'waste_kg': 1.8, 'points': 18}
        ]
    })


@app.route('/api/v1/admin/statistics', methods=['GET'])
def get_platform_statistics():
    """Get platform-wide statistics from database (admin only)."""
    if not DATABASE_AVAILABLE or not stats_aggregator:
        # Fallback to mock data if database not available
        logger.info("Using mock platform statistics data (database not available)")
        return get_platform_statistics_mock()
    
    try:
        # Check admin permissions (simplified for mock)
        auth_header = request.headers.get('Authorization', '')
        token = auth_header.replace('Bearer ', '')
        session = sessions.get(token)
        
        if not session or 'cooperative_admin' not in session.get('roles', []):
            return jsonify({'error': 'Admin access required'}), 403
        
        # Get real platform statistics from database
        platform_stats = stats_aggregator.get_platform_statistics()
        
        # Convert to API format
        recent_submissions = []
        for sub in platform_stats.recent_submissions:
            recent_submissions.append({
                'submission_id': sub.submission_id,
                'username': sub.username,
                'weight_kg': sub.weight_kg,
                'submitted_at': sub.submitted_at.isoformat()
            })
        
        return jsonify({
            'total_users': platform_stats.total_users,
            'total_waste_kg': platform_stats.total_waste_kg,
            'total_points_distributed': platform_stats.total_points_distributed,
            'active_collection_centers': platform_stats.active_collection_centers,
            'recent_submissions': recent_submissions,
            'daily_active_users': platform_stats.daily_active_users
        })
        
    except Exception as e:
        logger.error(f"Error getting platform statistics: {e}")
        # Fallback to mock data on error
        return get_platform_statistics_mock()


def get_platform_statistics_mock():
    """Fallback mock platform statistics."""
    import random
    from datetime import datetime, timedelta
    
    recent_submissions = []
    for i in range(10):
        date = datetime.now() - timedelta(hours=random.randint(1, 72))
        recent_submissions.append({
            'submission_id': f'sub-{i+1:03d}',
            'username': f'user{i+1}',
            'weight_kg': round(random.uniform(0.5, 5.0), 2),
            'submitted_at': date.isoformat()
        })
    
    return jsonify({
        'total_users': 150,
        'total_waste_kg': 2847.5,
        'total_points_distributed': 28475,
        'active_collection_centers': 12,
        'recent_submissions': recent_submissions,
        'daily_active_users': 45
    })


@app.route('/api/v1/admin/engagement', methods=['GET'])
def get_engagement_metrics():
    """Get user engagement metrics from database (admin only)."""
    if not DATABASE_AVAILABLE or not stats_aggregator:
        # Fallback to mock data if database not available
        logger.info("Using mock engagement metrics data (database not available)")
        return get_engagement_metrics_mock()
    
    try:
        # Check admin permissions (simplified for mock)
        auth_header = request.headers.get('Authorization', '')
        token = auth_header.replace('Bearer ', '')
        session = sessions.get(token)
        
        if not session or 'cooperative_admin' not in session.get('roles', []):
            return jsonify({'error': 'Admin access required'}), 403
        
        # Get date range from query parameters
        days = int(request.args.get('days', 30))
        
        # Get real engagement metrics from database
        engagement_metrics = stats_aggregator.get_engagement_metrics(days)
        
        # Convert to API format
        daily_active_users = []
        for metric in engagement_metrics.daily_active_users:
            daily_active_users.append({
                'date': metric.date,
                'value': metric.value
            })
        
        return jsonify({
            'daily_active_users': daily_active_users,
            'avg_submissions_per_user': engagement_metrics.avg_submissions_per_user,
            'retention_rate': engagement_metrics.retention_rate,
            'avg_time_between_submissions_days': engagement_metrics.avg_time_between_submissions_days,
            'users_by_points_tier': engagement_metrics.users_by_points_tier
        })
        
    except Exception as e:
        logger.error(f"Error getting engagement metrics: {e}")
        # Fallback to mock data on error
        return get_engagement_metrics_mock()


def get_engagement_metrics_mock():
    """Fallback mock engagement metrics."""
    import random
    from datetime import datetime, timedelta
    
    # Generate mock daily active users
    daily_active_users = []
    for i in range(30):
        date = datetime.now() - timedelta(days=i)
        daily_active_users.append({
            'date': date.strftime('%Y-%m-%d'),
            'value': random.randint(20, 80)
        })
    
    return jsonify({
        'daily_active_users': daily_active_users,
        'avg_submissions_per_user': 3.2,
        'retention_rate': 68.5,
        'avg_time_between_submissions_days': 4.2,
        'users_by_points_tier': {
            '0-99': 45,
            '100-499': 67,
            '500-999': 28,
            '1000+': 10
        }
    })


# Points endpoints
@app.route('/api/v1/points/balance', methods=['GET'])
def get_points_balance():
    """Mock points balance endpoint."""
    return jsonify({
        'balance': 1250
    })


@app.route('/api/v1/points/milestone-progress', methods=['GET'])
def get_milestone_progress():
    """Mock milestone progress endpoint."""
    return jsonify({
        'current_milestone': 'Bronze Collector',
        'next_milestone': 'Silver Collector',
        'current_points': 1250,
        'next_milestone_points': 2000,
        'progress_percentage': 62.5
    })


@app.route('/api/v1/points/history', methods=['GET'])
def get_points_history():
    """Mock points history endpoint."""
    import random
    from datetime import datetime, timedelta
    
    transactions = []
    for i in range(20):
        date = datetime.now() - timedelta(days=i)
        points = random.randint(10, 50)
        transactions.append({
            'id': f'txn-{i+1:03d}',
            'points': points,
            'submission_id': f'sub-{i+1:03d}',
            'created_at': date.isoformat(),
            'balance_after': 1250 - (i * 25)
        })
    
    return jsonify({
        'transactions': transactions,
        'pagination': {
            'current_page': 1,
            'total_pages': 2,
            'total_records': 35
        }
    })


# Events endpoints
@app.route('/api/v1/events', methods=['GET'])
def get_events():
    """Enhanced events endpoint with detailed information."""
    import random
    from datetime import datetime, timedelta
    
    # Enhanced event data with more details
    event_types = ['cleanup', 'workshop', 'awareness', 'collection', 'training']
    locations = [
        'Community Center, Delhi',
        'Green Park, Mumbai', 
        'City Hall, Bangalore',
        'Agricultural College, Pune',
        'Eco Center, Chennai',
        'Village Square, Jaipur',
        'Municipal Office, Hyderabad',
        'Farmers Market, Kolkata'
    ]
    
    organizers = [
        'SugandhSetu Team',
        'Local Environmental Group',
        'Municipal Corporation',
        'Farmers Cooperative',
        'Green Initiative NGO',
        'Community Volunteers'
    ]
    
    events = []
    for i in range(15):  # Increased number of events
        days_offset = random.randint(-15, 90)  # Past 15 days to future 90 days
        event_date = datetime.now() + timedelta(days=days_offset)
        event_time = f"{random.randint(9, 17):02d}:{random.choice(['00', '30'])}"
        event_type = random.choice(event_types)
        
        # Generate event details based on type
        if event_type == 'cleanup':
            title = f'Community Cleanup Drive - Area {i+1}'
            description = f'Join us for a community-wide cleanup initiative in Area {i+1}. We will focus on collecting agricultural waste and promoting proper disposal methods. Volunteers will receive training on waste segregation and earn community service points.'
            duration = '3 hours'
            max_participants = random.randint(50, 200)
            requirements = ['Gloves', 'Water bottle', 'Comfortable clothing', 'Sun hat']
        elif event_type == 'workshop':
            title = f'Sustainable Farming Workshop #{i+1}'
            description = f'Learn about sustainable farming practices, waste management techniques, and how to convert agricultural waste into valuable products. Expert speakers will demonstrate composting methods and organic farming techniques.'
            duration = '4 hours'
            max_participants = random.randint(30, 100)
            requirements = ['Notebook', 'Pen', 'Farming experience (optional)']
        elif event_type == 'awareness':
            title = f'Environmental Awareness Campaign #{i+1}'
            description = f'Raising awareness about environmental conservation and the importance of proper waste management. Interactive sessions, demonstrations, and community discussions on sustainable living practices.'
            duration = '2 hours'
            max_participants = random.randint(100, 300)
            requirements = ['None - Open to all']
        elif event_type == 'collection':
            title = f'Waste Collection Drive #{i+1}'
            description = f'Special collection drive for agricultural waste in the community. Farmers can bring their waste for proper processing and earn points through the SugandhSetu platform. Free pickup service available.'
            duration = '6 hours'
            max_participants = random.randint(20, 80)
            requirements = ['Valid ID', 'Waste samples', 'Registration on SugandhSetu app']
        else:  # training
            title = f'Farmer Training Program #{i+1}'
            description = f'Comprehensive training program for farmers on modern agricultural practices, waste management, and technology adoption. Includes hands-on sessions and certification upon completion.'
            duration = '8 hours'
            max_participants = random.randint(25, 60)
            requirements = ['Farming background', 'Registration fee: ₹100', 'Lunch provided']
        
        # Calculate registration status
        registered_participants = random.randint(0, max_participants)
        registration_status = 'open' if registered_participants < max_participants else 'full'
        if event_date < datetime.now():
            registration_status = 'closed'
        
        events.append({
            'id': f'event-{i+1:03d}',
            'title': title,
            'description': description,
            'event_date': event_date.strftime('%Y-%m-%d'),
            'event_time': event_time,
            'event_type': event_type,
            'location': random.choice(locations),
            'organizer': random.choice(organizers),
            'contact_info': f'coordinator{i+1}@sugandhsetu.org',
            'contact_phone': f'+91-98765-432{i%10}{(i+1)%10}',
            'duration': duration,
            'max_participants': max_participants,
            'registered_participants': registered_participants,
            'registration_status': registration_status,
            'requirements': requirements,
            'benefits': [
                'Community service points',
                'Certificate of participation',
                'Refreshments provided',
                'Networking opportunities'
            ],
            'tags': [event_type, 'community', 'environment', 'sustainability'],
            'created_at': (datetime.now() - timedelta(days=random.randint(1, 30))).isoformat(),
            'updated_at': (datetime.now() - timedelta(days=random.randint(0, 5))).isoformat()
        })
    
    # Apply month/year filters if provided
    month = request.args.get('month')
    year = request.args.get('year')
    event_type_filter = request.args.get('type')
    
    if month or year or event_type_filter:
        filtered_events = []
        for event in events:
            event_date = datetime.strptime(event['event_date'], '%Y-%m-%d')
            
            if month and event_date.month != int(month):
                continue
            if year and event_date.year != int(year):
                continue
            if event_type_filter and event['event_type'] != event_type_filter:
                continue
                
            filtered_events.append(event)
        events = filtered_events
    
    # Sort events by date (upcoming first, then past events)
    now = datetime.now()
    upcoming_events = [e for e in events if datetime.strptime(e['event_date'], '%Y-%m-%d') >= now.replace(hour=0, minute=0, second=0, microsecond=0)]
    past_events = [e for e in events if datetime.strptime(e['event_date'], '%Y-%m-%d') < now.replace(hour=0, minute=0, second=0, microsecond=0)]
    
    upcoming_events.sort(key=lambda x: x['event_date'])
    past_events.sort(key=lambda x: x['event_date'], reverse=True)
    
    sorted_events = upcoming_events + past_events
    
    return jsonify({
        'events': sorted_events,
        'total_events': len(sorted_events),
        'upcoming_events': len(upcoming_events),
        'past_events': len(past_events)
    })


@app.route('/api/v1/events/<event_id>', methods=['GET'])
def get_event_details(event_id):
    """Get detailed information for a specific event."""
    # This would normally query the database
    # For now, return enhanced mock data for the requested event
    
    event_details = {
        'id': event_id,
        'title': 'Community Cleanup Drive - Area 1',
        'description': 'Join us for a comprehensive community cleanup initiative in Area 1. This event focuses on collecting agricultural waste and promoting proper disposal methods. Volunteers will receive hands-on training on waste segregation techniques and learn about converting waste into valuable products.',
        'event_date': '2024-03-15',
        'event_time': '09:00',
        'event_type': 'cleanup',
        'location': 'Community Center, Delhi',
        'organizer': 'SugandhSetu Team',
        'contact_info': 'coordinator1@sugandhsetu.org',
        'contact_phone': '+91-98765-43210',
        'duration': '3 hours',
        'max_participants': 150,
        'registered_participants': 87,
        'registration_status': 'open',
        'requirements': [
            'Gloves (provided if needed)',
            'Water bottle',
            'Comfortable clothing',
            'Sun hat or cap'
        ],
        'benefits': [
            'Community service points (50 points)',
            'Certificate of participation',
            'Refreshments and lunch provided',
            'Networking with local farmers',
            'Learn waste management techniques'
        ],
        'agenda': [
            {'time': '09:00', 'activity': 'Registration and Welcome'},
            {'time': '09:30', 'activity': 'Briefing on waste segregation'},
            {'time': '10:00', 'activity': 'Community cleanup activity'},
            {'time': '11:30', 'activity': 'Break and refreshments'},
            {'time': '12:00', 'activity': 'Waste processing demonstration'},
            {'time': '12:30', 'activity': 'Closing ceremony and certificates'}
        ],
        'tags': ['cleanup', 'community', 'environment', 'sustainability'],
        'images': [
            'https://via.placeholder.com/400x300/4CAF50/white?text=Event+Image+1',
            'https://via.placeholder.com/400x300/2196F3/white?text=Event+Image+2'
        ],
        'created_at': '2024-02-15T10:00:00Z',
        'updated_at': '2024-02-20T15:30:00Z'
    }
    
    return jsonify(event_details)


@app.route('/api/v1/events/<event_id>/register', methods=['POST'])
def register_for_event(event_id):
    """Register user for an event."""
    # Check authentication
    auth_header = request.headers.get('Authorization', '')
    token = auth_header.replace('Bearer ', '')
    session = sessions.get(token)
    
    if not session:
        return jsonify({'error': 'Authentication required'}), 401
    
    data = request.get_json() or {}
    user_id = session['user_id']
    username = session['username']
    
    # Mock registration logic
    registration = {
        'registration_id': f'reg-{datetime.now().timestamp():.0f}',
        'event_id': event_id,
        'user_id': user_id,
        'username': username,
        'registered_at': datetime.now().isoformat(),
        'status': 'confirmed',
        'notes': data.get('notes', ''),
        'emergency_contact': data.get('emergency_contact', '')
    }
    
    return jsonify({
        'success': True,
        'message': 'Successfully registered for the event!',
        'registration': registration
    })


@app.route('/api/v1/events/types', methods=['GET'])
def get_event_types():
    """Get available event types for filtering."""
    return jsonify({
        'event_types': [
            {'value': 'cleanup', 'label': 'Cleanup Drives', 'icon': '🧹'},
            {'value': 'workshop', 'label': 'Workshops', 'icon': '🎓'},
            {'value': 'awareness', 'label': 'Awareness Campaigns', 'icon': '📢'},
            {'value': 'collection', 'label': 'Collection Drives', 'icon': '♻️'},
            {'value': 'training', 'label': 'Training Programs', 'icon': '📚'}
        ]
    })


# Gallery endpoints
@app.route('/api/v1/gallery/images', methods=['GET'])
def get_gallery_images():
    """Mock gallery images endpoint."""
    page = int(request.args.get('page', 1))
    
    # Start with uploaded images (most recent first)
    all_images = uploaded_images.copy()
    all_images.reverse()  # Show newest first
    
    # Add some default mock images if we don't have many uploads
    if len(all_images) < 10:
        for i in range(10 - len(all_images)):
            img_id = len(all_images) + i + 1
            all_images.append({
                'id': f'mock-{img_id:03d}',
                'title': f'Community cleanup photo #{img_id}',
                'description': f'Photo from community cleanup event #{img_id}',
                'category': ['event', 'activity', 'achievement', 'other'][i % 4],
                'image_url': f'https://via.placeholder.com/400x300/4CAF50/white?text=Mock+Image+{img_id}',
                'caption': f'Community cleanup photo #{img_id}',
                'uploaded_at': datetime.now().isoformat()
            })
    
    response_data = {
        'images': all_images
    }
    
    print(f"Gallery response: {len(all_images)} images")
    if all_images:
        print(f"First image: {all_images[0]}")
    
    return jsonify(response_data)

@app.route('/api/v1/gallery/images', methods=['POST'])
def upload_gallery_image():
    """Mock gallery image upload endpoint."""
    # In a real implementation, this would handle file upload
    # For now, we'll store the image info and create a placeholder
    
    # Get form data
    title = request.form.get('title', 'Untitled')
    description = request.form.get('description', '')
    category = request.form.get('category', 'other')
    
    # Create new image entry
    new_image = {
        'id': f'uploaded-{datetime.now().timestamp():.0f}',
        'title': title,
        'description': description,
        'category': category,
        'image_url': f'https://via.placeholder.com/400x300/2196F3/white?text={title.replace(" ", "+")}',
        'caption': title,
        'uploaded_at': datetime.now().isoformat()
    }
    
    # Add to our storage
    uploaded_images.append(new_image)
    
    print(f"Image uploaded: {title} (ID: {new_image['id']})")
    print(f"Total uploaded images: {len(uploaded_images)}")
    
    return jsonify({
        'success': True,
        'message': 'Image uploaded successfully',
        'image': new_image
    })

@app.route('/api/v1/gallery/images/<image_id>', methods=['DELETE'])
def delete_gallery_image(image_id):
    """Mock gallery image delete endpoint."""
    global uploaded_images
    
    # Try to find and remove the image from uploaded images
    for i, image in enumerate(uploaded_images):
        if image['id'] == image_id:
            uploaded_images.pop(i)
            return jsonify({
                'success': True,
                'message': f'Image {image_id} deleted successfully'
            })
    
    # If not found in uploaded images, just return success (for mock images)
    return jsonify({
        'success': True,
        'message': f'Image {image_id} deleted successfully'
    })


@app.route('/api/v1/gallery/thumbnails/<image_id>', methods=['GET'])
def get_gallery_thumbnail(image_id):
    """Mock gallery thumbnail endpoint."""
    # Return a placeholder image URL or base64 data
    from flask import redirect
    return redirect('https://via.placeholder.com/300x200/4CAF50/white?text=Thumbnail')


@app.route('/api/v1/gallery/images/<image_id>', methods=['GET'])
def get_gallery_image(image_id):
    """Mock gallery full image endpoint."""
    # Return a placeholder image URL or base64 data
    from flask import redirect
    return redirect('https://via.placeholder.com/800x600/4CAF50/white?text=Gallery+Image')


# Admin News endpoints
@app.route('/api/v1/admin/news', methods=['GET'])
def get_admin_news():
    """Get all news articles for admin management."""
    # Check authentication and admin permissions
    auth_header = request.headers.get('Authorization', '')
    token = auth_header.replace('Bearer ', '')
    session = sessions.get(token)
    
    if not session or 'cooperative_admin' not in session.get('roles', []):
        return jsonify({'error': 'Admin access required'}), 403
    
    # Return the same news data but with admin metadata
    import random
    from datetime import datetime, timedelta
    
    # Get existing news articles with admin fields
    response = get_government_news()
    news_data = response.get_json()
    
    # Add admin-specific fields to each article
    for article in news_data['news']:
        article['status'] = random.choice(['published', 'draft', 'archived'])
        article['author'] = f"Admin User {random.randint(1, 3)}"
        article['views'] = random.randint(100, 5000)
        article['created_by'] = session['username']
        article['last_modified'] = datetime.now().isoformat()
    
    return jsonify({
        'news': news_data['news'],
        'total_count': len(news_data['news']),
        'categories': news_data['categories'],
        'statuses': ['published', 'draft', 'archived']
    })


@app.route('/api/v1/admin/news', methods=['POST'])
def create_admin_news():
    """Create a new news article (admin only)."""
    # Check authentication and admin permissions
    auth_header = request.headers.get('Authorization', '')
    token = auth_header.replace('Bearer ', '')
    session = sessions.get(token)
    
    if not session or 'cooperative_admin' not in session.get('roles', []):
        return jsonify({'error': 'Admin access required'}), 403
    
    data = request.get_json()
    
    # Generate new news ID
    news_id = f'news-{datetime.now().timestamp():.0f}'
    
    # Create news article with all fields
    new_article = {
        'id': news_id,
        'title': data.get('title', ''),
        'summary': data.get('summary', ''),
        'content': data.get('content', ''),
        'category': data.get('category', 'agriculture'),
        'source': data.get('source', 'SugandhSetu Admin'),
        'published_date': data.get('published_date', datetime.now().strftime('%Y-%m-%d')),
        'image_url': data.get('image_url', ''),
        'tags': data.get('tags', []),
        'priority': data.get('priority', 'medium'),
        'read_time': data.get('read_time', '3 min read'),
        'status': data.get('status', 'draft'),
        'author': session['username'],
        'views': 0,
        'created_by': session['username'],
        'created_at': datetime.now().isoformat(),
        'last_modified': datetime.now().isoformat(),
        'related_links': data.get('related_links', [])
    }
    
    return jsonify({
        'success': True,
        'message': 'News article created successfully',
        'article': new_article
    })


@app.route('/api/v1/admin/news/<news_id>', methods=['PUT'])
def update_admin_news(news_id):
    """Update a news article (admin only)."""
    # Check authentication and admin permissions
    auth_header = request.headers.get('Authorization', '')
    token = auth_header.replace('Bearer ', '')
    session = sessions.get(token)
    
    if not session or 'cooperative_admin' not in session.get('roles', []):
        return jsonify({'error': 'Admin access required'}), 403
    
    data = request.get_json()
    
    # In a real implementation, this would update the database
    # For mock, we'll just return success with updated data
    updated_article = {
        'id': news_id,
        'title': data.get('title', ''),
        'summary': data.get('summary', ''),
        'content': data.get('content', ''),
        'category': data.get('category', 'agriculture'),
        'source': data.get('source', 'SugandhSetu Admin'),
        'published_date': data.get('published_date', ''),
        'image_url': data.get('image_url', ''),
        'tags': data.get('tags', []),
        'priority': data.get('priority', 'medium'),
        'read_time': data.get('read_time', '3 min read'),
        'status': data.get('status', 'draft'),
        'author': session['username'],
        'last_modified': datetime.now().isoformat(),
        'related_links': data.get('related_links', [])
    }
    
    return jsonify({
        'success': True,
        'message': 'News article updated successfully',
        'article': updated_article
    })


@app.route('/api/v1/admin/news/<news_id>', methods=['DELETE'])
def delete_admin_news(news_id):
    """Delete a news article (admin only)."""
    # Check authentication and admin permissions
    auth_header = request.headers.get('Authorization', '')
    token = auth_header.replace('Bearer ', '')
    session = sessions.get(token)
    
    if not session or 'cooperative_admin' not in session.get('roles', []):
        return jsonify({'error': 'Admin access required'}), 403
    
    # In a real implementation, this would delete from database
    return jsonify({
        'success': True,
        'message': f'News article {news_id} deleted successfully'
    })


@app.route('/api/v1/admin/news/<news_id>/publish', methods=['POST'])
def publish_admin_news(news_id):
    """Publish a news article (admin only)."""
    # Check authentication and admin permissions
    auth_header = request.headers.get('Authorization', '')
    token = auth_header.replace('Bearer ', '')
    session = sessions.get(token)
    
    if not session or 'cooperative_admin' not in session.get('roles', []):
        return jsonify({'error': 'Admin access required'}), 403
    
    return jsonify({
        'success': True,
        'message': f'News article {news_id} published successfully',
        'status': 'published',
        'published_at': datetime.now().isoformat()
    })


# Admin Events endpoints
@app.route('/api/v1/admin/events', methods=['POST'])
def create_admin_event():
    """Create a new event (admin only)."""
    # Check authentication and admin permissions
    auth_header = request.headers.get('Authorization', '')
    token = auth_header.replace('Bearer ', '')
    session = sessions.get(token)
    
    if not session or 'cooperative_admin' not in session.get('roles', []):
        return jsonify({'error': 'Admin access required'}), 403
    
    data = request.get_json()
    
    # Generate new event ID
    event_id = f'event-{datetime.now().timestamp():.0f}'
    
    # Create event with all the detailed fields
    new_event = {
        'id': event_id,
        'title': data.get('title', ''),
        'description': data.get('description', ''),
        'event_date': data.get('event_date', ''),
        'event_time': data.get('event_time', '09:00'),
        'event_type': data.get('event_type', 'cleanup'),
        'location': data.get('location', ''),
        'organizer': data.get('organizer', 'SugandhSetu Team'),
        'contact_info': data.get('contact_info', 'admin@sugandhsetu.org'),
        'contact_phone': data.get('contact_phone', '+91-98765-43210'),
        'duration': data.get('duration', '2 hours'),
        'max_participants': data.get('max_participants', 50),
        'registered_participants': 0,
        'registration_status': 'open',
        'requirements': data.get('requirements', []),
        'benefits': data.get('benefits', [
            'Community service points',
            'Certificate of participation',
            'Refreshments provided'
        ]),
        'agenda': data.get('agenda', []),
        'tags': data.get('tags', [data.get('event_type', 'cleanup'), 'community']),
        'image_url': data.get('image_url', ''),
        'created_at': datetime.now().isoformat(),
        'updated_at': datetime.now().isoformat()
    }
    
    return jsonify({
        'success': True,
        'message': 'Event created successfully',
        'event': new_event
    })


@app.route('/api/v1/admin/events/<event_id>', methods=['PUT'])
def update_admin_event(event_id):
    """Update an event (admin only)."""
    # Check authentication and admin permissions
    auth_header = request.headers.get('Authorization', '')
    token = auth_header.replace('Bearer ', '')
    session = sessions.get(token)
    
    if not session or 'cooperative_admin' not in session.get('roles', []):
        return jsonify({'error': 'Admin access required'}), 403
    
    data = request.get_json()
    
    # In a real implementation, this would update the database
    # For mock, we'll just return success with updated data
    updated_event = {
        'id': event_id,
        'title': data.get('title', ''),
        'description': data.get('description', ''),
        'event_date': data.get('event_date', ''),
        'event_time': data.get('event_time', '09:00'),
        'event_type': data.get('event_type', 'cleanup'),
        'location': data.get('location', ''),
        'organizer': data.get('organizer', 'SugandhSetu Team'),
        'contact_info': data.get('contact_info', 'admin@sugandhsetu.org'),
        'contact_phone': data.get('contact_phone', '+91-98765-43210'),
        'duration': data.get('duration', '2 hours'),
        'max_participants': data.get('max_participants', 50),
        'requirements': data.get('requirements', []),
        'benefits': data.get('benefits', []),
        'agenda': data.get('agenda', []),
        'tags': data.get('tags', []),
        'image_url': data.get('image_url', ''),
        'updated_at': datetime.now().isoformat()
    }
    
    return jsonify({
        'success': True,
        'message': 'Event updated successfully',
        'event': updated_event
    })


@app.route('/api/v1/admin/events/<event_id>', methods=['DELETE'])
def delete_admin_event(event_id):
    """Delete an event (admin only)."""
    # Check authentication and admin permissions
    auth_header = request.headers.get('Authorization', '')
    token = auth_header.replace('Bearer ', '')
    session = sessions.get(token)
    
    if not session or 'cooperative_admin' not in session.get('roles', []):
        return jsonify({'error': 'Admin access required'}), 403
    
    # In a real implementation, this would delete from database
    return jsonify({
        'success': True,
        'message': f'Event {event_id} deleted successfully'
    })


# Government News endpoints
@app.route('/api/v1/news/government', methods=['GET'])
def get_government_news():
    """Get latest government news related to agriculture and waste management."""
    import random
    from datetime import datetime, timedelta
    
    # Sample government news articles
    news_articles = [
        {
            'id': 'news-001',
            'title': 'PM-KISAN Scheme Extended: ₹2,000 Crore Additional Allocation for Farmers',
            'summary': 'Government announces additional funding for PM-KISAN scheme to support more farmers across India with direct income support.',
            'content': 'The Ministry of Agriculture has announced an additional allocation of ₹2,000 crore for the PM-KISAN scheme, extending support to 2 million more farmers. The scheme provides ₹6,000 annually to eligible farmer families through direct bank transfers. This expansion aims to cover small and marginal farmers who were previously excluded from the program.',
            'category': 'agriculture',
            'source': 'Ministry of Agriculture & Farmers Welfare',
            'published_date': (datetime.now() - timedelta(days=1)).strftime('%Y-%m-%d'),
            'image_url': 'https://via.placeholder.com/400x250/4CAF50/white?text=PM-KISAN+Scheme',
            'tags': ['PM-KISAN', 'farmer support', 'direct benefit transfer', 'agriculture policy'],
            'priority': 'high',
            'read_time': '3 min read'
        },
        {
            'id': 'news-002',
            'title': 'New Waste-to-Energy Policy: 500 MW Capacity Target by 2025',
            'summary': 'Government launches comprehensive waste-to-energy policy targeting 500 MW capacity generation from municipal solid waste.',
            'content': 'The Ministry of New and Renewable Energy has unveiled a new waste-to-energy policy aiming to generate 500 MW of electricity from municipal solid waste by 2025. The policy includes incentives for private sector participation, standardized technology guidelines, and financial support for waste segregation infrastructure. This initiative is expected to address both waste management challenges and renewable energy targets.',
            'category': 'waste_management',
            'source': 'Ministry of New & Renewable Energy',
            'published_date': (datetime.now() - timedelta(days=2)).strftime('%Y-%m-%d'),
            'image_url': 'https://via.placeholder.com/400x250/2196F3/white?text=Waste+to+Energy',
            'tags': ['waste-to-energy', 'renewable energy', 'waste management', 'policy'],
            'priority': 'high',
            'read_time': '4 min read'
        },
        {
            'id': 'news-003',
            'title': 'Crop Residue Management: ₹1,200 Crore Subsidy for Bio-Decomposer Technology',
            'summary': 'Central government allocates substantial funds for bio-decomposer technology to tackle crop residue burning.',
            'content': 'The Department of Agriculture and Cooperation has allocated ₹1,200 crore for promoting bio-decomposer technology across Punjab, Haryana, and Uttar Pradesh. This technology converts crop residue into organic manure within 15-20 days, eliminating the need for burning. The subsidy covers 80% of the cost for small farmers and 50% for large farmers.',
            'category': 'agriculture',
            'source': 'Department of Agriculture & Cooperation',
            'published_date': (datetime.now() - timedelta(days=3)).strftime('%Y-%m-%d'),
            'image_url': 'https://via.placeholder.com/400x250/FF9800/white?text=Bio+Decomposer',
            'tags': ['crop residue', 'bio-decomposer', 'stubble burning', 'organic farming'],
            'priority': 'medium',
            'read_time': '5 min read'
        },
        {
            'id': 'news-004',
            'title': 'Swachh Bharat Mission 2.0: Focus on Plastic Waste Management',
            'summary': 'Phase 2 of Swachh Bharat Mission emphasizes plastic waste collection and recycling with new technology partnerships.',
            'content': 'The Ministry of Housing and Urban Affairs has launched Swachh Bharat Mission 2.0 with enhanced focus on plastic waste management. The mission includes partnerships with technology companies for AI-powered waste segregation, mobile apps for waste collection tracking, and incentive programs for citizens participating in plastic waste reduction. Target is to achieve 100% plastic waste collection in urban areas by 2026.',
            'category': 'waste_management',
            'source': 'Ministry of Housing & Urban Affairs',
            'published_date': (datetime.now() - timedelta(days=4)).strftime('%Y-%m-%d'),
            'image_url': 'https://via.placeholder.com/400x250/9C27B0/white?text=Swachh+Bharat+2.0',
            'tags': ['Swachh Bharat', 'plastic waste', 'urban waste', 'recycling'],
            'priority': 'high',
            'read_time': '4 min read'
        },
        {
            'id': 'news-005',
            'title': 'Digital Agriculture Mission: AI-Powered Crop Advisory Services Launched',
            'summary': 'Government launches AI-based crop advisory services providing real-time recommendations to farmers via mobile app.',
            'content': 'The Ministry of Electronics and IT, in collaboration with the Agriculture Ministry, has launched AI-powered crop advisory services under the Digital Agriculture Mission. The service provides personalized recommendations on sowing, fertilizer application, pest management, and harvest timing based on satellite data, weather patterns, and soil conditions. The service is available in 12 regional languages and covers 150 crops.',
            'category': 'agriculture',
            'source': 'Ministry of Electronics & IT',
            'published_date': (datetime.now() - timedelta(days=5)).strftime('%Y-%m-%d'),
            'image_url': 'https://via.placeholder.com/400x250/00BCD4/white?text=Digital+Agriculture',
            'tags': ['digital agriculture', 'AI', 'crop advisory', 'technology'],
            'priority': 'medium',
            'read_time': '3 min read'
        },
        {
            'id': 'news-006',
            'title': 'Extended Producer Responsibility: New Rules for E-Waste Management',
            'summary': 'Environment Ministry introduces stricter EPR guidelines for electronic waste with mandatory collection targets.',
            'content': 'The Ministry of Environment, Forest and Climate Change has notified new Extended Producer Responsibility (EPR) rules for e-waste management. Manufacturers and importers must now achieve 70% collection targets by 2025, up from the current 60%. The rules include digital tracking systems, authorized recycler networks, and penalties for non-compliance. This is expected to formalize the e-waste recycling sector and create employment opportunities.',
            'category': 'waste_management',
            'source': 'Ministry of Environment, Forest & Climate Change',
            'published_date': (datetime.now() - timedelta(days=6)).strftime('%Y-%m-%d'),
            'image_url': 'https://via.placeholder.com/400x250/795548/white?text=E-Waste+EPR',
            'tags': ['e-waste', 'EPR', 'recycling', 'environment'],
            'priority': 'medium',
            'read_time': '4 min read'
        },
        {
            'id': 'news-007',
            'title': 'Organic Farming Promotion: ₹800 Crore Package for Certification and Marketing',
            'summary': 'Government announces comprehensive package to boost organic farming with focus on certification and market linkages.',
            'content': 'The Agriculture Ministry has announced an ₹800 crore package to promote organic farming across India. The package includes subsidized organic certification, establishment of organic input production units, creation of organic clusters, and development of marketing infrastructure. Special emphasis is given to northeastern states and tribal areas. The initiative aims to double organic farming area to 2 million hectares by 2027.',
            'category': 'agriculture',
            'source': 'Ministry of Agriculture & Farmers Welfare',
            'published_date': (datetime.now() - timedelta(days=7)).strftime('%Y-%m-%d'),
            'image_url': 'https://via.placeholder.com/400x250/8BC34A/white?text=Organic+Farming',
            'tags': ['organic farming', 'certification', 'sustainable agriculture', 'marketing'],
            'priority': 'medium',
            'read_time': '3 min read'
        },
        {
            'id': 'news-008',
            'title': 'Solid Waste Management Rules 2024: Mandatory Waste Segregation at Source',
            'summary': 'Updated solid waste management rules make source segregation mandatory with penalties for non-compliance.',
            'content': 'The Environment Ministry has notified updated Solid Waste Management Rules 2024, making waste segregation at source mandatory for all households and commercial establishments. The rules introduce a three-tier penalty structure, digital waste tracking systems, and mandatory composting for organic waste. Urban local bodies must achieve 100% door-to-door collection and processing by December 2025.',
            'category': 'waste_management',
            'source': 'Ministry of Environment, Forest & Climate Change',
            'published_date': (datetime.now() - timedelta(days=8)).strftime('%Y-%m-%d'),
            'image_url': 'https://via.placeholder.com/400x250/607D8B/white?text=Waste+Segregation',
            'tags': ['solid waste', 'segregation', 'waste management rules', 'compliance'],
            'priority': 'high',
            'read_time': '5 min read'
        }
    ]
    
    # Apply filters
    category = request.args.get('category')  # 'agriculture' or 'waste_management'
    limit = int(request.args.get('limit', 10))
    
    filtered_news = news_articles
    if category:
        filtered_news = [article for article in news_articles if article['category'] == category]
    
    # Sort by priority and date
    filtered_news.sort(key=lambda x: (x['priority'] == 'high', x['published_date']), reverse=True)
    
    return jsonify({
        'news': filtered_news[:limit],
        'total_count': len(filtered_news),
        'categories': ['agriculture', 'waste_management']
    })


@app.route('/api/v1/news/government/<news_id>', methods=['GET'])
def get_government_news_detail(news_id):
    """Get detailed government news article."""
    # In a real implementation, this would fetch from database
    # For mock, return detailed version of the article
    
    detailed_article = {
        'id': news_id,
        'title': 'PM-KISAN Scheme Extended: ₹2,000 Crore Additional Allocation for Farmers',
        'summary': 'Government announces additional funding for PM-KISAN scheme to support more farmers across India with direct income support.',
        'content': '''The Ministry of Agriculture has announced an additional allocation of ₹2,000 crore for the PM-KISAN scheme, extending support to 2 million more farmers. The scheme provides ₹6,000 annually to eligible farmer families through direct bank transfers.

This expansion aims to cover small and marginal farmers who were previously excluded from the program. The additional funding will be distributed over the next two years, with priority given to farmers in drought-affected and economically backward regions.

Key highlights of the expansion:
• Coverage extended to 2 million additional farmers
• Priority for small and marginal farmers
• Enhanced digital infrastructure for faster payments
• Integration with other welfare schemes
• Special focus on women farmers and tribal communities

The scheme has already benefited over 11 crore farmers since its launch, with total disbursements exceeding ₹2.2 lakh crore. The government aims to achieve 100% coverage of eligible farmers by 2025.

Agriculture Minister stated that this expansion is part of the government's commitment to doubling farmers' income and ensuring food security for the nation.''',
        'category': 'agriculture',
        'source': 'Ministry of Agriculture & Farmers Welfare',
        'published_date': (datetime.now() - timedelta(days=1)).strftime('%Y-%m-%d'),
        'image_url': 'https://via.placeholder.com/600x400/4CAF50/white?text=PM-KISAN+Scheme+Details',
        'tags': ['PM-KISAN', 'farmer support', 'direct benefit transfer', 'agriculture policy'],
        'priority': 'high',
        'read_time': '5 min read',
        'related_links': [
            {'title': 'PM-KISAN Official Portal', 'url': 'https://pmkisan.gov.in'},
            {'title': 'Farmer Registration Guide', 'url': '#'},
            {'title': 'Eligibility Criteria', 'url': '#'}
        ]
    }
    
    return jsonify(detailed_article)


# Notifications endpoints
@app.route('/api/v1/notifications', methods=['GET'])
def get_notifications():
    """Mock notifications endpoint."""
    import random
    from datetime import datetime, timedelta
    
    notifications = []
    for i in range(15):
        date = datetime.now() - timedelta(hours=random.randint(1, 72))
        notifications.append({
            'id': f'notif-{i+1:03d}',
            'title': f'Notification #{i+1}',
            'message': f'This is a sample notification message #{i+1}',
            'type': random.choice(['info', 'success', 'warning']),
            'read': random.choice([True, False]),
            'created_at': date.isoformat()
        })
    
    return jsonify({
        'notifications': notifications
    })


@app.route('/api/v1/notifications/<notification_id>/read', methods=['POST'])
def mark_notification_read(notification_id):
    """Mock mark notification as read endpoint."""
    return jsonify({
        'success': True,
        'message': 'Notification marked as read'
    })


# Admin Notification Management endpoints
@app.route('/api/v1/admin/notifications', methods=['GET'])
def get_admin_notifications():
    """Get all notifications for admin management."""
    # Check authentication and admin permissions
    auth_header = request.headers.get('Authorization', '')
    token = auth_header.replace('Bearer ', '')
    session = sessions.get(token)
    
    if not session or 'cooperative_admin' not in session.get('roles', []):
        return jsonify({'error': 'Admin access required'}), 403
    
    import random
    from datetime import datetime, timedelta
    
    # Generate comprehensive notification data for admin management
    notification_types = ['info', 'success', 'warning', 'error', 'announcement', 'system', 'event', 'milestone']
    priorities = ['low', 'medium', 'high', 'urgent']
    statuses = ['draft', 'scheduled', 'sent', 'archived']
    
    notifications = []
    for i in range(25):
        created_date = datetime.now() - timedelta(days=random.randint(0, 30))
        scheduled_date = created_date + timedelta(hours=random.randint(1, 48)) if random.choice([True, False]) else None
        
        notification_type = random.choice(notification_types)
        priority = random.choice(priorities)
        status = random.choice(statuses)
        
        # Generate type-specific content
        if notification_type == 'announcement':
            title = f'Important Announcement #{i+1}'
            message = f'We are pleased to announce new features and improvements to the SugandhSetu platform. This announcement contains important information for all users.'
        elif notification_type == 'system':
            title = f'System Maintenance Notice #{i+1}'
            message = f'Scheduled system maintenance will be performed on {(datetime.now() + timedelta(days=random.randint(1, 7))).strftime("%B %d, %Y")}. Please plan accordingly.'
        elif notification_type == 'event':
            title = f'Upcoming Event Reminder #{i+1}'
            message = f'Don\'t forget about the upcoming community cleanup event. Registration is still open and we encourage all members to participate.'
        elif notification_type == 'milestone':
            title = f'Platform Milestone Achieved #{i+1}'
            message = f'Congratulations! Our community has reached a new milestone in waste collection and environmental impact. Thank you for your participation.'
        else:
            title = f'{notification_type.title()} Notification #{i+1}'
            message = f'This is a {notification_type} notification message with important information for platform users.'
        
        notifications.append({
            'id': f'admin-notif-{i+1:03d}',
            'title': title,
            'message': message,
            'type': notification_type,
            'priority': priority,
            'status': status,
            'target_audience': random.choice(['all_users', 'farmers', 'admins', 'stakeholders', 'active_users']),
            'scheduled_date': scheduled_date.isoformat() if scheduled_date else None,
            'sent_date': created_date.isoformat() if status == 'sent' else None,
            'created_at': created_date.isoformat(),
            'created_by': session['username'],
            'recipients_count': random.randint(50, 500) if status == 'sent' else 0,
            'read_count': random.randint(10, 400) if status == 'sent' else 0,
            'click_count': random.randint(5, 200) if status == 'sent' else 0,
            'tags': random.sample(['urgent', 'maintenance', 'feature', 'event', 'milestone', 'community'], random.randint(1, 3))
        })
    
    # Apply filters
    type_filter = request.args.get('type')
    status_filter = request.args.get('status')
    priority_filter = request.args.get('priority')
    
    if type_filter:
        notifications = [n for n in notifications if n['type'] == type_filter]
    if status_filter:
        notifications = [n for n in notifications if n['status'] == status_filter]
    if priority_filter:
        notifications = [n for n in notifications if n['priority'] == priority_filter]
    
    # Sort by creation date (newest first)
    notifications.sort(key=lambda x: x['created_at'], reverse=True)
    
    return jsonify({
        'notifications': notifications,
        'total_count': len(notifications),
        'types': notification_types,
        'priorities': priorities,
        'statuses': statuses,
        'target_audiences': ['all_users', 'farmers', 'admins', 'stakeholders', 'active_users']
    })


@app.route('/api/v1/admin/notifications', methods=['POST'])
def create_admin_notification():
    """Create a new notification (admin only)."""
    # Check authentication and admin permissions
    auth_header = request.headers.get('Authorization', '')
    token = auth_header.replace('Bearer ', '')
    session = sessions.get(token)
    
    if not session or 'cooperative_admin' not in session.get('roles', []):
        return jsonify({'error': 'Admin access required'}), 403
    
    data = request.get_json()
    
    # Generate new notification ID
    notification_id = f'admin-notif-{datetime.now().timestamp():.0f}'
    
    # Create notification with all fields
    new_notification = {
        'id': notification_id,
        'title': data.get('title', ''),
        'message': data.get('message', ''),
        'type': data.get('type', 'info'),
        'priority': data.get('priority', 'medium'),
        'status': data.get('status', 'draft'),
        'target_audience': data.get('target_audience', 'all_users'),
        'scheduled_date': data.get('scheduled_date'),
        'tags': data.get('tags', []),
        'created_at': datetime.now().isoformat(),
        'created_by': session['username'],
        'recipients_count': 0,
        'read_count': 0,
        'click_count': 0
    }
    
    return jsonify({
        'success': True,
        'message': 'Notification created successfully',
        'notification': new_notification
    })


@app.route('/api/v1/admin/notifications/<notification_id>', methods=['PUT'])
def update_admin_notification(notification_id):
    """Update a notification (admin only)."""
    # Check authentication and admin permissions
    auth_header = request.headers.get('Authorization', '')
    token = auth_header.replace('Bearer ', '')
    session = sessions.get(token)
    
    if not session or 'cooperative_admin' not in session.get('roles', []):
        return jsonify({'error': 'Admin access required'}), 403
    
    data = request.get_json()
    
    # In a real implementation, this would update the database
    updated_notification = {
        'id': notification_id,
        'title': data.get('title', ''),
        'message': data.get('message', ''),
        'type': data.get('type', 'info'),
        'priority': data.get('priority', 'medium'),
        'status': data.get('status', 'draft'),
        'target_audience': data.get('target_audience', 'all_users'),
        'scheduled_date': data.get('scheduled_date'),
        'tags': data.get('tags', []),
        'updated_at': datetime.now().isoformat(),
        'updated_by': session['username']
    }
    
    return jsonify({
        'success': True,
        'message': 'Notification updated successfully',
        'notification': updated_notification
    })


@app.route('/api/v1/admin/notifications/<notification_id>', methods=['DELETE'])
def delete_admin_notification(notification_id):
    """Delete a notification (admin only)."""
    # Check authentication and admin permissions
    auth_header = request.headers.get('Authorization', '')
    token = auth_header.replace('Bearer ', '')
    session = sessions.get(token)
    
    if not session or 'cooperative_admin' not in session.get('roles', []):
        return jsonify({'error': 'Admin access required'}), 403
    
    # In a real implementation, this would delete from database
    return jsonify({
        'success': True,
        'message': f'Notification {notification_id} deleted successfully'
    })


@app.route('/api/v1/admin/notifications/<notification_id>/send', methods=['POST'])
def send_admin_notification(notification_id):
    """Send a notification immediately (admin only)."""
    # Check authentication and admin permissions
    auth_header = request.headers.get('Authorization', '')
    token = auth_header.replace('Bearer ', '')
    session = sessions.get(token)
    
    if not session or 'cooperative_admin' not in session.get('roles', []):
        return jsonify({'error': 'Admin access required'}), 403
    
    import random
    
    # Simulate sending notification
    recipients_count = random.randint(100, 1000)
    
    return jsonify({
        'success': True,
        'message': f'Notification {notification_id} sent successfully',
        'status': 'sent',
        'sent_at': datetime.now().isoformat(),
        'recipients_count': recipients_count
    })


@app.route('/api/v1/admin/notifications/<notification_id>/schedule', methods=['POST'])
def schedule_admin_notification(notification_id):
    """Schedule a notification for later sending (admin only)."""
    # Check authentication and admin permissions
    auth_header = request.headers.get('Authorization', '')
    token = auth_header.replace('Bearer ', '')
    session = sessions.get(token)
    
    if not session or 'cooperative_admin' not in session.get('roles', []):
        return jsonify({'error': 'Admin access required'}), 403
    
    data = request.get_json()
    scheduled_date = data.get('scheduled_date')
    
    return jsonify({
        'success': True,
        'message': f'Notification {notification_id} scheduled successfully',
        'status': 'scheduled',
        'scheduled_date': scheduled_date
    })


@app.route('/api/v1/admin/notifications/analytics', methods=['GET'])
def get_notification_analytics():
    """Get notification analytics (admin only)."""
    # Check authentication and admin permissions
    auth_header = request.headers.get('Authorization', '')
    token = auth_header.replace('Bearer ', '')
    session = sessions.get(token)
    
    if not session or 'cooperative_admin' not in session.get('roles', []):
        return jsonify({'error': 'Admin access required'}), 403
    
    import random
    from datetime import datetime, timedelta
    
    # Generate mock analytics data
    analytics = {
        'total_notifications': 156,
        'sent_notifications': 89,
        'scheduled_notifications': 12,
        'draft_notifications': 55,
        'total_recipients': 12450,
        'total_opens': 8920,
        'total_clicks': 3456,
        'open_rate': 71.6,
        'click_rate': 27.8,
        'engagement_by_type': {
            'info': {'sent': 25, 'opens': 18, 'clicks': 8},
            'announcement': {'sent': 15, 'opens': 13, 'clicks': 9},
            'system': {'sent': 20, 'opens': 12, 'clicks': 4},
            'event': {'sent': 18, 'opens': 16, 'clicks': 12},
            'milestone': {'sent': 11, 'opens': 10, 'clicks': 7}
        },
        'daily_stats': []
    }
    
    # Generate daily stats for the last 30 days
    for i in range(30):
        date = datetime.now() - timedelta(days=i)
        analytics['daily_stats'].append({
            'date': date.strftime('%Y-%m-%d'),
            'sent': random.randint(0, 8),
            'opens': random.randint(0, 50),
            'clicks': random.randint(0, 25)
        })
    
    analytics['daily_stats'].reverse()  # Chronological order
    
    return jsonify(analytics)


if __name__ == '__main__':
    print("\n" + "="*60)
    print("Mock API Server Starting")
    print("="*60)
    print("\nTest Credentials:")
    print("  Username: farmer1 / admin1 / stakeholder1")
    print("  Password: password123")
    print("\nAPI Endpoints:")
    print("  Health: http://localhost:5000/api/v1/health")
    print("  Login:  http://localhost:5000/api/v1/auth/login")
    print("\n" + "="*60 + "\n")
    
    app.run(host='0.0.0.0', port=5000, debug=True)
