"""
Notification Service for managing user notifications.

This module handles:
- Creating notifications for milestone achievements, certificates, and system updates
- Delivering notifications to the Notification Center
- Sending email notifications (if enabled)
- Marking notifications as read/unread
- Pagination for notification lists (20 per page)
- Retry logic with exponential backoff (3 attempts)
"""

import logging
import time
from dataclasses import dataclass
from datetime import datetime
from typing import List, Optional, Dict, Any
from enum import Enum

from core_module.database.manager import DatabaseManager


logger = logging.getLogger(__name__)


class NotificationType(Enum):
    """Notification type enumeration."""
    MILESTONE_ACHIEVED = "milestone_achieved"
    CERTIFICATE_READY = "certificate_ready"
    GIFT_HAMPER_ELIGIBLE = "gift_hamper_eligible"
    SYSTEM_UPDATE = "system_update"
    EVENT_REMINDER = "event_reminder"


@dataclass
class Notification:
    """Represents a notification record."""
    notification_id: str
    user_id: str
    notification_type: NotificationType
    message: str
    metadata: Dict[str, Any]
    is_read: bool
    created_at: datetime
    read_at: Optional[datetime]


class EmailService:
    """
    Mock email service for sending notification emails.
    
    In production, this would integrate with an actual email provider
    (e.g., SendGrid, AWS SES, SMTP server).
    """
    
    def __init__(self):
        """Initialize email service."""
        logger.info("EmailService initialized (mock implementation)")
    
    def send_email(
        self,
        to_email: str,
        subject: str,
        body: str,
        html_body: Optional[str] = None
    ) -> bool:
        """
        Send an email notification.
        
        Args:
            to_email: Recipient email address
            subject: Email subject
            body: Plain text email body
            html_body: Optional HTML email body
            
        Returns:
            True if email sent successfully, False otherwise
        """
        # Mock implementation - log the email
        logger.info(
            f"[MOCK] Sending email to {to_email}: {subject}"
        )
        logger.debug(f"Email body: {body}")
        
        # In production, this would actually send the email
        # For now, we'll simulate success
        return True


