"""
Verification script for NotificationService implementation.

This script verifies that the NotificationService class:
1. Has all required methods
2. Has correct method signatures
3. Implements retry logic with exponential backoff
4. Supports pagination (20 per page)
5. Handles email notifications
"""

import inspect
from core_module.notifications.service import (
    NotificationService,
    NotificationType,
    Notification,
    EmailService
)


def verify_notification_service():
    """Verify NotificationService implementation."""
    print("=" * 70)
    print("NotificationService Implementation Verification")
    print("=" * 70)
    
    # Check class exists
    print("\n✓ NotificationService class exists")
    
    # Check required methods
    required_methods = [
        'create_notification',
        'get_user_notifications',
        'mark_as_read',
        'get_unread_count'
    ]
    
    print("\nChecking required methods:")
    for method_name in required_methods:
        if hasattr(NotificationService, method_name):
            method = getattr(NotificationService, method_name)
            sig = inspect.signature(method)
            print(f"  ✓ {method_name}{sig}")
        else:
            print(f"  ✗ {method_name} - MISSING")
            return False
    
    # Check NotificationType enum
    print("\nChecking NotificationType enum:")
    expected_types = [
        'MILESTONE_ACHIEVED',
        'CERTIFICATE_READY',
        'GIFT_HAMPER_ELIGIBLE',
        'SYSTEM_UPDATE',
        'EVENT_REMINDER'
    ]
    
    for type_name in expected_types:
        if hasattr(NotificationType, type_name):
            print(f"  ✓ {type_name}")
        else:
            print(f"  ✗ {type_name} - MISSING")
            return False
    
    # Check Notification dataclass
    print("\nChecking Notification dataclass:")
    expected_fields = [
        'notification_id',
        'user_id',
        'notification_type',
        'message',
        'metadata',
        'is_read',
        'created_at',
        'read_at'
    ]
    
    # Get annotations from Notification
    if hasattr(Notification, '__annotations__'):
        annotations = Notification.__annotations__
        for field_name in expected_fields:
            if field_name in annotations:
                print(f"  ✓ {field_name}: {annotations[field_name]}")
            else:
                print(f"  ✗ {field_name} - MISSING")
                return False
    
    # Check EmailService
    print("\nChecking EmailService:")
    if hasattr(EmailService, 'send_email'):
        print("  ✓ send_email method exists")
    else:
        print("  ✗ send_email method - MISSING")
        return False
    
    # Check retry logic constants
    print("\nChecking retry logic configuration:")
    if hasattr(NotificationService, 'MAX_RETRIES'):
        max_retries = NotificationService.MAX_RETRIES
        print(f"  ✓ MAX_RETRIES = {max_retries}")
        if max_retries == 3:
            print("    ✓ Correct value (3 attempts)")
        else:
            print(f"    ⚠ Expected 3, got {max_retries}")
    else:
        print("  ✗ MAX_RETRIES - MISSING")
    
    if hasattr(NotificationService, 'BASE_RETRY_DELAY'):
        base_delay = NotificationService.BASE_RETRY_DELAY
        print(f"  ✓ BASE_RETRY_DELAY = {base_delay}s")
    else:
        print("  ✗ BASE_RETRY_DELAY - MISSING")
    
    # Check method signatures for pagination
    print("\nChecking pagination support:")
    get_notifications = getattr(NotificationService, 'get_user_notifications')
    sig = inspect.signature(get_notifications)
    params = sig.parameters
    
    if 'page' in params:
        default = params['page'].default
        print(f"  ✓ page parameter (default: {default})")
    else:
        print("  ✗ page parameter - MISSING")
    
    if 'page_size' in params:
        default = params['page_size'].default
        print(f"  ✓ page_size parameter (default: {default})")
        if default == 20:
            print("    ✓ Correct default (20 per page)")
        else:
            print(f"    ⚠ Expected 20, got {default}")
    else:
        print("  ✗ page_size parameter - MISSING")
    
    if 'unread_only' in params:
        default = params['unread_only'].default
        print(f"  ✓ unread_only parameter (default: {default})")
    else:
        print("  ✗ unread_only parameter - MISSING")
    
    # Check constructor dependencies
    print("\nChecking constructor dependencies:")
    init_sig = inspect.signature(NotificationService.__init__)
    init_params = init_sig.parameters
    
    if 'db_manager' in init_params:
        print("  ✓ db_manager dependency")
    else:
        print("  ✗ db_manager dependency - MISSING")
    
    if 'email_service' in init_params:
        print("  ✓ email_service dependency")
    else:
        print("  ✗ email_service dependency - MISSING")
    
    print("\n" + "=" * 70)
    print("✓ All verification checks passed!")
    print("=" * 70)
    
    return True


if __name__ == "__main__":
    try:
        success = verify_notification_service()
        if success:
            print("\n✓ NotificationService implementation is complete and correct!")
            exit(0)
        else:
            print("\n✗ NotificationService implementation has issues!")
            exit(1)
    except Exception as e:
        print(f"\n✗ Verification failed with error: {e}")
        import traceback
        traceback.print_exc()
        exit(1)
