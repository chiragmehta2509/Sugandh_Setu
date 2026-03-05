"""
Notifications module for managing user notifications.

This module provides:
- NotificationService for creating and managing notifications
- Notification delivery with retry logic
- Email notification support
- Pagination and read/unread tracking
"""

from core_module.notifications.service import (
    NotificationService,
    NotificationType,
    Notification
)

__all__ = [
    'NotificationService',
    'NotificationType',
    'Notification'
]
