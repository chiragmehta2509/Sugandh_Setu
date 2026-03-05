"""
Role-based access control (RBAC) permissions for the SugandhSetu platform.

This module defines the permission model for three user roles:
- farmer: Basic user with access to upload images, view own analysis results, submit feedback
- cooperative_admin: Elevated access to view activity reports, manage cooperative members, export data
- stakeholder: Read-only access to environmental impact reports, aggregate statistics, trend analysis
"""

from typing import List, Dict, Set
from enum import Enum


class Role(str, Enum):
    """
    User roles in the SugandhSetu platform.
    
    Attributes:
        FARMER: Basic user role for farmers
        COOPERATIVE_ADMIN: Administrative role for cooperative managers
        STAKEHOLDER: Read-only role for stakeholders and observers
    """
    FARMER = "farmer"
    COOPERATIVE_ADMIN = "cooperative_admin"
    STAKEHOLDER = "stakeholder"


class Permission(str, Enum):
    """
    Available permissions in the system.
    
    Permissions are organized by functional area:
    - Image and analysis operations
    - Data viewing and export
    - Administrative operations
    - Reporting and statistics
    """
    # Farmer permissions - basic operations
    UPLOAD_IMAGE = "upload_image"
    VIEW_OWN_RESULTS = "view_own_results"
    SUBMIT_FEEDBACK = "submit_feedback"
    EXPORT_OWN_DATA = "export_own_data"
    
    # Cooperative admin permissions - management operations
    VIEW_ACTIVITY_REPORTS = "view_activity_reports"
    MANAGE_MEMBERS = "manage_members"
    EXPORT_COOPERATIVE_DATA = "export_cooperative_data"
    VIEW_STATISTICS = "view_statistics"
    MANAGE_USERS = "manage_users"
    MANAGE_GALLERY = "manage_gallery"
    MANAGE_EVENTS = "manage_events"
    MANAGE_CENTERS = "manage_centers"
    
    # Stakeholder permissions - read-only access
    VIEW_ENVIRONMENTAL_REPORTS = "view_environmental_reports"
    VIEW_AGGREGATE_STATS = "view_aggregate_stats"
    VIEW_TRENDS = "view_trends"


# Permission mapping for each role
# This dictionary defines which permissions are granted to each role
PERMISSIONS: Dict[str, List[str]] = {
    Role.FARMER: [
        Permission.UPLOAD_IMAGE,
        Permission.VIEW_OWN_RESULTS,
        Permission.SUBMIT_FEEDBACK,
        Permission.EXPORT_OWN_DATA,
    ],
    Role.COOPERATIVE_ADMIN: [
        Permission.VIEW_ACTIVITY_REPORTS,
        Permission.MANAGE_MEMBERS,
        Permission.EXPORT_COOPERATIVE_DATA,
        Permission.VIEW_STATISTICS,
        Permission.MANAGE_USERS,
        Permission.MANAGE_GALLERY,
        Permission.MANAGE_EVENTS,
        Permission.MANAGE_CENTERS,
    ],
    Role.STAKEHOLDER: [
        Permission.VIEW_ENVIRONMENTAL_REPORTS,
        Permission.VIEW_AGGREGATE_STATS,
        Permission.VIEW_TRENDS,
    ],
}


def get_permissions_for_role(role: str) -> List[str]:
    """
    Get list of permissions for a given role.
    
    Args:
        role: Role name (farmer, cooperative_admin, or stakeholder)
        
    Returns:
        List of permission strings for the role
        
    Raises:
        ValueError: If role is not recognized
    """
    if role not in PERMISSIONS:
        raise ValueError(f"Unknown role: {role}")
    
    return PERMISSIONS[role]


def get_permissions_for_roles(roles: List[str]) -> Set[str]:
    """
    Get combined set of permissions for multiple roles.
    
    A user may have multiple roles, and this function returns
    the union of all permissions from those roles.
    
    Args:
        roles: List of role names
        
    Returns:
        Set of unique permission strings
    """
    all_permissions = set()
    
    for role in roles:
        try:
            role_permissions = get_permissions_for_role(role)
            all_permissions.update(role_permissions)
        except ValueError:
            # Skip unknown roles
            continue
    
    return all_permissions


def has_permission(user_roles: List[str], required_permission: str) -> bool:
    """
    Check if user with given roles has a specific permission.
    
    Args:
        user_roles: List of roles assigned to the user
        required_permission: Permission to check for
        
    Returns:
        True if user has the permission, False otherwise
    """
    user_permissions = get_permissions_for_roles(user_roles)
    return required_permission in user_permissions


def validate_role(role: str) -> bool:
    """
    Validate if a role name is valid.
    
    Args:
        role: Role name to validate
        
    Returns:
        True if role is valid, False otherwise
    """
    return role in PERMISSIONS


def get_all_roles() -> List[str]:
    """
    Get list of all available roles.
    
    Returns:
        List of all role names
    """
    return list(PERMISSIONS.keys())
