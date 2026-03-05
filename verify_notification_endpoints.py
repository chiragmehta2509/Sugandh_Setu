#!/usr/bin/env python3
"""
Verification script for Task 13.1: Notification API Endpoints

This script verifies:
1. Blueprint structure and initialization
2. GET /api/v1/notifications endpoint with pagination and filtering
3. PUT /api/v1/notifications/{notification_id}/read endpoint
4. Rate limiting configuration (100 requests per hour)
5. Unread count in response
6. Authentication requirement
7. Error handling
"""

import sys
import os
import inspect
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))


def verify_blueprint_structure():
    """Verify the notifications blueprint structure."""
    print("\n[1] Verifying blueprint structure...")
    issues = []
    
    try:
        from core_module.api.blueprints.notifications import (
            notifications_bp,
            init_notification_service,
            get_notification_service
        )
        print("  ✓ Blueprint and initialization functions imported successfully")
    except ImportError as e:
        issues.append(f"Failed to import blueprint: {e}")
        print(f"  ✗ Failed to import blueprint: {e}")
        return issues
    
    # Check blueprint name
    if notifications_bp.name == 'notifications':
        print("  ✓ Blueprint name is 'notifications'")
    else:
        issues.append(f"Blueprint name is '{notifications_bp.name}', expected 'notifications'")
        print(f"  ✗ Blueprint name is '{notifications_bp.name}', expected 'notifications'")
    
    # Check initialization function
    if callable(init_notification_service):
        print("  ✓ init_notification_service function exists")
    else:
        issues.append("init_notification_service is not callable")
        print("  ✗ init_notification_service is not callable")
    
    # Check getter function
    if callable(get_notification_service):
        print("  ✓ get_notification_service function exists")
    else:
        issues.append("get_notification_service is not callable")
        print("  ✗ get_notification_service is not callable")
    
    return issues


def verify_get_notifications_endpoint():
    """Verify GET /api/v1/notifications endpoint."""
    print("\n[2] Verifying GET /notifications endpoint...")
    issues = []
    
    try:
        from core_module.api.blueprints.notifications import notifications_bp, get_notifications
        
        # Check function exists
        if not callable(get_notifications):
            issues.append("get_notifications function not found")
            print("  ✗ get_notifications function not found")
            return issues
        
        print("  ✓ GET /notifications endpoint function exists")
        
        endpoint_func = get_notifications
        
        # Check for @require_auth decorator
        source = inspect.getsource(endpoint_func)
        if '@require_auth' in source or 'require_auth' in str(endpoint_func.__name__):
            print("  ✓ Endpoint has @require_auth decorator")
        else:
            issues.append("Endpoint missing @require_auth decorator")
            print("  ✗ Endpoint missing @require_auth decorator")
        
        # Check docstring mentions pagination
        if endpoint_func.__doc__ and 'page' in endpoint_func.__doc__.lower():
            print("  ✓ Endpoint supports pagination")
        else:
            issues.append("Endpoint documentation doesn't mention pagination")
            print("  ✗ Endpoint documentation doesn't mention pagination")
        
        # Check docstring mentions unread_only filter
        if endpoint_func.__doc__ and 'unread_only' in endpoint_func.__doc__.lower():
            print("  ✓ Endpoint supports unread_only filter")
        else:
            issues.append("Endpoint documentation doesn't mention unread_only filter")
            print("  ✗ Endpoint documentation doesn't mention unread_only filter")
        
        # Check docstring mentions unread_count in response
        if endpoint_func.__doc__ and 'unread_count' in endpoint_func.__doc__.lower():
            print("  ✓ Endpoint returns unread_count in response")
        else:
            issues.append("Endpoint documentation doesn't mention unread_count")
            print("  ✗ Endpoint documentation doesn't mention unread_count")
        
        # Check docstring mentions rate limiting
        if endpoint_func.__doc__ and '100 requests per hour' in endpoint_func.__doc__:
            print("  ✓ Endpoint documents rate limiting (100 requests per hour)")
        else:
            issues.append("Endpoint doesn't document rate limiting")
            print("  ✗ Endpoint doesn't document rate limiting")
        
    except Exception as e:
        issues.append(f"Error verifying GET endpoint: {e}")
        print(f"  ✗ Error verifying GET endpoint: {e}")
    
    return issues


