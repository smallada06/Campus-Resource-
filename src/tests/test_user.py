"""
Unit tests for User model and UserDataAccess.

This module contains unit tests for user-related functionality including
user creation, authentication, role management, and user operations.

Author: AiDD 2025
Date: October 28, 2025
"""

import pytest
from datetime import datetime, timedelta

from models.user import User, UserRole
from data_access.user_data_access import UserDataAccess


class TestUserModel:
    """Test cases for the User model."""
    
    def test_user_creation(self, app, sample_user_data):
        """Test creating a new user."""
        with app.app_context():
            user = User(
                name=sample_user_data['name'],
                email=sample_user_data['email'],
                password=sample_user_data['password'],
                department=sample_user_data['department']
            )
            
            assert user.name == sample_user_data['name']
            assert user.email == sample_user_data['email'].lower()
            assert user.department == sample_user_data['department']
            assert user.role == UserRole.STUDENT  # Default role
            assert user.is_active is True
            assert user.check_password(sample_user_data['password'])
    
    def test_password_hashing(self, app):
        """Test password hashing functionality."""
        with app.app_context():
            user = User(
                name='Test User',
                email='test@example.com',
                password='plainpassword'
            )
            
            # Password should be hashed
            assert user.password_hash != 'plainpassword'
            assert user.check_password('plainpassword')
            assert not user.check_password('wrongpassword')
    
    def test_password_change(self, app):
        """Test changing user password."""
        with app.app_context():
            user = User(
                name='Test User',
                email='test@example.com',
                password='oldpassword'
            )
            
            # Change password
            user.set_password('newpassword')
            
            assert not user.check_password('oldpassword')
            assert user.check_password('newpassword')
    
    def test_user_roles(self, app):
        """Test user role checking methods."""
        with app.app_context():
            # Student user
            student = User(
                name='Student User',
                email='student@example.com',
                password='password',
                role=UserRole.STUDENT
            )
            
            assert not student.is_admin()
            assert not student.is_staff()
            
            # Staff user
            staff = User(
                name='Staff User',
                email='staff@example.com',
                password='password',
                role=UserRole.STAFF
            )
            
            assert not staff.is_admin()
            assert staff.is_staff()
            
            # Admin user
            admin = User(
                name='Admin User',
                email='admin@example.com',
                password='password',
                role=UserRole.ADMIN
            )
            
            assert admin.is_admin()
            assert admin.is_staff()
    
    def test_user_get_id(self, app):
        """Test Flask-Login get_id method."""
        with app.app_context():
            user = User(
                name='Test User',
                email='test@example.com',
                password='password'
            )
            user.save()
            
            assert user.get_id() == str(user.user_id)
    
    def test_user_to_dict(self, app):
        """Test user serialization to dictionary."""
        with app.app_context():
            user = User(
                name='Test User',
                email='test@example.com',
                password='password',
                department='Test Dept',
                role=UserRole.STAFF
            )
            user.save()
            
            user_dict = user.to_dict()
            
            assert user_dict['name'] == 'Test User'
            assert user_dict['email'] == 'test@example.com'
            assert user_dict['department'] == 'Test Dept'
            assert user_dict['role'] == 'staff'
            assert 'password_hash' not in user_dict
            
            # Test including sensitive information
            user_dict_sensitive = user.to_dict(include_sensitive=True)
            assert 'password_hash' in user_dict_sensitive


