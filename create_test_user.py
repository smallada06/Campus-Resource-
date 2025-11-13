#!/usr/bin/env python3
"""
Simple script to create a test user for authentication testing.
"""

import sys
import os

# Add the src directory to the Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from app import create_app
from database import db
from models.user import User, UserRole
from utils.security import hash_password

def create_test_user():
    """Create a test user for authentication testing."""
    app = create_app()
    
    with app.app_context():
        # Create tables if they don't exist
        db.create_all()
        
        # Check if test user already exists
        existing_user = User.query.filter_by(email='test@iu.edu').first()
        if existing_user:
            print("Test user already exists!")
            return
        
        # Create test user
        test_user = User(
            name='Test User',
            email='test@iu.edu',
            password='password123',
            role=UserRole.STUDENT,
            department='Computer Science'
        )
        
        db.session.add(test_user)
        db.session.commit()
        
        print("Test user created successfully!")
        print("Email: test@iu.edu")
        print("Password: password123")

if __name__ == '__main__':
    create_test_user()