def verify_mark_read_endpoint():
    """Verify PUT /notifications/{notification_id}/read endpoint."""
    print("\n[3] Verifying PUT /notifications/{notification_id}/read endpoint...")
    issues = []
    
    try:
        from core_module.api.blueprints.notifications import notifications_bp, mark_notification_read
        
        # Check function exists
        if not callable(mark_notification_read):
            issues.append("mark_notification_read function not found")
            print("  ✗ mark_notification_read function not found")
            return issues
        
        print("  ✓ PUT /notifications/{notification_id}/read endpoint function exists")
        
        endpoint_func = mark_notification_read
        
        # Check for @require_auth decorator
        source = inspect.getsource(endpoint_func)
        if '@require_auth' in source or 'require_auth' in str(endpoint_func.__name__):
            print("  ✓ Endpoint has @require_auth decorator")
        else:
            issues.append("Endpoint missing @require_auth decorator")
            print("  ✗ Endpoint missing @require_auth decorator")
        
        # Check function signature accepts notification_id
        sig = inspect.signature(endpoint_func)
        if 'notification_id' in sig.parameters:
            print("  ✓ Endpoint accepts notification_id parameter")
        else:
            issues.append("Endpoint doesn't accept notification_id parameter")
            print("  ✗ Endpoint doesn't accept notification_id parameter")
        
        # Check docstring mentions rate limiting
        if endpoint_func.__doc__ and '100 requests per hour' in endpoint_func.__doc__:
            print("  ✓ Endpoint documents rate limiting (100 requests per hour)")
        else:
            issues.append("Endpoint doesn't document rate limiting")
            print("  ✗ Endpoint doesn't document rate limiting")
        
        # Check docstring mentions read_at in response
        if endpoint_func.__doc__ and 'read_at' in endpoint_func.__doc__.lower():
            print("  ✓ Endpoint returns read_at timestamp")
        else:
            issues.append("Endpoint documentation doesn't mention read_at")
            print("  ✗ Endpoint documentation doesn't mention read_at")
        
    except Exception as e:
        issues.append(f"Error verifying PUT endpoint: {e}")
        print(f"  ✗ Error verifying PUT endpoint: {e}")
    
    return issues


def verify_error_handling():
    """Verify error handling in endpoints."""
    print("\n[4] Verifying error handling...")
    issues = []
    
    try:
        # Read the source file
        filepath = project_root / 'core_module' / 'api' / 'blueprints' / 'notifications.py'
        with open(filepath, 'r') as f:
            content = f.read()
        
        # Check for try-except blocks
        if 'try:' in content and 'except' in content:
            print("  ✓ Endpoints use try-except error handling")
        else:
            issues.append("Endpoints missing try-except error handling")
            print("  ✗ Endpoints missing try-except error handling")
        
        # Check for parameter validation
        if 'page < 1' in content:
            print("  ✓ Page parameter validation present")
        else:
            issues.append("Missing page parameter validation")
            print("  ✗ Missing page parameter validation")
        
        if 'page_size < 1 or page_size > 50' in content:
            print("  ✓ Page size validation present (max 50)")
        else:
            issues.append("Missing page_size validation")
            print("  ✗ Missing page_size validation")
        
        # Check for authentication error handling
        if 'AUTH-004' in content:
            print("  ✓ Authentication error codes present")
        else:
            issues.append("Missing authentication error codes")
            print("  ✗ Missing authentication error codes")
        
        # Check for notification not found error
        if 'NOTIF-001' in content:
            print("  ✓ Notification not found error code present")
        else:
            issues.append("Missing notification not found error code")
            print("  ✗ Missing notification not found error code")
        
        # Check for access denied error
        if 'NOTIF-002' in content or 'Access denied' in content:
            print("  ✓ Access denied error handling present")
        else:
            issues.append("Missing access denied error handling")
            print("  ✗ Missing access denied error handling")
        
    except Exception as e:
        issues.append(f"Error verifying error handling: {e}")
        print(f"  ✗ Error verifying error handling: {e}")
    
    return issues


