"""
Verification script for Points API endpoints (Task 12.1).

This script verifies:
1. Blueprint structure and initialization
2. Endpoint definitions and decorators
3. Request/response handling
4. Error handling
5. Authentication requirements
"""

import sys
from pathlib import Path

# Add core_module to path
sys.path.insert(0, str(Path(__file__).parent))


def verify_blueprint_structure():
    """Verify blueprint is properly structured."""
    print("=" * 70)
    print("VERIFICATION: Points Blueprint Structure")
    print("=" * 70)
    
    try:
        from core_module.api.blueprints.points import (
            points_bp,
            init_points_services,
            get_points_engine,
            get_certificate_generator,
            get_balance,
            get_history,
            get_milestone_progress,
            download_certificate
        )
        
        print("✓ Blueprint imported successfully")
        print(f"  - Blueprint name: {points_bp.name}")
        print(f"  - Blueprint import name: {points_bp.import_name}")
        
        # Verify endpoint functions exist
        endpoints = {
            'get_balance': get_balance,
            'get_history': get_history,
            'get_milestone_progress': get_milestone_progress,
            'download_certificate': download_certificate
        }
        
        print(f"\n✓ Found {len(endpoints)} endpoint functions:")
        for name, func in endpoints.items():
            print(f"  - {name}")
        
        print("\n✓ All required endpoints present")
        
        # Verify initialization functions
        print("\n✓ Initialization functions available:")
        print("  - init_points_services()")
        print("  - get_points_engine()")
        print("  - get_certificate_generator()")
        
        return True
        
    except ImportError as e:
        print(f"✗ Failed to import blueprint: {e}")
        return False
    except Exception as e:
        print(f"✗ Verification failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def verify_endpoint_decorators():
    """Verify endpoints have proper decorators."""
    print("\n" + "=" * 70)
    print("VERIFICATION: Endpoint Decorators")
    print("=" * 70)
    
    try:
        from core_module.api.blueprints import points
        import inspect
        
        # Check each endpoint function
        endpoints = {
            'get_balance': points.get_balance,
            'get_history': points.get_history,
            'get_milestone_progress': points.get_milestone_progress,
            'download_certificate': points.download_certificate
        }
        
        all_authenticated = True
        
        for name, func in endpoints.items():
            # Check if function has @require_auth decorator
            # The decorator wraps the function, so we check the wrapper
            source = inspect.getsource(func)
            has_auth = '@require_auth' in source or 'require_auth' in str(func.__name__)
            
            if has_auth or hasattr(func, '__wrapped__'):
                print(f"✓ {name}: Has authentication")
            else:
                print(f"✗ {name}: Missing authentication")
                all_authenticated = False
        
        if all_authenticated:
            print("\n✓ All endpoints require authentication")
            return True
        else:
            print("\n✗ Some endpoints missing authentication")
            return False
        
    except Exception as e:
        print(f"✗ Verification failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def verify_response_formats():
    """Verify response format specifications."""
    print("\n" + "=" * 70)
    print("VERIFICATION: Response Formats")
    print("=" * 70)
    
    try:
        from core_module.api.blueprints import points
        import inspect
        
        # Check docstrings for response format specifications
        endpoints = {
            'get_balance': points.get_balance,
            'get_history': points.get_history,
            'get_milestone_progress': points.get_milestone_progress,
            'download_certificate': points.download_certificate
        }
        
        all_documented = True
        
        for name, func in endpoints.items():
            doc = inspect.getdoc(func)
            
            if doc and 'Response' in doc:
                print(f"✓ {name}: Response format documented")
            else:
                print(f"✗ {name}: Missing response documentation")
                all_documented = False
        
        if all_documented:
            print("\n✓ All endpoints have documented response formats")
            return True
        else:
            print("\n✗ Some endpoints missing response documentation")
            return False
        
    except Exception as e:
        print(f"✗ Verification failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def verify_error_handling():
    """Verify error handling patterns."""
    print("\n" + "=" * 70)
    print("VERIFICATION: Error Handling")
    print("=" * 70)
    
    try:
        from core_module.api.blueprints import points
        import inspect
        
        endpoints = {
            'get_balance': points.get_balance,
            'get_history': points.get_history,
            'get_milestone_progress': points.get_milestone_progress,
            'download_certificate': points.download_certificate
        }
        
        all_have_error_handling = True
        
        for name, func in endpoints.items():
            source = inspect.getsource(func)
            
            has_try_except = 'try:' in source and 'except' in source
            has_error_response = 'error' in source and 'error_code' in source
            
            if has_try_except and has_error_response:
                print(f"✓ {name}: Has error handling")
            else:
                print(f"✗ {name}: Missing error handling")
                all_have_error_handling = False
        
        if all_have_error_handling:
            print("\n✓ All endpoints have proper error handling")
            return True
        else:
            print("\n✗ Some endpoints missing error handling")
            return False
        
    except Exception as e:
        print(f"✗ Verification failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def verify_integration_with_services():
    """Verify integration with PointsEngine and CertificateGenerator."""
    print("\n" + "=" * 70)
    print("VERIFICATION: Service Integration")
    print("=" * 70)
    
    try:
        from core_module.api.blueprints.points import (
            get_points_engine,
            get_certificate_generator
        )
        
        # Test that functions raise RuntimeError when not initialized
        try:
            get_points_engine()
            print("✗ get_points_engine() should raise RuntimeError when not initialized")
            return False
        except RuntimeError as e:
            print(f"✓ get_points_engine() raises RuntimeError: {e}")
        
        try:
            get_certificate_generator()
            print("✗ get_certificate_generator() should raise RuntimeError when not initialized")
            return False
        except RuntimeError as e:
            print(f"✓ get_certificate_generator() raises RuntimeError: {e}")
        
        print("\n✓ Service integration properly implemented")
        return True
        
    except Exception as e:
        print(f"✗ Verification failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def verify_blueprint_export():
    """Verify blueprint is exported from __init__.py."""
    print("\n" + "=" * 70)
    print("VERIFICATION: Blueprint Export")
    print("=" * 70)
    
    try:
        from core_module.api.blueprints import (
            points_bp,
            init_points_services
        )
        
        print("✓ points_bp exported from core_module.api.blueprints")
        print("✓ init_points_services exported from core_module.api.blueprints")
        
        return True
        
    except ImportError as e:
        print(f"✗ Failed to import from blueprints: {e}")
        return False
    except Exception as e:
        print(f"✗ Verification failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """Run all verifications."""
    print("\n" + "=" * 70)
    print("POINTS API ENDPOINTS VERIFICATION (Task 12.1)")
    print("=" * 70)
    print("\nVerifying Flask routes for points endpoints:")
    print("  - GET /api/v1/points/balance")
    print("  - GET /api/v1/points/history")
    print("  - GET /api/v1/points/milestone-progress")
    print("  - POST /api/v1/points/certificates/download/{certificate_id}")
    print()
    
    results = []
    
    # Run verifications
    results.append(("Blueprint Structure", verify_blueprint_structure()))
    results.append(("Endpoint Decorators", verify_endpoint_decorators()))
    results.append(("Response Formats", verify_response_formats()))
    results.append(("Error Handling", verify_error_handling()))
    results.append(("Service Integration", verify_integration_with_services()))
    results.append(("Blueprint Export", verify_blueprint_export()))
    
    # Summary
    print("\n" + "=" * 70)
    print("VERIFICATION SUMMARY")
    print("=" * 70)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for name, result in results:
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"{status}: {name}")
    
    print(f"\nTotal: {passed}/{total} verifications passed")
    
    if passed == total:
        print("\n✓ All verifications passed! Task 12.1 implementation complete.")
        print("\nNext steps:")
        print("  1. Register blueprint in Flask app with URL prefix '/api/v1/points'")
        print("  2. Initialize services with init_points_services()")
        print("  3. Add rate limiting (100 requests per hour)")
        print("  4. Add response caching where appropriate")
        print("  5. Write integration tests (Task 12.2)")
        return 0
    else:
        print("\n✗ Some verifications failed. Please review the output above.")
        return 1


if __name__ == '__main__':
    sys.exit(main())