class NotificationService:
    """
    Notification Service for managing user notifications.
    
    Responsibilities:
    - Create notifications for milestone achievements within 10 seconds
    - Deliver notifications to Notification Center immediately
    - Send email notifications within 5 minutes (if enabled)
    - Mark notifications as read/unread
    - Support pagination for notification lists (20 per page)
    - Retry failed deliveries up to 3 times with exponential backoff
    """
    
    MAX_RETRIES = 3
    BASE_RETRY_DELAY = 1.0  # seconds
    
    def __init__(self, db_manager: DatabaseManager, email_service: Optional[EmailService] = None):
        """
        Initialize notification service with dependencies.
        
        Args:
            db_manager: DatabaseManager instance for database operations
            email_service: Optional EmailService for sending email notifications
        """
        self.db_manager = db_manager
        self.email_service = email_service or EmailService()
        logger.info("NotificationService initialized")
    
    def create_notification(
        self,
        user_id: str,
        notification_type: NotificationType,
        message: str,
        metadata: Optional[Dict[str, Any]] = None
    ) -> Notification:
        """
        Create and deliver notification.
        
        Creates a notification in the database and optionally sends an email.
        Implements retry logic with exponential backoff for failed deliveries.
        
        Args:
            user_id: User UUID
            notification_type: Type of notification
            message: Notification message text
            metadata: Optional metadata dictionary (stored as JSONB)
            
        Returns:
            Notification object with created notification details
            
        Raises:
            ValueError: If user_id or message is empty
            QueryExecutionError: If database operation fails after retries
        """
        if not user_id:
            raise ValueError("user_id cannot be empty")
        if not message:
            raise ValueError("message cannot be empty")
        
        if metadata is None:
            metadata = {}
        
        # Convert enum to string for database storage
        notification_type_str = notification_type.value
        
        # Retry logic with exponential backoff
        last_error = None
        for attempt in range(self.MAX_RETRIES):
            try:
                # Insert notification into database
                query = """
                    INSERT INTO notifications 
                        (user_id, notification_type, message, metadata, is_read)
                    VALUES 
                        (%(user_id)s, %(notification_type)s, %(message)s, %(metadata)s, FALSE)
                    RETURNING notification_id, created_at
                """
                
                result = self.db_manager.execute_query(
                    query,
                    {
                        'user_id': user_id,
                        'notification_type': notification_type_str,
                        'message': message,
                        'metadata': metadata
                    }
                )
                
                if not result.rows:
                    raise Exception("Failed to insert notification")
                
                notification_id = result.rows[0]['notification_id']
                created_at = result.rows[0]['created_at']
                
                logger.info(
                    f"Created notification {notification_id} for user {user_id}: "
                    f"{notification_type_str}"
                )
                
                # Attempt to send email notification (non-blocking)
                self._send_email_notification(
                    user_id,
                    notification_type,
                    message,
                    metadata
                )
                
                return Notification(
                    notification_id=str(notification_id),
                    user_id=user_id,
                    notification_type=notification_type,
                    message=message,
                    metadata=metadata,
                    is_read=False,
                    created_at=created_at,
                    read_at=None
                )
                
            except Exception as e:
                last_error = e
                if attempt < self.MAX_RETRIES - 1:
                    # Calculate exponential backoff delay
                    delay = self.BASE_RETRY_DELAY * (2 ** attempt)
                    logger.warning(
                        f"Failed to create notification (attempt {attempt + 1}/{self.MAX_RETRIES}): {e}. "
                        f"Retrying in {delay}s..."
                    )
                    time.sleep(delay)
                else:
                    logger.error(
                        f"Failed to create notification after {self.MAX_RETRIES} attempts: {e}"
                    )
        
        # If we get here, all retries failed
        raise Exception(f"Failed to create notification after {self.MAX_RETRIES} attempts: {last_error}")
    
    def get_user_notifications(
        self,
        user_id: str,
        page: int = 1,
        page_size: int = 20,
        unread_only: bool = False
    ) -> List[Notification]:
        """
        Get paginated notifications for user.
        
        Args:
            user_id: User UUID
            page: Page number (1-indexed)
            page_size: Number of notifications per page (default: 20)
            unread_only: If True, return only unread notifications
            
        Returns:
            List of Notification objects in reverse chronological order
            
        Raises:
            ValueError: If page or page_size is invalid
        """
        if page < 1:
            raise ValueError(f"Page must be >= 1, got {page}")
        if page_size < 1 or page_size > 100:
            raise ValueError(f"Page size must be between 1 and 100, got {page_size}")
        
        offset = (page - 1) * page_size
        
        # Build query with optional unread filter
        query = """
            SELECT 
                notification_id,
                user_id,
                notification_type,
                message,
                metadata,
                is_read,
                created_at,
                read_at
            FROM notifications
            WHERE user_id = %(user_id)s
        """
        
        if unread_only:
            query += " AND is_read = FALSE"
        
        query += """
            ORDER BY created_at DESC
            LIMIT %(limit)s OFFSET %(offset)s
        """
        
        result = self.db_manager.execute_query(
            query,
            {
                'user_id': user_id,
                'limit': page_size,
                'offset': offset
            }
        )
        
        notifications = [
            Notification(
                notification_id=str(row['notification_id']),
                user_id=str(row['user_id']),
                notification_type=NotificationType(row['notification_type']),
                message=row['message'],
                metadata=row['metadata'] or {},
                is_read=row['is_read'],
                created_at=row['created_at'],
                read_at=row['read_at']
            )
            for row in result.rows
        ]
        
        logger.debug(
            f"Retrieved {len(notifications)} notifications for user {user_id} "
            f"(page {page}, size {page_size}, unread_only={unread_only})"
        )
        
        return notifications
    
    def mark_as_read(self, notification_id: str) -> None:
        """
        Mark notification as read.
        
        Args:
            notification_id: Notification UUID
            
        Raises:
            ValueError: If notification_id is empty
            QueryExecutionError: If database operation fails
        """
        if not notification_id:
            raise ValueError("notification_id cannot be empty")
        
        query = """
            UPDATE notifications
            SET is_read = TRUE, read_at = NOW()
            WHERE notification_id = %(notification_id)s
              AND is_read = FALSE
        """
        
        result = self.db_manager.execute_query(
            query,
            {'notification_id': notification_id}
        )
        
        if result.rowcount > 0:
            logger.info(f"Marked notification {notification_id} as read")
        else:
            logger.debug(
                f"Notification {notification_id} was already read or does not exist"
            )
    
    def get_unread_count(self, user_id: str) -> int:
        """
        Get count of unread notifications for user.
        
        Args:
            user_id: User UUID
            
        Returns:
            Number of unread notifications
        """
        query = """
            SELECT COUNT(*) as unread_count
            FROM notifications
            WHERE user_id = %(user_id)s
              AND is_read = FALSE
        """
        
        result = self.db_manager.execute_query(
            query,
            {'user_id': user_id}
        )
        
        unread_count = result.rows[0]['unread_count'] if result.rows else 0
        logger.debug(f"User {user_id} has {unread_count} unread notifications")
        
        return unread_count
    
    # Private helper methods
    
    def _send_email_notification(
        self,
        user_id: str,
        notification_type: NotificationType,
        message: str,
        metadata: Dict[str, Any]
    ) -> None:
        """
        Send email notification to user (non-blocking).
        
        This method attempts to send an email but does not raise exceptions
        if email delivery fails. Email failures are logged but do not affect
        the in-app notification creation.
        
        Args:
            user_id: User UUID
            notification_type: Type of notification
            message: Notification message
            metadata: Notification metadata
        """
        try:
            # Get user email from database
            email_query = """
                SELECT email, name
                FROM users
                WHERE user_id = %(user_id)s
            """
            
            email_result = self.db_manager.execute_query(
                email_query,
                {'user_id': user_id}
            )
            
            if not email_result.rows:
                logger.warning(f"User {user_id} not found, cannot send email")
                return
            
            user_email = email_result.rows[0].get('email')
            user_name = email_result.rows[0].get('name', 'User')
            
            if not user_email:
                logger.debug(f"User {user_id} has no email address")
                return
            
            # Format email subject and body based on notification type
            subject = self._format_email_subject(notification_type)
            body = self._format_email_body(user_name, notification_type, message, metadata)
            
            # Send email
            success = self.email_service.send_email(
                to_email=user_email,
                subject=subject,
                body=body
            )
            
            if success:
                logger.info(f"Email notification sent to {user_email}")
            else:
                logger.warning(f"Failed to send email notification to {user_email}")
                
        except Exception as e:
            # Log error but don't raise - email is optional
            logger.error(f"Error sending email notification: {e}")
    
    def _format_email_subject(self, notification_type: NotificationType) -> str:
        """Format email subject based on notification type."""
        subject_map = {
            NotificationType.MILESTONE_ACHIEVED: "🎉 Milestone Achievement - SugandhSetu",
            NotificationType.CERTIFICATE_READY: "🏆 Your Certificate is Ready - SugandhSetu",
            NotificationType.GIFT_HAMPER_ELIGIBLE: "🎁 Gift Hamper Eligibility - SugandhSetu",
            NotificationType.SYSTEM_UPDATE: "📢 System Update - SugandhSetu",
            NotificationType.EVENT_REMINDER: "📅 Event Reminder - SugandhSetu"
        }
        return subject_map.get(notification_type, "Notification - SugandhSetu")
    
    def _format_email_body(
        self,
        user_name: str,
        notification_type: NotificationType,
        message: str,
        metadata: Dict[str, Any]
    ) -> str:
        """Format email body with notification details."""
        body = f"Dear {user_name},\n\n"
        body += f"{message}\n\n"
        
        # Add type-specific details
        if notification_type == NotificationType.MILESTONE_ACHIEVED:
            points = metadata.get('points', 'N/A')
            body += f"You have reached {points} points!\n\n"
        elif notification_type == NotificationType.CERTIFICATE_READY:
            body += "Log in to your account to download your certificate.\n\n"
        elif notification_type == NotificationType.GIFT_HAMPER_ELIGIBLE:
            body += "Please contact us to claim your gift hamper.\n\n"
        
        body += "Thank you for your continued participation in SugandhSetu!\n\n"
        body += "Best regards,\n"
        body += "The SugandhSetu Team"
        
        return body
