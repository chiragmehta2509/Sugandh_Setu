# Role-Based Access Control (RBAC) Documentation

## Overview

The SugandhSetu Core Module implements a role-based access control (RBAC) system to manage user permissions across the platform. This system ensures that users can only access features and data appropriate to their role, following the principle of least privilege.

## Architecture

### Components

1. **Role Definitions**: Three distinct user roles with specific responsibilities
2. **Permission Mappings**: Explicit mapping of permissions to each role
3. **Permission Checking**: Runtime verification of user permissions
4. **Authentication Integration**: Automatic role loading during authentication

### Design Principles

- **Principle of Least Privilege**: Users receive only the minimum permissions needed for their role
- **Role Separation**: Clear boundaries between role capabilities
- **Explicit Permissions**: All permissions are explicitly defined and mapped
- **Extensibility**: Easy to add new roles or permissions as the system grows

## Roles

### 1. Farmer (farmer)

**Purpose**: Basic user role for farmers using the platform to analyze agricultural waste.

**Capabilities**:
- Upload waste images for analysis
- View their own analysis results
- Submit feedback on analysis quality
- Export their own data

**Use Cases**:
- Individual farmers analyzing crop waste
- Small-scale agricultural operations
- Users learning about waste fragrance potential

**Permissions**:
- `upload_image`
- `view_own_results`
- `submit_feedback`
- `export_own_data`

### 2. Cooperative Admin (cooperative_admin)

**Purpose**: Administrative role for cooperative managers who oversee multiple farmers and need aggregate insights.

**Capabilities**:
- View activity reports across cooperative members
- Manage cooperative membership
- Export cooperative-wide data
- View usage statistics and trends

**Use Cases**:
- Agricultural cooperative managers
- Regional coordinators
- Operations managers

**Permissions**:
- `view_activity_reports`
- `manage_members`
- `export_cooperative_data`
- `view_statistics`

### 3. Stakeholder (stakeholder)

**Purpose**: Read-only role for stakeholders who need visibility into environmental impact and aggregate statistics.

**Capabilities**:
- View environmental impact reports
- Access aggregate statistics
- Analyze trends across regions
- Monitor sustainability metrics

**Use Cases**:
- Government officials
- Environmental organizations
- Research institutions
- Investors and partners

**Permissions**:
- `view_environmental_reports`
- `view_aggregate_stats`
- `view_trends`

## Permissions

### Permission Categories

#### Image and Analysis Operations
- `upload_image`: Upload waste images for analysis
- `view_own_results`: View personal analysis results

#### Data Management
- `submit_feedback`: Submit feedback on analysis quality
- `export_own_data`: Export personal data
- `export_cooperative_data`: Export cooperative-wide data

#### Administrative Operations
- `manage_members`: Manage cooperative membership
- `view_activity_reports`: View user activity reports
- `view_statistics`: View usage statistics

#### Reporting and Analytics
- `view_environmental_reports`: View environmental impact reports
- `view_aggregate_stats`: View aggregate statistics
- `view_trends`: View trend analysis

## Usage

### Checking Permissions

```python
from core_module.auth.permissions import has_permission, Permission

# Check if user has permission
user_roles = ['farmer']
can_upload = has_permission(user_roles, Permission.UPLOAD_IMAGE)

if can_upload:
    # Allow image upload
    pass
else:
    # Deny access
    pass
```

### Getting Role Permissions

```python
from core_module.auth.permissions import get_permissions_for_role, Role

# Get all permissions for a role
farmer_permissions = get_permissions_for_role(Role.FARMER)
print(f"Farmer has {len(farmer_permissions)} permissions")
```

### Multiple Roles

```python
from core_module.auth.permissions import get_permissions_for_roles

# User with multiple roles
user_roles = [Role.FARMER, Role.STAKEHOLDER]
all_permissions = get_permissions_for_roles(user_roles)

# User has combined permissions from both roles
```

### Integration with Authentication

```python
from core_module.auth import AuthenticationService

# Authenticate user
auth_service = AuthenticationService(db_manager, session_store)
result = auth_service.authenticate(username, password)

if result.success:
    # Roles are automatically loaded
    print(f"User roles: {result.roles}")
    
    # Check permission using session token
    has_perm = auth_service.check_permission(
        result.session_token,
        resource="images",
        action=Permission.UPLOAD_IMAGE
    )
```

## Implementation Details

