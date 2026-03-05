# Notification Service

The Notification Service manages user notifications for the SugandhSetu platform, including milestone achievements, certificate availability, gift hamper eligibility, system updates, and event reminders.

## Features

- **Multiple Notification Types**: Support for milestone achievements, certificates, gift hampers, system updates, and event reminders
- **Immediate Delivery**: Notifications are delivered to the Notification Center immediately upon creation
- **Email Integration**: Optional email notifications with automatic retry logic
- **Pagination**: Support for paginated notification lists (20 per page by default)
- **Read/Unread Tracking**: Track notification read status with timestamps
- **Retry Logic**: Exponential backoff retry mechanism (3 attempts) for failed deliveries
- **Metadata Storage**: Flexible JSONB metadata field for notification-specific data

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                  NotificationService                         │
│                                                              │
│  - create_notification()                                     │
│  - get_user_notifications()                                  │
│  - mark_as_read()                                           │
│  - get_unread_count()                                       │
└─────────────────────────────────────────────────────────────┘
                    │                    │
                    │                    │
                    ▼                    ▼
        ┌──────────────────┐  ┌──────────────────┐
        │  DatabaseManager │  │  EmailService    │
        └──────────────────┘  └──────────────────┘
                    │
                    ▼
        ┌──────────────────────────────┐
        │  PostgreSQL Database         │
        │  - notifications table       │
        └──────────────────────────────┘
```

## Usage

### Basic Usage

```python
from core_module.notifications.service import (
    NotificationService,
    NotificationType,
    EmailService
)
from core_module.database.manager import DatabaseManager
from config import Config

# Initialize dependencies
config = Config()
db_manager = DatabaseManager(config.database)
email_service = EmailService()

# Create notification service
notification_service = NotificationService(db_manager, email_service)

# Create a notification
notification = notification_service.create_notification(
    user_id="550e8400-e29b-41d4-a716-446655440000",
    notification_type=NotificationType.MILESTONE_ACHIEVED,
    message="Congratulations! You've reached 500 points!",
    metadata={
        'points': 500,
        'milestone': 'certificate'
    }
)

print(f"Created notification: {notification.notification_id}")
```

### Retrieving Notifications

```python
# Get all notifications (paginated)
notifications = notification_service.get_user_notifications(
    user_id="550e8400-e29b-41d4-a716-446655440000",
    page=1,
    page_size=20
)

# Get only unread notifications
unread_notifications = notification_service.get_user_notifications(
    user_id="550e8400-e29b-41d4-a716-446655440000",
    page=1,
    page_size=20,
    unread_only=True
)

# Get unread count
unread_count = notification_service.get_unread_count(
    user_id="550e8400-e29b-41d4-a716-446655440000"
)
```

### Marking as Read

```python
# Mark a notification as read
notification_service.mark_as_read(
    notification_id="123e4567-e89b-12d3-a456-426614174000"
)
```

## Notification Types

The service supports the following notification types:

| Type | Value | Description |
|------|-------|-------------|
| `MILESTONE_ACHIEVED` | `milestone_achieved` | User reached a points milestone |
| `CERTIFICATE_READY` | `certificate_ready` | Certificate is available for download |
| `GIFT_HAMPER_ELIGIBLE` | `gift_hamper_eligible` | User is eligible for gift hamper |
| `SYSTEM_UPDATE` | `system_update` | System announcement or update |
| `EVENT_REMINDER` | `event_reminder` | Reminder for upcoming event |

## Data Models

### Notification

```python
@dataclass
class Notification:
    notification_id: str          # UUID
    user_id: str                  # User UUID
    notification_type: NotificationType
    message: str                  # Notification message
    metadata: Dict[str, Any]      # Additional data (JSONB)
    is_read: bool                 # Read status
    created_at: datetime          # Creation timestamp
    read_at: Optional[datetime]   # Read timestamp (if read)
