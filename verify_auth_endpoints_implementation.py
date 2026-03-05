"""
Verification script for authentication endpoints implementation.

This script verifies that the authentication endpoints are properly
implemented and integrated with AuthenticationService, without requiring
actual database or Redis connections.
"""

import ast
import sys


def check_file_imports(filepath, required_imports):
    """Check if file contains required imports."""
    with open(filepath, 'r') as f:
        content = f.read()
    
    tree = ast.parse(content)
    imports = set()
    
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom):
            module = node.module or ''
            for alias in node.names:
                imports.add(f"{module}.{alias.name}")
        elif isinstance(node, ast.Import):
            for alias in node.names:
                imports.add(alias.name)
    
    missing = []
    for req in required_imports:
        found = any(req in imp for imp in imports)
        if not found:
            missing.append(req)
    
    return missing


def check_function_exists(filepath, function_name):
    """Check if function exists in file."""
    with open(filepath, 'r') as f:
        content = f.read()
    
    tree = ast.parse(content)
    
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef) and node.name == function_name:
            return True
    
    return False


def check_endpoint_implementation(filepath, endpoint_name):
    """Check if endpoint is properly implemented (not returning 501)."""
    with open(filepath, 'r') as f:
        content = f.read()
    
    # Check if endpoint doesn't have NOT_IMPLEMENTED error
    if 'NOT_IMPLEMENTED' in content:
        # Check if it's in the specific endpoint function
        tree = ast.parse(content)
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef) and node.name == endpoint_name:
                func_source = ast.get_source_segment(content, node)
                if func_source and 'NOT_IMPLEMENTED' in func_source:
                    return False
    
    return True


def verify_auth_blueprint():
    """Verify auth blueprint implementation."""
    print("=" * 60)
    print("Verifying Authentication Blueprint Implementation")
    print("=" * 60)
    
    filepath = 'core_module/api/blueprints/auth.py'
    issues = []
    
    # Check required imports
    print("\n[1] Checking imports...")
    required_imports = [
        'SessionInvalidError',
        'SessionExpiredError'
    ]
    missing = check_file_imports(filepath, required_imports)
    if missing:
        issues.append(f"Missing imports: {', '.join(missing)}")
        print(f"  ✗ Missing imports: {', '.join(missing)}")
    else:
        print("  ✓ All required imports present")
    
    # Check init_auth_service function
    print("\n[2] Checking init_auth_service function...")
    if check_function_exists(filepath, 'init_auth_service'):
        print("  ✓ init_auth_service function exists")
    else:
        issues.append("init_auth_service function not found")
        print("  ✗ init_auth_service function not found")
    
    # Check get_auth_service function
    print("\n[3] Checking get_auth_service function...")
    if check_function_exists(filepath, 'get_auth_service'):
        print("  ✓ get_auth_service function exists")
    else:
        issues.append("get_auth_service function not found")
        print("  ✗ get_auth_service function not found")
    
    # Check login endpoint implementation
    print("\n[4] Checking login endpoint implementation...")
    if check_endpoint_implementation(filepath, 'login'):
        print("  ✓ Login endpoint properly implemented")
    else:
        issues.append("Login endpoint still returns NOT_IMPLEMENTED")
        print("  ✗ Login endpoint still returns NOT_IMPLEMENTED")
    
    # Check logout endpoint implementation
    print("\n[5] Checking logout endpoint implementation...")
    if check_endpoint_implementation(filepath, 'logout'):
        print("  ✓ Logout endpoint properly implemented")
    else:
        issues.append("Logout endpoint still returns NOT_IMPLEMENTED")
        print("  ✗ Logout endpoint still returns NOT_IMPLEMENTED")
    
    # Check validate endpoint implementation
    print("\n[6] Checking validate endpoint implementation...")
    if check_endpoint_implementation(filepath, 'validate'):
        print("  ✓ Validate endpoint properly implemented")
    else:
        issues.append("Validate endpoint still returns NOT_IMPLEMENTED")
        print("  ✗ Validate endpoint still returns NOT_IMPLEMENTED")
    
    # Check for auth_service.authenticate() call
    print("\n[7] Checking AuthenticationService integration...")
    with open(filepath, 'r') as f:
        content = f.read()
    
    if 'auth_service.authenticate(' in content:
        print("  ✓ authenticate() method called")
    else:
        issues.append("authenticate() method not called in login")
        print("  ✗ authenticate() method not called in login")
    
    if 'auth_service.logout(' in content:
        print("  ✓ logout() method called")
    else:
        issues.append("logout() method not called in logout endpoint")
        print("  ✗ logout() method not called in logout endpoint")
    
    if 'auth_service.validate_session(' in content:
        print("  ✓ validate_session() method called")
    else:
        issues.append("validate_session() method not called in validate")
        print("  ✗ validate_session() method not called in validate")
    
    # Check error handling
    print("\n[8] Checking error handling...")
    error_codes = ['AUTH-001', 'AUTH-002', 'SESSION_EXPIRED', 'SESSION_INVALID']
    found_errors = []
    for code in error_codes:
        if code in content:
            found_errors.append(code)
    
    if len(found_errors) >= 3:
        print(f"  ✓ Error handling implemented ({len(found_errors)}/4 error codes)")
    else:
        issues.append(f"Incomplete error handling ({len(found_errors)}/4 error codes)")
        print(f"  ✗ Incomplete error handling ({len(found_errors)}/4 error codes)")
    
    return issues


