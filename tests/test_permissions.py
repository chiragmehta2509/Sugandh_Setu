"""
Unit tests for role-based access control (RBAC) permissions.
"""

import pytest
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


class TestRoleEnum:
    """Test Role enum definitions."""
    
    def test_role_values(self):
        """Test that role enum has correct values."""
        assert Role.FARMER == "farmer"
        assert Role.COOPERATIVE_ADMIN == "cooperative_admin"
        assert Role.STAKEHOLDER == "stakeholder"


class TestPermissionEnum:
    """Test Permission enum definitions."""
    
    def test_farmer_permissions_exist(self):
        """Test that farmer permissions are defined."""
        assert Permission.UPLOAD_IMAGE == "upload_image"
        assert Permission.VIEW_OWN_RESULTS == "view_own_results"
        assert Permission.SUBMIT_FEEDBACK == "submit_feedback"
        assert Permission.EXPORT_OWN_DATA == "export_own_data"
    
    def test_cooperative_admin_permissions_exist(self):
        """Test that cooperative admin permissions are defined."""
        assert Permission.VIEW_ACTIVITY_REPORTS == "view_activity_reports"
        assert Permission.MANAGE_MEMBERS == "manage_members"
        assert Permission.EXPORT_COOPERATIVE_DATA == "export_cooperative_data"
        assert Permission.VIEW_STATISTICS == "view_statistics"
    
    def test_stakeholder_permissions_exist(self):
        """Test that stakeholder permissions are defined."""
        assert Permission.VIEW_ENVIRONMENTAL_REPORTS == "view_environmental_reports"
        assert Permission.VIEW_AGGREGATE_STATS == "view_aggregate_stats"
        assert Permission.VIEW_TRENDS == "view_trends"


class TestPermissionsMapping:
    """Test PERMISSIONS dictionary structure."""
    
    def test_all_roles_have_permissions(self):
        """Test that all three roles are defined in PERMISSIONS."""
        assert Role.FARMER in PERMISSIONS
        assert Role.COOPERATIVE_ADMIN in PERMISSIONS
        assert Role.STAKEHOLDER in PERMISSIONS
    
    def test_farmer_permissions(self):
        """Test farmer role has correct permissions."""
        farmer_perms = PERMISSIONS[Role.FARMER]
        assert Permission.UPLOAD_IMAGE in farmer_perms
        assert Permission.VIEW_OWN_RESULTS in farmer_perms
        assert Permission.SUBMIT_FEEDBACK in farmer_perms
        assert Permission.EXPORT_OWN_DATA in farmer_perms
        assert len(farmer_perms) == 4
    
    def test_cooperative_admin_permissions(self):
        """Test cooperative_admin role has correct permissions."""
        admin_perms = PERMISSIONS[Role.COOPERATIVE_ADMIN]
        assert Permission.VIEW_ACTIVITY_REPORTS in admin_perms
        assert Permission.MANAGE_MEMBERS in admin_perms
        assert Permission.EXPORT_COOPERATIVE_DATA in admin_perms
        assert Permission.VIEW_STATISTICS in admin_perms
        assert len(admin_perms) == 4
    
    def test_stakeholder_permissions(self):
        """Test stakeholder role has correct permissions."""
        stakeholder_perms = PERMISSIONS[Role.STAKEHOLDER]
        assert Permission.VIEW_ENVIRONMENTAL_REPORTS in stakeholder_perms
        assert Permission.VIEW_AGGREGATE_STATS in stakeholder_perms
        assert Permission.VIEW_TRENDS in stakeholder_perms
        assert len(stakeholder_perms) == 3
    
    def test_permissions_are_distinct(self):
        """Test that each role has distinct permissions (no overlap)."""
        farmer_perms = set(PERMISSIONS[Role.FARMER])
        admin_perms = set(PERMISSIONS[Role.COOPERATIVE_ADMIN])
        stakeholder_perms = set(PERMISSIONS[Role.STAKEHOLDER])
        
        # Check no overlap between roles
        assert len(farmer_perms & admin_perms) == 0
        assert len(farmer_perms & stakeholder_perms) == 0
        assert len(admin_perms & stakeholder_perms) == 0


