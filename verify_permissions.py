"""
Quick verification script to check if permissions module works correctly.
"""

import sys

try:
    # Test imports
    from core_module.auth.permissions import (
        Role,
        Permission,
        PERMISSIONS,
        get_permissions_for_role,
        get_permissions_for_roles,
        has_permission,
        validate_role,
        get_all_roles,
    )
    
    print("✓ All imports successful")
    
    # Test basic functionality
    print("\n--- Testing Basic Functionality ---")
    
    # Test role definitions
    roles = get_all_roles()
    print(f"✓ Found {len(roles)} roles: {roles}")
    assert len(roles) == 3, "Should have exactly 3 roles"
    
    # Test permission retrieval
    farmer_perms = get_permissions_for_role(Role.FARMER)
    print(f"✓ Farmer has {len(farmer_perms)} permissions")
    assert len(farmer_perms) == 4, "Farmer should have 4 permissions"
    
    admin_perms = get_permissions_for_role(Role.COOPERATIVE_ADMIN)
    print(f"✓ Cooperative admin has {len(admin_perms)} permissions")
    assert len(admin_perms) == 4, "Cooperative admin should have 4 permissions"
    
    stakeholder_perms = get_permissions_for_role(Role.STAKEHOLDER)
    print(f"✓ Stakeholder has {len(stakeholder_perms)} permissions")
    assert len(stakeholder_perms) == 3, "Stakeholder should have 3 permissions"
    
    # Test permission checking
    assert has_permission([Role.FARMER], Permission.UPLOAD_IMAGE), "Farmer should have upload permission"
    print("✓ Farmer has upload_image permission")
    
    assert not has_permission([Role.FARMER], Permission.MANAGE_MEMBERS), "Farmer should not have manage permission"
    print("✓ Farmer does not have manage_members permission")
    
    assert has_permission([Role.COOPERATIVE_ADMIN], Permission.MANAGE_MEMBERS), "Admin should have manage permission"
    print("✓ Cooperative admin has manage_members permission")
    
    assert has_permission([Role.STAKEHOLDER], Permission.VIEW_ENVIRONMENTAL_REPORTS), "Stakeholder should have view environmental reports permission"
    print("✓ Stakeholder has view_environmental_reports permission")
    
    # Test multiple roles
    combined_perms = get_permissions_for_roles([Role.FARMER, Role.STAKEHOLDER])
    print(f"✓ Combined farmer + stakeholder has {len(combined_perms)} permissions")
    assert len(combined_perms) == 7, "Combined should have 7 permissions (4 + 3)"
    
    # Test role validation
    assert validate_role(Role.FARMER), "Farmer should be valid role"
    assert not validate_role("invalid_role"), "Invalid role should not be valid"
    print("✓ Role validation works correctly")
    
    print("\n--- All Tests Passed! ---")
    print("✓ Permission system is working correctly")
    print("✓ Ready for integration with authentication service")
    
    sys.exit(0)
    
except Exception as e:
    print(f"\n✗ Error: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