```

### Example Metadata

Different notification types use different metadata structures:

**Milestone Achievement:**
```python
{
    'points': 500,
    'milestone': 'certificate',
    'achievement_date': '2024-01-15'
}
```

**Certificate Ready:**
```python
{
    'certificate_id': '123e4567-e89b-12d3-a456-426614174000',
    'milestone_points': 500
}
```

**Gift Hamper Eligible:**
```python
{
    'points': 1000,
    'contact_email': 'rewards@sugandhsetu.org'
}
```

## Retry Logic

The service implements exponential backoff retry logic for failed notification deliveries:

- **Max Retries**: 3 attempts
- **Base Delay**: 1.0 seconds
- **Backoff Strategy**: Exponential (1s, 2s, 4s)

```python
# Retry delays
Attempt 1: Immediate
Attempt 2: 1 second delay
Attempt 3: 2 seconds delay
Attempt 4: 4 seconds delay (final attempt)
```

If all retries fail, an exception is raised with details about the failure.

## Email Integration

The service integrates with an EmailService for sending email notifications:

- Emails are sent automatically when notifications are created
- Email failures do not affect in-app notification creation
- Email sending is non-blocking and logged
- User email addresses are retrieved from the database

### Email Format

Emails are formatted based on notification type:

**Subject Format:**
- Milestone: "🎉 Milestone Achievement - SugandhSetu"
- Certificate: "🏆 Your Certificate is Ready - SugandhSetu"
- Gift Hamper: "🎁 Gift Hamper Eligibility - SugandhSetu"
- System Update: "📢 System Update - SugandhSetu"
- Event Reminder: "📅 Event Reminder - SugandhSetu"

**Body Format:**
```
Dear [User Name],

[Notification Message]

[Type-specific details]

Thank you for your continued participation in SugandhSetu!

Best regards,
The SugandhSetu Team
```

## Database Schema

The service uses the `notifications` table:

```sql
CREATE TABLE notifications (
    notification_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
    notification_type VARCHAR(50) NOT NULL,
    message TEXT NOT NULL,
    metadata JSONB,
    is_read BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    read_at TIMESTAMP WITH TIME ZONE
);

CREATE INDEX idx_notifications_user_id ON notifications(user_id);
CREATE INDEX idx_notifications_created_at ON notifications(created_at DESC);
CREATE INDEX idx_notifications_unread ON notifications(user_id, is_read) WHERE is_read = FALSE;
```

## Performance Considerations

- **Pagination**: Default page size is 20 notifications, maximum is 100
- **Indexes**: Optimized indexes for user_id, created_at, and unread status
- **Caching**: Consider caching unread counts for frequently accessed users
- **Email Async**: Email sending should be moved to a background queue in production

## Error Handling

The service handles various error scenarios:

- **Empty user_id or message**: Raises `ValueError`
- **Database failures**: Implements retry logic with exponential backoff
- **Email failures**: Logged but do not affect notification creation
- **Invalid pagination**: Raises `ValueError` for invalid page/page_size

## Testing

Run the verification script:

```bash
python verify_notification_service.py
```

Run the demo script:

```bash
python examples/notification_service_demo.py
```

## Requirements Validation

This implementation validates the following requirements:

- **Requirement 3**: Notifications Center
  - Display all notifications in reverse chronological order
  - Show unread indicators
  - Mark notifications as read
  - Support pagination (20 per page)

- **Requirement 9**: Milestone Rewards - Gift Hamper Notification
  - Create gift hamper eligibility notification at 1000 points
  - Display in Notification Center
  - Include claiming instructions

- **Requirement 28**: Notification Delivery
  - Create notifications within 10 seconds
  - Deliver to Notification Center immediately
  - Send email within 5 minutes (if enabled)
  - Retry failed deliveries up to 3 times with exponential backoff

## Future Enhancements

- **Push Notifications**: Add support for mobile push notifications
- **SMS Notifications**: Add SMS delivery channel
- **Notification Preferences**: Allow users to configure notification preferences
- **Batch Operations**: Support bulk notification creation
- **Analytics**: Track notification open rates and engagement
- **Templates**: Use template engine for email formatting
- **Background Queue**: Move email sending to Celery or similar queue

## Dependencies

- `core_module.database.manager.DatabaseManager`: Database operations
- `psycopg2`: PostgreSQL database driver
- Python 3.9+

## License

Part of the SugandhSetu platform.
