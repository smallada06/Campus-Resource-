#!/usr/bin/env python3
"""
Create admin user with university.edu email
"""
import sys
import os

# Add the src directory to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from app import create_app
from database import db
from models.user import User, UserRole

def create_university_admin():
    app = create_app()
    
    with app.app_context():
        # Check if admin user already exists
        admin = User.query.filter_by(email='admin@university.edu').first()
        
        if admin:
            print("University admin user already exists!")
            print(f"Name: {admin.name}")
            print(f"Email: {admin.email}")
            print(f"Role: {admin.role}")
            
            # Update role to ensure it's ADMIN
            if admin.role != UserRole.ADMIN:
                admin.role = UserRole.ADMIN
                db.session.commit()
                print("✅ Updated role to ADMIN")
            return
        
        # Create admin user
        admin = User(
            name="Admin User",
            email="admin@university.edu", 
            password="admin123",
            role=UserRole.ADMIN
        )
        
        db.session.add(admin)
        db.session.commit()
        
        print("✅ University admin user created successfully!")
        print(f"Email: admin@university.edu")
        print(f"Password: admin123")
        print(f"Role: {UserRole.ADMIN}")

if __name__ == "__main__":
    create_university_admin()
