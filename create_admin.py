#!/usr/bin/env python3
"""
Create admin user for Campus Resource Hub
"""
import sys
import os

# Add the src directory to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from app import create_app
from database import db
from models.user import User, UserRole

def create_admin_user():
    app = create_app()
    
    with app.app_context():
        # Check if admin user already exists
        admin = User.query.filter_by(email='admin@campus.edu').first()
        
        if admin:
            print("Admin user already exists!")
            print(f"Name: {admin.name}")
            print(f"Email: {admin.email}")
            print(f"Role: {admin.role}")
            return
        
        # Create admin user
        admin = User(
            name="Admin User",
            email="admin@campus.edu", 
            password="admin123",
            role=UserRole.ADMIN
        )
        
        db.session.add(admin)
        db.session.commit()
        
        print("✅ Admin user created successfully!")
        print(f"Email: admin@campus.edu")
        print(f"Password: admin123")
        print(f"Role: {UserRole.ADMIN}")

if __name__ == "__main__":
    create_admin_user()