### Permission Storage

Permissions are stored in a dictionary mapping roles to permission lists:

```python
PERMISSIONS = {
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
    ],
    Role.STAKEHOLDER: [
        Permission.VIEW_ENVIRONMENTAL_REPORTS,
        Permission.VIEW_AGGREGATE_STATS,
        Permission.VIEW_TRENDS,
    ],
}
```

### Role Loading During Authentication

When a user authenticates, their roles are:
1. Retrieved from the database
2. Included in the `AuthResult`
3. Stored in the session data
4. Available in `SessionInfo` for permission checks

### Performance Considerations

- **Permission checks target 5ms response time** (Requirement 5.2)
- Roles are cached in session data to avoid database lookups
- Permission checking uses set operations for O(1) lookup time
- Session validation includes role information without additional queries

## Security Considerations

### Authorization Logging

All authorization failures are logged with:
- User identifier
- Attempted action
- User's current roles
- Timestamp

Example log entry:
```
WARNING: Permission denied: user farmer_user (roles: ['farmer']) attempted manage_members
```

### Principle of Least Privilege

The RBAC system enforces least privilege by:
- Granting only necessary permissions to each role
- Requiring explicit permission checks before operations
- Logging unauthorized access attempts
- Separating read and write permissions

### Role Assignment

- Roles are assigned during user creation
- Role changes require administrative action
- Multiple roles can be assigned to a single user
- Role changes take effect on next authentication

## Testing

### Unit Tests

The permission system includes comprehensive unit tests:

```bash
pytest tests/test_permissions.py -v
```

Test coverage includes:
- Role and permission definitions
- Permission mappings
- Permission checking logic
- Multiple role handling
- Edge cases and error conditions

### Integration Tests

Integration tests verify role loading during authentication:

```bash
pytest tests/test_authentication_integration.py::TestAuthenticationIntegration::test_role_loading_during_authentication -v
```

## Requirements Validation

### Requirement 5.1
✓ **WHEN a user authenticates, THE Authentication_Service SHALL load the user's assigned roles and permissions**

Implementation:
- Roles are loaded from database during authentication
- Roles are included in `AuthResult`
- Roles are stored in session data

### Requirement 5.2
✓ **WHEN a protected resource is accessed, THE Authentication_Service SHALL verify the user has required permissions within 5ms**

Implementation:
- `check_permission()` method validates permissions
- Uses cached session data (no database lookup)
- Set-based permission checking for O(1) performance

### Requirement 5.3
✓ **THE Authentication_Service SHALL support three role types: farmer, cooperative_admin, and stakeholder**

Implementation:
- Three roles defined in `Role` enum
- Each role has distinct permissions
- Permission mappings in `PERMISSIONS` dictionary

### Requirement 5.4
✓ **WHEN authorization fails, THE Authentication_Service SHALL return an insufficient permissions error and log the attempt**

Implementation:
- `check_permission()` returns `False` on failure
- Unauthorized attempts are logged with user and action details
- Logs include user roles for audit trail

### Requirement 5.5
✓ **THE Authentication_Service SHALL enforce principle of least privilege for all role assignments**

Implementation:
- Each role has only necessary permissions
- No permission overlap between roles
- Explicit permission definitions
- No wildcard or implicit permissions

## Future Enhancements

### Potential Extensions

1. **Dynamic Permissions**: Load permissions from database instead of code
2. **Permission Hierarchies**: Support parent-child permission relationships
3. **Conditional Permissions**: Time-based or context-based permissions
4. **Permission Delegation**: Allow users to delegate specific permissions
5. **Audit Trail**: Detailed permission usage tracking and reporting

### Adding New Roles

To add a new role:

1. Add role to `Role` enum in `permissions.py`
2. Define permissions in `PERMISSIONS` dictionary
3. Update documentation
4. Add unit tests for new role
5. Update database schema if needed

### Adding New Permissions

To add a new permission:

1. Add permission to `Permission` enum
2. Assign to appropriate roles in `PERMISSIONS`
3. Update documentation
4. Add permission checks in relevant code
5. Add unit tests

## References

- Design Document: `.kiro/specs/sugandhsetu-core-module/design.md`
- Requirements: `.kiro/specs/sugandhsetu-core-module/requirements.md`
- Implementation: `core_module/auth/permissions.py`
- Tests: `tests/test_permissions.py`
- Demo: `examples/role_permissions_demo.py`