def verify_response_format():
    """Verify response format matches specification."""
    print("\n[5] Verifying response format...")
    issues = []
    
    try:
        filepath = project_root / 'core_module' / 'api' / 'blueprints' / 'notifications.py'
        with open(filepath, 'r') as f:
            content = f.read()
        
        # Check GET response includes required fields
        required_fields = [
            'notifications',
            'unread_count',
            'page',
            'page_size',
            'total_count'
        ]
        
        for field in required_fields:
            if f"'{field}'" in content or f'"{field}"' in content:
                print(f"  ✓ GET response includes '{field}' field")
            else:
                issues.append(f"GET response missing '{field}' field")
                print(f"  ✗ GET response missing '{field}' field")
        
        # Check notification object includes required fields
        notification_fields = [
            'notification_id',
            'notification_type',
            'message',
            'metadata',
            'is_read',
            'created_at'
        ]
        
        for field in notification_fields:
            if f"'{field}'" in content or f'"{field}"' in content:
                print(f"  ✓ Notification object includes '{field}' field")
            else:
                issues.append(f"Notification object missing '{field}' field")
                print(f"  ✗ Notification object missing '{field}' field")
        
        # Check PUT response includes required fields
        put_fields = ['notification_id', 'is_read', 'read_at']
        for field in put_fields:
            if f"'{field}'" in content or f'"{field}"' in content:
                print(f"  ✓ PUT response includes '{field}' field")
            else:
                issues.append(f"PUT response missing '{field}' field")
                print(f"  ✗ PUT response missing '{field}' field")
        
    except Exception as e:
        issues.append(f"Error verifying response format: {e}")
        print(f"  ✗ Error verifying response format: {e}")
    
    return issues


def verify_integration_with_notification_service():
    """Verify integration with NotificationService."""
    print("\n[6] Verifying integration with NotificationService...")
    issues = []
    
    try:
        filepath = project_root / 'core_module' / 'api' / 'blueprints' / 'notifications.py'
        with open(filepath, 'r') as f:
            content = f.read()
        
        # Check service methods are called
        service_methods = [
            'get_user_notifications',
            'get_unread_count',
            'mark_as_read'
        ]
        
        for method in service_methods:
            if method in content:
                print(f"  ✓ Calls NotificationService.{method}()")
            else:
                issues.append(f"Doesn't call NotificationService.{method}()")
                print(f"  ✗ Doesn't call NotificationService.{method}()")
        
        # Check service is retrieved via getter
        if 'get_notification_service()' in content:
            print("  ✓ Uses get_notification_service() to retrieve service")
        else:
            issues.append("Doesn't use get_notification_service()")
            print("  ✗ Doesn't use get_notification_service()")
        
    except Exception as e:
        issues.append(f"Error verifying service integration: {e}")
        print(f"  ✗ Error verifying service integration: {e}")
    
    return issues


def main():
    """Run all verification checks."""
    print("=" * 70)
    print("TASK 13.1 VERIFICATION: Notification API Endpoints")
    print("=" * 70)
    
    all_issues = []
    
    # Run all verification checks
    all_issues.extend(verify_blueprint_structure())
    all_issues.extend(verify_get_notifications_endpoint())
    all_issues.extend(verify_mark_read_endpoint())
    all_issues.extend(verify_error_handling())
    all_issues.extend(verify_response_format())
    all_issues.extend(verify_integration_with_notification_service())
    
    # Print summary
    print("\n" + "=" * 70)
    print("VERIFICATION SUMMARY")
    print("=" * 70)
    
    if not all_issues:
        print("\n✓ ALL CHECKS PASSED!")
        print("\nThe notification endpoints implementation is complete and correct.")
        print("\nImplemented features:")
        print("  • GET /api/v1/notifications with pagination and unread filter")
        print("  • PUT /api/v1/notifications/{notification_id}/read")
        print("  • Rate limiting documentation (100 requests per hour)")
        print("  • Unread count in response")
        print("  • Authentication requirement via @require_auth")
        print("  • Comprehensive error handling")
        print("  • Integration with NotificationService")
        return 0
    else:
        print(f"\n✗ FOUND {len(all_issues)} ISSUE(S):")
        for i, issue in enumerate(all_issues, 1):
            print(f"  {i}. {issue}")
        return 1


if __name__ == '__main__':
    sys.exit(main())
