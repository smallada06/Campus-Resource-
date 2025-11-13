#!/usr/bin/env python3
"""
Quick test script to verify authentication is working.
"""

import sys
import os

# Add the src directory to the Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from app import create_app
from data_access.user_data_access import UserDataAccess

def test_authentication():
    """Test user authentication."""
    app = create_app()
    
    with app.app_context():
        user_da = UserDataAccess()
        
        # Try to authenticate the test user
        user = user_da.authenticate_user('test@iu.edu', 'password123')
        
        if user:
            print(f"✅ Authentication successful! User: {user.name} ({user.email})")
            print(f"   Role: {user.role.value}")
            print(f"   Active: {user.is_active}")
            return True
        else:
            print("❌ Authentication failed!")
            return False

if __name__ == '__main__':
    test_authentication()
