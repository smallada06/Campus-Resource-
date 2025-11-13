"""
User data access layer for the Campus Resource Hub application.

This module provides specialized data access methods for User operations
including authentication, role management, and user queries.

Author: AiDD 2025
Date: October 28, 2025
"""

from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
from models.user import User, UserRole
from data_access import BaseDataAccess


class UserDataAccess(BaseDataAccess):
    """
    Data access layer for User model with specialized user operations.
    """
    
    def __init__(self):
        """Initialize UserDataAccess with User model."""
        super().__init__(User)
    
    def create_user(self, name: str, email: str, password: str, 
                   role: UserRole = UserRole.STUDENT, department: str = None,
                   student_id: str = None, student_class: str = None, bio: str = None) -> Optional[User]:
        """
        Create a new user with validation.
        
        Args:
            name (str): User's full name
            email (str): User's email address
            password (str): Plain text password
            role (UserRole): User role
            department (str): User's department
            
        Returns:
            User instance or None if creation failed
        """
        # Check if email already exists
        if self.find_by_email(email):
            print(f"User with email {email} already exists")
            return None
        
        try:
            user = User(
                name=name,
                email=email,
                password=password,  # Will be hashed in User.__init__
                role=role,
                department=department,
                student_id=student_id,
                student_class=student_class,
                bio=bio
            )
            return user.save()
        except Exception as e:
            print(f"Error creating user: {str(e)}")
            return None
    
    def authenticate_user(self, email: str, password: str) -> Optional[User]:
        """
        Authenticate a user with email and password.
        
        Args:
            email (str): User's email address
            password (str): Plain text password
            
        Returns:
            User instance if authentication successful, None otherwise
        """
        user = self.find_by_email(email)
        if user and user.check_password(password) and user.is_active:
            # Update last login timestamp
            user.last_login = datetime.now()
            user.save()
            return user
        return None
    
    def find_by_email(self, email: str) -> Optional[User]:
        """
        Find a user by email address.
        
        Args:
            email (str): Email address to search for
            
        Returns:
            User instance or None if not found
        """
        return User.find_by_email(email)
    
    def find_by_role(self, role: UserRole) -> List[User]:
        """
        Find all users with a specific role.
        
        Args:
            role (UserRole): Role to search for
            
        Returns:
            List of users with the specified role
        """
        return User.find_by_role(role)
    
    def find_by_department(self, department: str) -> List[User]:
        """
        Find all users in a specific department.
        
        Args:
            department (str): Department to search for
            
        Returns:
            List of users in the department
        """
        return User.find_by_department(department)
    
    def get_active_users(self, limit: Optional[int] = None) -> List[User]:
        """
        Get all active users.
        
        Args:
            limit (int): Optional limit on number of users
            
        Returns:
            List of active users
        """
        return self.find_by(is_active=True, limit=limit)
    
    def get_inactive_users(self, limit: Optional[int] = None) -> List[User]:
        """
        Get all inactive users.
        
        Args:
            limit (int): Optional limit on number of users
            
        Returns:
            List of inactive users
        """
        return self.find_by(is_active=False, limit=limit)
    
    def deactivate_user(self, user_id: int) -> bool:
        """
        Deactivate a user account.
        
        Args:
            user_id (int): User ID to deactivate
            
        Returns:
            True if deactivation was successful
        """
        return self.update(user_id, is_active=False) is not None
    
    def activate_user(self, user_id: int) -> bool:
        """
        Activate a user account.
        
        Args:
            user_id (int): User ID to activate
            
        Returns:
            True if activation was successful
        """
        return self.update(user_id, is_active=True) is not None
    
    def change_password(self, user_id: int, new_password: str) -> bool:
        """
        Change a user's password.
        
        Args:
            user_id (int): User ID
            new_password (str): New plain text password
            
        Returns:
            True if password change was successful
        """
        user = self.get_by_id(user_id)
        if user:
            user.set_password(new_password)
            return user.save() is not None
        return False
    
    def update_role(self, user_id: int, new_role: UserRole) -> bool:
        """
        Update a user's role.
        
        Args:
            user_id (int): User ID
            new_role (UserRole): New role
            
        Returns:
            True if role update was successful
        """
        return self.update(user_id, role=new_role) is not None
    
    def search_users(self, query: str, limit: Optional[int] = None) -> List[User]:
        """
        Search users by name, email, or department.
        
        Args:
            query (str): Search query
            limit (int): Optional limit on results
            
        Returns:
            List of matching users
        """
        return self.search(query, ['name', 'email', 'department'], limit)
    
    def get_user_statistics(self) -> Dict[str, Any]:
        """
        Get user statistics for dashboard.
        
        Returns:
            Dictionary with user statistics
        """
        total_users = self.count()
        active_users = self.count(is_active=True)
        inactive_users = self.count(is_active=False)
        
        # Count by role
        students = self.count(role=UserRole.STUDENT)
        staff = self.count(role=UserRole.STAFF)
        admins = self.count(role=UserRole.ADMIN)
        
        # Recent registrations (last 30 days)
        thirty_days_ago = datetime.utcnow() - timedelta(days=30)
        recent_registrations = User.query.filter(
            User.created_at >= thirty_days_ago
        ).count()
        
        return {
            'total_users': total_users,
            'active_users': active_users,
            'inactive_users': inactive_users,
            'students': students,
            'staff': staff,
            'admins': admins,
            'recent_registrations': recent_registrations
        }
    
    def get_users_with_most_bookings(self, limit: int = 10) -> List[Dict[str, Any]]:
        """
        Get users with the most bookings.
        
        Args:
            limit (int): Number of top users to return
            
        Returns:
            List of dictionaries with user and booking count
        """
        from models.booking import Booking
        from database import db
        
        try:
            results = db.session.query(
                User, 
                db.func.count(Booking.booking_id).label('booking_count')
            ).outerjoin(Booking, User.user_id == Booking.requester_id
            ).group_by(User.user_id
            ).order_by(db.desc('booking_count')
            ).limit(limit).all()
            
            return [
                {
                    'user': user.to_dict(),
                    'booking_count': count
                }
                for user, count in results
            ]
        except Exception as e:
            print(f"Error getting users with most bookings: {str(e)}")
            return []
    
    def get_users_by_department_stats(self) -> Dict[str, int]:
        """
        Get user count by department.
        
        Returns:
            Dictionary mapping department names to user counts
        """
        from database import db
        
        try:
            results = db.session.query(
                User.department,
                db.func.count(User.user_id)
            ).filter(
                User.department.isnot(None),
                User.is_active == True
            ).group_by(User.department).all()
            
            return {dept: count for dept, count in results}
        except Exception as e:
            print(f"Error getting department statistics: {str(e)}")
            return {}
    
    def find_users_needing_password_reset(self, days_since_login: int = 90) -> List[User]:
        """
        Find users who haven't logged in for a specified number of days.
        
        Args:
            days_since_login (int): Number of days since last login
            
        Returns:
            List of users needing password reset
        """
        cutoff_date = datetime.utcnow() - timedelta(days=days_since_login)
        
        try:
            return User.query.filter(
                User.is_active == True,
                db.or_(
                    User.last_login < cutoff_date,
                    User.last_login.is_(None)
                )
            ).all()
        except Exception as e:
            print(f"Error finding users needing password reset: {str(e)}")
            return []
    
    def bulk_update_department(self, user_ids: List[int], department: str) -> bool:
        """
        Update department for multiple users.
        
        Args:
            user_ids (list): List of user IDs
            department (str): New department name
            
        Returns:
            True if bulk update was successful
        """
        updates = [(user_id, {'department': department}) for user_id in user_ids]
        return self.bulk_update(updates)
    
    def export_users_data(self, include_inactive: bool = False) -> List[Dict[str, Any]]:
        """
        Export user data for reporting purposes.
        
        Args:
            include_inactive (bool): Whether to include inactive users
            
        Returns:
            List of user data dictionaries
        """
        if include_inactive:
            users = self.get_all()
        else:
            users = self.get_active_users()
        
        return [user.to_dict() for user in users]
    
    def count_users(self) -> int:
        """Count total number of users."""
        try:
            return User.query.count()
        except Exception as e:
            print(f"Error counting users: {str(e)}")
            return 0
    
    def get_recent_users(self, limit: int = 10) -> List[User]:
        """Get recently registered users."""
        try:
            return User.query.order_by(User.created_at.desc()).limit(limit).all()
        except Exception as e:
            print(f"Error getting recent users: {str(e)}")
            return []

    def find_by_filter(self, filter_fn):
        """Helper to run a query-returning lambda on the User model.
        Usage: user_da.find_by_filter(lambda q: q.filter_by(student_class='A'))
        """
        try:
            q = filter_fn(User.query)
            return q.all()
        except Exception:
            return []
    
    def get_users_paginated(self, page: int = 1, per_page: int = 20, 
                           search_query: Optional[str] = None,
                           role_filter: Optional[str] = None) -> Dict[str, Any]:
        """Get paginated users with optional search and role filter."""
        try:
            query = User.query
            
            # Apply search filter
            if search_query:
                from sqlalchemy import or_
                query = query.filter(
                    or_(
                        User.name.ilike(f'%{search_query}%'),
                        User.email.ilike(f'%{search_query}%'),
                        User.department.ilike(f'%{search_query}%')
                    )
                )
            
            # Apply role filter
            if role_filter:
                try:
                    role_enum = UserRole(role_filter)
                    query = query.filter(User.role == role_enum)
                except ValueError:
                    pass  # Invalid role filter, ignore
            
            # Order by creation date (newest first)
            query = query.order_by(User.created_at.desc())
            
            # Apply pagination
            offset = (page - 1) * per_page
            total = query.count()
            users = query.offset(offset).limit(per_page).all()
            
            # Calculate pagination metadata
            total_pages = (total + per_page - 1) // per_page
            has_prev = page > 1
            has_next = page < total_pages
            
            return {
                'users': users,
                'pagination': {
                    'page': page,
                    'per_page': per_page,
                    'total': total,
                    'pages': total_pages,
                    'has_prev': has_prev,
                    'has_next': has_next,
                    'prev_num': page - 1 if has_prev else None,
                    'next_num': page + 1 if has_next else None
                }
            }
        except Exception as e:
            print(f"Error getting paginated users: {str(e)}")
            return {
                'users': [],
                'pagination': {'page': 1, 'per_page': per_page, 'total': 0, 'pages': 0, 
                             'has_prev': False, 'has_next': False, 'prev_num': None, 'next_num': None}
            }
    
    def get_user_activity_stats(self, start_date: datetime, end_date: datetime) -> Dict[str, Any]:
        """Get user activity statistics for a date range."""
        try:
            # Get users who joined in the period
            new_users = User.query.filter(
                User.created_at >= start_date,
                User.created_at <= end_date
            ).count()
            
            # Get active users (simplified - users who logged in recently)
            active_users = User.query.filter(
                User.last_login >= start_date,
                User.is_active == True
            ).count()
            
            return {
                'new_users': new_users,
                'active_users': active_users,
                'period_start': start_date,
                'period_end': end_date
            }
        except Exception as e:
            print(f"Error getting user activity stats: {str(e)}")
            return {
                'new_users': 0,
                'active_users': 0,
                'period_start': start_date,
                'period_end': end_date
            }
