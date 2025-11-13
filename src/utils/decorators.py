"""
Utility decorators for the Campus Resource Hub application.

This module provides common decorators for authentication,
authorization, and other utility functions.

Author: AiDD 2025
Date: October 28, 2025
"""

from functools import wraps
from flask import abort
from flask_login import current_user
from models.user import UserRole


def role_required(*roles):
    """
    Decorator to require specific user roles for accessing routes.
    
    Args:
        *roles: One or more UserRole values required to access the route
        
    Returns:
        Decorator function
        
    Example:
        @role_required(UserRole.ADMIN)
        def admin_only_route():
            pass

        @role_required(UserRole.STAFF, UserRole.ADMIN)
        def staff_or_admin_route():
            pass
    """
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if not current_user.is_authenticated:
                print(f"[DEBUG] User not authenticated")
                abort(401)  # Unauthorized

            # Normalize roles: allow passing a single iterable (list/tuple/set)
            normalized_roles = roles
            if len(roles) == 1 and isinstance(roles[0], (list, tuple, set)):
                normalized_roles = tuple(roles[0])

            # Detailed debugging
            print(f"[DEBUG] Authenticated user: {getattr(current_user, 'email', '<unknown>')}")
            print(f"[DEBUG] User role: {getattr(current_user, 'role', None)}")
            print(f"[DEBUG] User role type: {type(getattr(current_user, 'role', None))}")
            print(f"[DEBUG] Required roles: {normalized_roles}")
            print(f"[DEBUG] Role in roles check: {getattr(current_user, 'role', None) in normalized_roles}")

            # Check each role individually for debug clarity
            for role in normalized_roles:
                print(f"[DEBUG] Checking role {role} (type: {type(role)}) == {getattr(current_user, 'role', None)}: {role == getattr(current_user, 'role', None)}")

            if getattr(current_user, 'role', None) not in normalized_roles:
                print(f"[DEBUG] ACCESS DENIED - Role {getattr(current_user, 'role', None)} not in required roles {normalized_roles}")
                abort(403)  # Forbidden

            print(f"[DEBUG] ACCESS GRANTED")
            return f(*args, **kwargs)
        return decorated_function
    return decorator


def admin_required(f):
    """Decorator to require administrator role."""
    return role_required(UserRole.ADMIN)(f)


def staff_required(f):
    """Decorator to require staff role or higher."""
    return role_required(UserRole.STAFF, UserRole.ADMIN)(f)


def faculty_required(f):
    """Decorator to require faculty role or higher.

    Note: The project currently defines `STUDENT`, `STAFF`, and `ADMIN` roles.
    Map faculty_required to staff/admin to avoid referencing non-existent enums.
    """
    return role_required(UserRole.STAFF, UserRole.ADMIN)(f)
