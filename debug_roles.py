#!/usr/bin/env python3
"""
Debug role checking issue
"""
import sys
import os

# Add the src directory to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from app import create_app
from database import db
from models.user import User, UserRole

def debug_role_issue():
    app = create_app()
    
    with app.app_context():
        # Get the admin user
        admin = User.query.filter_by(email='admin@university.edu').first()
        
        if admin:
            print(f"Admin user found: {admin.name}")
            print(f"Email: {admin.email}")
            print(f"Role: {admin.role}")
            print(f"Role type: {type(admin.role)}")
            print(f"Role repr: {repr(admin.role)}")
            print(f"UserRole.ADMIN: {UserRole.ADMIN}")
            print(f"UserRole.ADMIN type: {type(UserRole.ADMIN)}")
            print(f"UserRole.ADMIN repr: {repr(UserRole.ADMIN)}")
            print(f"Equality check: {admin.role == UserRole.ADMIN}")
            print(f"Identity check: {admin.role is UserRole.ADMIN}")
            print(f"String comparison: {str(admin.role) == str(UserRole.ADMIN)}")
            
            # Test the role checking logic
            roles = [UserRole.ADMIN, UserRole.STAFF]
            print(f"Required roles: {roles}")
            print(f"Role in list: {admin.role in roles}")
            
            # Test is_admin method
            print(f"is_admin() result: {admin.is_admin()}")
            
        else:
            print("Admin user not found")
            
        # List all users
        print("\nAll users:")
        users = User.query.all()
        for user in users:
            print(f"  {user.email}: {user.role} (type: {type(user.role)})")

if __name__ == "__main__":
    debug_role_issue()
