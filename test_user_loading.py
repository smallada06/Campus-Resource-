#!/usr/bin/env python3
"""
Test Flask-Login user loading
"""
import sys
import os

# Add the src directory to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from app import create_app
from database import db
from models.user import User, UserRole

def test_user_loading():
    app = create_app()
    
    with app.app_context():
        # Get the admin user
        admin = User.query.filter_by(email='admin@university.edu').first()
        
        if admin:
            print(f"✅ Admin user found in database:")
            print(f"   ID: {admin.user_id}")
            print(f"   Name: {admin.name}")
            print(f"   Email: {admin.email}")
            print(f"   Role: {admin.role}")
            print(f"   Role type: {type(admin.role)}")
            print(f"   is_admin(): {admin.is_admin()}")
            
            # Test user loading by ID (what Flask-Login does)
            from database import db
            loaded_user = db.session.get(User, admin.user_id)
            if loaded_user:
                print(f"\n✅ User loading by ID works:")
                print(f"   Loaded user: {loaded_user.email}")
                print(f"   Loaded role: {loaded_user.role}")
                print(f"   Loaded role type: {type(loaded_user.role)}")
                print(f"   Same object: {admin is loaded_user}")
                print(f"   Equal objects: {admin == loaded_user}")
                print(f"   Role equality: {admin.role == loaded_user.role}")
            else:
                print(f"❌ Failed to load user by ID {admin.user_id}")
                
        else:
            print("❌ Admin user not found in database")

if __name__ == "__main__":
    test_user_loading()
