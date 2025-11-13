"""
Simple model tests for Campus Resource Hub.

This module contains basic tests for the database models
without requiring the full application setup.
"""

import pytest
import sys
import os

# Add the src directory to the path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from models.user import User, UserRole


def test_user_creation():
    """Test basic user creation."""
    user = User(
        name="Test User",
        email="test@example.com",
        password="testpassword123",
        department="Test Department",
        role=UserRole.STUDENT
    )
    
    assert user.name == "Test User"
    assert user.email == "test@example.com"
    assert user.department == "Test Department"
    assert user.role == UserRole.STUDENT
    assert user.is_active == True


def test_password_hashing():
    """Test password hashing functionality."""
    user = User(
        name="Test User",
        email="test@example.com",
        password="testpassword123",
        department="Test Department"
    )
    
    # Verify password was hashed
    assert user.password_hash is not None
    assert user.password_hash != "testpassword123"
    
    # Verify password checking works
    assert user.check_password("testpassword123") == True
    assert user.check_password("wrongpassword") == False


def test_user_roles():
    """Test user role functionality."""
    # Test student role
    student = User(name="Student", email="student@test.com", password="pass123", role=UserRole.STUDENT)
    assert student.role == UserRole.STUDENT
    
    # Test staff role
    staff = User(name="Staff", email="staff@test.com", password="pass123", role=UserRole.STAFF)
    assert staff.role == UserRole.STAFF
    
    # Test admin role
    admin = User(name="Admin", email="admin@test.com", password="pass123", role=UserRole.ADMIN)
    assert admin.role == UserRole.ADMIN


if __name__ == "__main__":
    # Run the tests
    print("Running basic model tests...")
    
    print("Testing user creation...")
    test_user_creation()
    print("✅ User creation test passed!")
    
    print("Testing password hashing...")
    test_password_hashing()
    print("✅ Password hashing test passed!")
    
    print("Testing user roles...")
    test_user_roles()
    print("✅ User roles test passed!")
    
    print("\n🎉 All basic model tests passed!")
    print("The core models are working correctly!")