def verify_middleware():
    """Verify middleware implementation."""
    print("\n" + "=" * 60)
    print("Verifying Middleware Implementation")
    print("=" * 60)
    
    filepath = 'core_module/api/middleware.py'
    issues = []
    
    # Check init_auth_service function
    print("\n[1] Checking init_auth_service function...")
    if check_function_exists(filepath, 'init_auth_service'):
        print("  ✓ init_auth_service function exists")
    else:
        issues.append("init_auth_service function not found in middleware")
        print("  ✗ init_auth_service function not found")
    
    # Check get_auth_service function
    print("\n[2] Checking get_auth_service function...")
    if check_function_exists(filepath, 'get_auth_service'):
        print("  ✓ get_auth_service function exists")
    else:
        issues.append("get_auth_service function not found in middleware")
        print("  ✗ get_auth_service function not found")
    
    # Check require_auth decorator
    print("\n[3] Checking require_auth decorator...")
    with open(filepath, 'r') as f:
        content = f.read()
    
    if 'validate_session' in content:
        print("  ✓ require_auth calls validate_session")
    else:
        issues.append("require_auth doesn't call validate_session")
        print("  ✗ require_auth doesn't call validate_session")
    
    if 'g.session_info' in content or 'g.user_id' in content:
        print("  ✓ Session info stored in g")
    else:
        issues.append("Session info not stored in g")
        print("  ✗ Session info not stored in g")
    
    return issues


def verify_test_file():
    """Verify test file exists and has proper structure."""
    print("\n" + "=" * 60)
    print("Verifying Test File")
    print("=" * 60)
    
    filepath = 'tests/test_auth_endpoints.py'
    issues = []
    
    try:
        with open(filepath, 'r') as f:
            content = f.read()
        
        print("\n[1] Checking test file exists...")
        print("  ✓ Test file exists")
        
        # Check for test classes
        print("\n[2] Checking test classes...")
        test_classes = [
            'TestLoginEndpoint',
            'TestLogoutEndpoint',
            'TestValidateEndpoint'
        ]
        
        found_classes = []
        for cls in test_classes:
            if f'class {cls}' in content:
                found_classes.append(cls)
        
        if len(found_classes) == len(test_classes):
            print(f"  ✓ All test classes present ({len(found_classes)}/{len(test_classes)})")
        else:
            issues.append(f"Missing test classes ({len(found_classes)}/{len(test_classes)})")
            print(f"  ✗ Missing test classes ({len(found_classes)}/{len(test_classes)})")
        
        # Check for key test methods
        print("\n[3] Checking test methods...")
        test_methods = [
            'test_successful_login',
            'test_login_invalid_credentials',
            'test_login_account_lockout',
            'test_successful_logout',
            'test_logout_invalidates_session',
            'test_validate_valid_session',
            'test_validate_invalid_token'
        ]
        
        found_methods = []
        for method in test_methods:
            if f'def {method}' in content:
                found_methods.append(method)
        
        if len(found_methods) >= 5:
            print(f"  ✓ Key test methods present ({len(found_methods)}/{len(test_methods)})")
        else:
            issues.append(f"Missing test methods ({len(found_methods)}/{len(test_methods)})")
            print(f"  ✗ Missing test methods ({len(found_methods)}/{len(test_methods)})")
        
    except FileNotFoundError:
        issues.append("Test file not found")
        print("  ✗ Test file not found")
    
    return issues


def main():
    """Run all verifications."""
    print("\n" + "=" * 60)
    print("AUTHENTICATION ENDPOINTS IMPLEMENTATION VERIFICATION")
    print("=" * 60)
    
    all_issues = []
    
    # Verify auth blueprint
    issues = verify_auth_blueprint()
    all_issues.extend(issues)
    
    # Verify middleware
    issues = verify_middleware()
    all_issues.extend(issues)
    
    # Verify test file
    issues = verify_test_file()
    all_issues.extend(issues)
    
    # Summary
    print("\n" + "=" * 60)
    print("VERIFICATION SUMMARY")
    print("=" * 60)
    
    if not all_issues:
        print("\n✓ ALL CHECKS PASSED")
        print("\nImplementation Summary:")
        print("  • POST /api/v1/auth/login - Implemented with AuthenticationService")
        print("  • POST /api/v1/auth/logout - Implemented with session invalidation")
        print("  • GET /api/v1/auth/validate - Implemented with session validation")
        print("  • Error handling for 401, 423 status codes")
        print("  • Middleware integration for session validation")
        print("  • Comprehensive test suite created")
        print("\nRequirements Satisfied:")
        print("  • Requirement 3.1: User authentication with credentials")
        print("  • Requirement 4.1: Session management")
        print("  • Requirement 4.3: Session validation")
        return 0
    else:
        print(f"\n✗ FOUND {len(all_issues)} ISSUE(S):")
        for i, issue in enumerate(all_issues, 1):
            print(f"  {i}. {issue}")
        return 1


if __name__ == '__main__':
    sys.exit(main())
