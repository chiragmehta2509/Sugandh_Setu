"""
Demonstration of role-based access control (RBAC) in SugandhSetu Core Module.

This script demonstrates:
1. Role definitions and permission mappings
2. Permission checking for different roles
3. Combined permissions for users with multiple roles
4. Integration with authentication service
"""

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


def print_section(title):
    """Print a formatted section header."""
    print(f"\n{'=' * 60}")
    print(f"  {title}")
    print('=' * 60)


def demo_role_definitions():
    """Demonstrate role definitions."""
    print_section("1. Role Definitions")
    
    print("\nAvailable roles:")
    for role in get_all_roles():
        print(f"  - {role}")
    
    print("\nRole validation:")
    print(f"  'farmer' is valid: {validate_role(Role.FARMER)}")
    print(f"  'admin' is valid: {validate_role('admin')}")


def demo_permission_mappings():
    """Demonstrate permission mappings for each role."""
    print_section("2. Permission Mappings")
    
    # Farmer permissions
    print("\nFarmer permissions:")
    farmer_perms = get_permissions_for_role(Role.FARMER)
    for perm in farmer_perms:
        print(f"  ✓ {perm}")
    
    # Cooperative admin permissions
    print("\nCooperative Admin permissions:")
    admin_perms = get_permissions_for_role(Role.COOPERATIVE_ADMIN)
    for perm in admin_perms:
        print(f"  ✓ {perm}")
    
    # Stakeholder permissions
    print("\nStakeholder permissions:")
    stakeholder_perms = get_permissions_for_role(Role.STAKEHOLDER)
    for perm in stakeholder_perms:
        print(f"  ✓ {perm}")


def demo_permission_checking():
    """Demonstrate permission checking for different roles."""
    print_section("3. Permission Checking")
    
    # Test farmer permissions
    print("\nFarmer role checks:")
    print(f"  Can upload images: {has_permission([Role.FARMER], Permission.UPLOAD_IMAGE)}")
    print(f"  Can view own results: {has_permission([Role.FARMER], Permission.VIEW_OWN_RESULTS)}")
    print(f"  Can manage members: {has_permission([Role.FARMER], Permission.MANAGE_MEMBERS)}")
    print(f"  Can view environmental reports: {has_permission([Role.FARMER], Permission.VIEW_ENVIRONMENTAL_REPORTS)}")
    
    # Test cooperative admin permissions
    print("\nCooperative Admin role checks:")
    print(f"  Can upload images: {has_permission([Role.COOPERATIVE_ADMIN], Permission.UPLOAD_IMAGE)}")
    print(f"  Can manage members: {has_permission([Role.COOPERATIVE_ADMIN], Permission.MANAGE_MEMBERS)}")
    print(f"  Can view activity reports: {has_permission([Role.COOPERATIVE_ADMIN], Permission.VIEW_ACTIVITY_REPORTS)}")
    print(f"  Can view environmental reports: {has_permission([Role.COOPERATIVE_ADMIN], Permission.VIEW_ENVIRONMENTAL_REPORTS)}")
    
    # Test stakeholder permissions
    print("\nStakeholder role checks:")
    print(f"  Can upload images: {has_permission([Role.STAKEHOLDER], Permission.UPLOAD_IMAGE)}")
    print(f"  Can manage members: {has_permission([Role.STAKEHOLDER], Permission.MANAGE_MEMBERS)}")
    print(f"  Can view environmental reports: {has_permission([Role.STAKEHOLDER], Permission.VIEW_ENVIRONMENTAL_REPORTS)}")
    print(f"  Can view aggregate stats: {has_permission([Role.STAKEHOLDER], Permission.VIEW_AGGREGATE_STATS)}")


def demo_multiple_roles():
    """Demonstrate combined permissions for users with multiple roles."""
    print_section("4. Multiple Roles")
    
    # User with farmer and stakeholder roles
    roles = [Role.FARMER, Role.STAKEHOLDER]
    combined_perms = get_permissions_for_roles(roles)
    
    print(f"\nUser with roles: {roles}")
    print(f"Total permissions: {len(combined_perms)}")
    print("\nCombined permissions:")
    for perm in sorted(combined_perms):
        print(f"  ✓ {perm}")
    
    print("\nPermission checks:")
    print(f"  Can upload images (farmer): {has_permission(roles, Permission.UPLOAD_IMAGE)}")
    print(f"  Can view environmental reports (stakeholder): {has_permission(roles, Permission.VIEW_ENVIRONMENTAL_REPORTS)}")
    print(f"  Can manage members (neither): {has_permission(roles, Permission.MANAGE_MEMBERS)}")


def demo_use_cases():
    """Demonstrate real-world use cases."""
    print_section("5. Real-World Use Cases")
    
    print("\nUse Case 1: Farmer uploading waste image")
    farmer_roles = [Role.FARMER]
    if has_permission(farmer_roles, Permission.UPLOAD_IMAGE):
        print("  ✓ Access granted: Farmer can upload image")
    else:
        print("  ✗ Access denied: Farmer cannot upload image")
    
    print("\nUse Case 2: Cooperative admin viewing activity reports")
    admin_roles = [Role.COOPERATIVE_ADMIN]
    if has_permission(admin_roles, Permission.VIEW_ACTIVITY_REPORTS):
        print("  ✓ Access granted: Admin can view activity reports")
    else:
        print("  ✗ Access denied: Admin cannot view activity reports")
    
    print("\nUse Case 3: Stakeholder trying to upload image")
    stakeholder_roles = [Role.STAKEHOLDER]
    if has_permission(stakeholder_roles, Permission.UPLOAD_IMAGE):
        print("  ✓ Access granted: Stakeholder can upload image")
    else:
        print("  ✗ Access denied: Stakeholder cannot upload image (read-only access)")
    
    print("\nUse Case 4: Farmer trying to manage members")
    if has_permission(farmer_roles, Permission.MANAGE_MEMBERS):
        print("  ✓ Access granted: Farmer can manage members")
    else:
        print("  ✗ Access denied: Farmer cannot manage members (requires admin role)")


def demo_principle_of_least_privilege():
    """Demonstrate principle of least privilege."""
    print_section("6. Principle of Least Privilege")
    
    print("\nRole separation ensures users only have necessary permissions:")
    
    all_permissions = set()
    for role in get_all_roles():
        all_permissions.update(get_permissions_for_role(role))
    
    print(f"\nTotal unique permissions in system: {len(all_permissions)}")
    
    for role in get_all_roles():
        role_perms = get_permissions_for_role(role)
        percentage = (len(role_perms) / len(all_permissions)) * 100
        print(f"  {role}: {len(role_perms)} permissions ({percentage:.1f}% of total)")
    
    print("\nThis ensures:")
    print("  ✓ Farmers can only access their own data and operations")
    print("  ✓ Admins have elevated access for management tasks")
    print("  ✓ Stakeholders have read-only access to aggregate data")
    print("  ✓ No role has unnecessary permissions")


def main():
    """Run all demonstrations."""
    print("\n" + "=" * 60)
    print("  SugandhSetu RBAC Demonstration")
    print("  Role-Based Access Control System")
    print("=" * 60)
    
    demo_role_definitions()
    demo_permission_mappings()
    demo_permission_checking()
    demo_multiple_roles()
    demo_use_cases()
    demo_principle_of_least_privilege()
    
    print("\n" + "=" * 60)
    print("  Demonstration Complete")
    print("=" * 60 + "\n")


if __name__ == "__main__":
    main()