class TestUserDataAccess:
    """Test cases for UserDataAccess class."""
    
    def test_create_user(self, app, sample_user_data):
        """Test creating a user through data access layer."""
        with app.app_context():
            user_da = UserDataAccess()
            
            user = user_da.create_user(
                name=sample_user_data['name'],
                email=sample_user_data['email'],
                password=sample_user_data['password'],
                department=sample_user_data['department']
            )
            
            assert user is not None
            assert user.name == sample_user_data['name']
            assert user.email == sample_user_data['email'].lower()
            assert user.check_password(sample_user_data['password'])
    
    def test_create_duplicate_email(self, app):
        """Test creating user with duplicate email fails."""
        with app.app_context():
            user_da = UserDataAccess()
            
            # Create first user
            user1 = user_da.create_user(
                name='User One',
                email='same@example.com',
                password='password1'
            )
            assert user1 is not None
            
            # Try to create second user with same email
            user2 = user_da.create_user(
                name='User Two',
                email='same@example.com',
                password='password2'
            )
            assert user2 is None
    
    def test_authenticate_user(self, app, init_database):
        """Test user authentication."""
        with app.app_context():
            user_da = UserDataAccess()
            test_data = init_database
            
            # Test successful authentication
            user = user_da.authenticate_user('student@example.com', 'testpassword')
            assert user is not None
            assert user.email == 'student@example.com'
            
            # Test failed authentication - wrong password
            user = user_da.authenticate_user('student@example.com', 'wrongpassword')
            assert user is None
            
            # Test failed authentication - wrong email
            user = user_da.authenticate_user('nonexistent@example.com', 'testpassword')
            assert user is None
    
    def test_find_by_email(self, app, init_database):
        """Test finding user by email."""
        with app.app_context():
            user_da = UserDataAccess()
            
            # Test finding existing user
            user = user_da.find_by_email('student@example.com')
            assert user is not None
            assert user.email == 'student@example.com'
            
            # Test finding non-existent user
            user = user_da.find_by_email('nonexistent@example.com')
            assert user is None
    
    def test_find_by_role(self, app, init_database):
        """Test finding users by role."""
        with app.app_context():
            user_da = UserDataAccess()
            
            # Find students
            students = user_da.find_by_role(UserRole.STUDENT)
            assert len(students) == 1
            assert students[0].role == UserRole.STUDENT
            
            # Find staff
            staff = user_da.find_by_role(UserRole.STAFF)
            assert len(staff) == 1
            assert staff[0].role == UserRole.STAFF
            
            # Find admins
            admins = user_da.find_by_role(UserRole.ADMIN)
            assert len(admins) == 1
            assert admins[0].role == UserRole.ADMIN
    
    def test_find_by_department(self, app, init_database):
        """Test finding users by department."""
        with app.app_context():
            user_da = UserDataAccess()
            
            # Find users in Computer Science
            cs_users = user_da.find_by_department('Computer Science')
            assert len(cs_users) == 1
            assert cs_users[0].department == 'Computer Science'
            
            # Find users in IT Services
            it_users = user_da.find_by_department('IT Services')
            assert len(it_users) == 1
            assert it_users[0].department == 'IT Services'
    
    def test_deactivate_activate_user(self, app, init_database):
        """Test user deactivation and activation."""
        with app.app_context():
            user_da = UserDataAccess()
            test_data = init_database
            student = test_data['users']['student']
            
            # Test deactivation
            success = user_da.deactivate_user(student.user_id)
            assert success is True
            
            updated_user = user_da.get_by_id(student.user_id)
            assert updated_user.is_active is False
            
            # Test activation
            success = user_da.activate_user(student.user_id)
            assert success is True
            
            updated_user = user_da.get_by_id(student.user_id)
            assert updated_user.is_active is True
    
    def test_change_password(self, app, init_database):
        """Test password change through data access."""
        with app.app_context():
            user_da = UserDataAccess()
            test_data = init_database
            student = test_data['users']['student']
            
            # Change password
            success = user_da.change_password(student.user_id, 'newpassword')
            assert success is True
            
            # Verify old password doesn't work
            user = user_da.authenticate_user('student@example.com', 'testpassword')
            assert user is None
            
            # Verify new password works
            user = user_da.authenticate_user('student@example.com', 'newpassword')
            assert user is not None
    
    def test_update_role(self, app, init_database):
        """Test role update."""
        with app.app_context():
            user_da = UserDataAccess()
            test_data = init_database
            student = test_data['users']['student']
            
            # Update role from student to staff
            success = user_da.update_role(student.user_id, UserRole.STAFF)
            assert success is True
            
            updated_user = user_da.get_by_id(student.user_id)
            assert updated_user.role == UserRole.STAFF
    
    def test_search_users(self, app, init_database):
        """Test user search functionality."""
        with app.app_context():
            user_da = UserDataAccess()
            
            # Search by name
            results = user_da.search_users('Test Student')
            assert len(results) == 1
            assert 'Test Student' in results[0].name
            
            # Search by email
            results = user_da.search_users('student@example.com')
            assert len(results) == 1
            assert results[0].email == 'student@example.com'
            
            # Search by department
            results = user_da.search_users('Computer Science')
            assert len(results) == 1
            assert results[0].department == 'Computer Science'
    
    def test_get_user_statistics(self, app, init_database):
        """Test user statistics generation."""
        with app.app_context():
            user_da = UserDataAccess()
            
            stats = user_da.get_user_statistics()
            
            assert stats['total_users'] == 3
            assert stats['active_users'] == 3
            assert stats['inactive_users'] == 0
            assert stats['students'] == 1
            assert stats['staff'] == 1
            assert stats['admins'] == 1
            assert 'recent_registrations' in stats
    
    @pytest.mark.slow
    def test_bulk_operations(self, app):
        """Test bulk user operations."""
        with app.app_context():
            user_da = UserDataAccess()
            
            # Create multiple users
            users = []
            for i in range(5):
                user = user_da.create_user(
                    name=f'Bulk User {i}',
                    email=f'bulk{i}@example.com',
                    password='password',
                    department='Test Department'
                )
                users.append(user)
            
            # Bulk update department
            user_ids = [user.user_id for user in users]
            success = user_da.bulk_update_department(user_ids, 'New Department')
            assert success is True
            
            # Verify updates
            for user_id in user_ids:
                user = user_da.get_by_id(user_id)
                assert user.department == 'New Department'