class TestGetPermissionsForRole:
    """Test get_permissions_for_role function."""
    
    def test_get_farmer_permissions(self):
        """Test getting permissions for farmer role."""
        perms = get_permissions_for_role(Role.FARMER)
        assert isinstance(perms, list)
        assert Permission.UPLOAD_IMAGE in perms
        assert Permission.VIEW_OWN_RESULTS in perms
    
    def test_get_cooperative_admin_permissions(self):
        """Test getting permissions for cooperative_admin role."""
        perms = get_permissions_for_role(Role.COOPERATIVE_ADMIN)
        assert isinstance(perms, list)
        assert Permission.VIEW_ACTIVITY_REPORTS in perms
        assert Permission.MANAGE_MEMBERS in perms
    
    def test_get_stakeholder_permissions(self):
        """Test getting permissions for stakeholder role."""
        perms = get_permissions_for_role(Role.STAKEHOLDER)
        assert isinstance(perms, list)
        assert Permission.VIEW_ENVIRONMENTAL_REPORTS in perms
        assert Permission.VIEW_AGGREGATE_STATS in perms
    
    def test_invalid_role_raises_error(self):
        """Test that invalid role raises ValueError."""
        with pytest.raises(ValueError, match="Unknown role"):
            get_permissions_for_role("invalid_role")


class TestGetPermissionsForRoles:
    """Test get_permissions_for_roles function."""
    
    def test_single_role(self):
        """Test getting permissions for a single role."""
        perms = get_permissions_for_roles([Role.FARMER])
        assert isinstance(perms, set)
        assert Permission.UPLOAD_IMAGE in perms
        assert len(perms) == 4
    
    def test_multiple_roles(self):
        """Test getting combined permissions for multiple roles."""
        perms = get_permissions_for_roles([Role.FARMER, Role.STAKEHOLDER])
        assert isinstance(perms, set)
        # Should have farmer permissions
        assert Permission.UPLOAD_IMAGE in perms
        assert Permission.VIEW_OWN_RESULTS in perms
        # Should have stakeholder permissions
        assert Permission.VIEW_ENVIRONMENTAL_REPORTS in perms
        assert Permission.VIEW_AGGREGATE_STATS in perms
        # Total should be 4 (farmer) + 3 (stakeholder) = 7
        assert len(perms) == 7
    
    def test_all_roles(self):
        """Test getting permissions for all roles."""
        perms = get_permissions_for_roles([
            Role.FARMER,
            Role.COOPERATIVE_ADMIN,
            Role.STAKEHOLDER
        ])
        # Should have all 11 unique permissions (4 + 4 + 3)
        assert len(perms) == 11
    
    def test_empty_roles_list(self):
        """Test getting permissions for empty roles list."""
        perms = get_permissions_for_roles([])
        assert isinstance(perms, set)
        assert len(perms) == 0
    
    def test_invalid_role_skipped(self):
        """Test that invalid roles are skipped without error."""
        perms = get_permissions_for_roles([Role.FARMER, "invalid_role"])
        # Should only have farmer permissions
        assert len(perms) == 4
        assert Permission.UPLOAD_IMAGE in perms


class TestHasPermission:
    """Test has_permission function."""
    
    def test_farmer_has_upload_permission(self):
        """Test that farmer has upload_image permission."""
        assert has_permission([Role.FARMER], Permission.UPLOAD_IMAGE)
    
    def test_farmer_lacks_admin_permission(self):
        """Test that farmer does not have admin permissions."""
        assert not has_permission([Role.FARMER], Permission.MANAGE_MEMBERS)
    
    def test_cooperative_admin_has_manage_permission(self):
        """Test that cooperative_admin has manage_members permission."""
        assert has_permission([Role.COOPERATIVE_ADMIN], Permission.MANAGE_MEMBERS)
    
    def test_stakeholder_has_environmental_permission(self):
        """Test that stakeholder has view_environmental_reports permission."""
        assert has_permission([Role.STAKEHOLDER], Permission.VIEW_ENVIRONMENTAL_REPORTS)
    
    def test_multiple_roles_combined_permissions(self):
        """Test that user with multiple roles has combined permissions."""
        roles = [Role.FARMER, Role.COOPERATIVE_ADMIN]
        # Should have farmer permissions
        assert has_permission(roles, Permission.UPLOAD_IMAGE)
        # Should have admin permissions
        assert has_permission(roles, Permission.MANAGE_MEMBERS)
        # Should not have stakeholder permissions
        assert not has_permission(roles, Permission.VIEW_ENVIRONMENTAL_REPORTS)
    
    def test_no_roles_has_no_permissions(self):
        """Test that user with no roles has no permissions."""
        assert not has_permission([], Permission.UPLOAD_IMAGE)
        assert not has_permission([], Permission.MANAGE_MEMBERS)
    
    def test_invalid_permission(self):
        """Test checking for non-existent permission."""
        assert not has_permission([Role.FARMER], "non_existent_permission")


class TestValidateRole:
    """Test validate_role function."""
    
    def test_valid_roles(self):
        """Test that all valid roles are recognized."""
        assert validate_role(Role.FARMER)
        assert validate_role(Role.COOPERATIVE_ADMIN)
        assert validate_role(Role.STAKEHOLDER)
    
    def test_invalid_role(self):
        """Test that invalid role is not recognized."""
        assert not validate_role("invalid_role")
        assert not validate_role("")
        assert not validate_role("admin")


class TestGetAllRoles:
    """Test get_all_roles function."""
    
    def test_returns_all_roles(self):
        """Test that all roles are returned."""
        roles = get_all_roles()
        assert isinstance(roles, list)
        assert len(roles) == 3
        assert Role.FARMER in roles
        assert Role.COOPERATIVE_ADMIN in roles
        assert Role.STAKEHOLDER in roles


class TestRequirementValidation:
    """Test that implementation meets requirements 5.1 and 5.3."""
    
    def test_requirement_5_1_three_roles_supported(self):
        """
        Requirement 5.1: THE Authentication_Service SHALL support three role types:
        farmer, cooperative_admin, and stakeholder
        """
        roles = get_all_roles()
        assert len(roles) == 3
        assert "farmer" in roles
        assert "cooperative_admin" in roles
        assert "stakeholder" in roles
    
    def test_requirement_5_3_farmer_permissions(self):
        """
        Requirement 5.3: Farmer role has access to upload images, view own analysis
        results, submit feedback
        """
        farmer_perms = get_permissions_for_role(Role.FARMER)
        assert "upload_image" in farmer_perms
        assert "view_own_results" in farmer_perms
        assert "submit_feedback" in farmer_perms
    
    def test_requirement_5_3_cooperative_admin_permissions(self):
        """
        Requirement 5.3: Cooperative admin has elevated access to view activity reports,
        manage cooperative members, export data
        """
        admin_perms = get_permissions_for_role(Role.COOPERATIVE_ADMIN)
        assert "view_activity_reports" in admin_perms
        assert "manage_members" in admin_perms
        assert "export_cooperative_data" in admin_perms
    
    def test_requirement_5_3_stakeholder_permissions(self):
        """
        Requirement 5.3: Stakeholder has read-only access to environmental impact reports,
        aggregate statistics, trend analysis
        """
        stakeholder_perms = get_permissions_for_role(Role.STAKEHOLDER)
        assert "view_environmental_reports" in stakeholder_perms
        assert "view_aggregate_stats" in stakeholder_perms
        assert "view_trends" in stakeholder_perms
