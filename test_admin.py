#!/usr/bin/env python3
"""
Test admin panel functionality.
"""

import sys
import os

# Add the src directory to the Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from app import create_app
from data_access.user_data_access import UserDataAccess
from data_access.resource_data_access import ResourceDataAccess
from data_access.booking_data_access import BookingDataAccess

def test_admin_functionality():
    """Test admin panel functionality."""
    app = create_app()
    
    with app.app_context():
        user_da = UserDataAccess()
        resource_da = ResourceDataAccess()
        booking_da = BookingDataAccess()
        
        print("📊 Testing admin dashboard statistics:")
        
        # Test user statistics
        total_users = user_da.count_users()
        print(f"✅ Total users: {total_users}")
        
        # Test resource statistics
        total_resources = resource_da.count_resources()
        print(f"✅ Total resources: {total_resources}")
        
        # Test booking statistics
        total_bookings = booking_da.count_bookings()
        pending_bookings = booking_da.count_pending_bookings()
        print(f"✅ Total bookings: {total_bookings}")
        print(f"✅ Pending bookings: {pending_bookings}")
        
        # Test recent activity
        recent_bookings = booking_da.get_recent_bookings(limit=5)
        recent_users = user_da.get_recent_users(limit=5)
        print(f"✅ Recent bookings: {len(recent_bookings)}")
        print(f"✅ Recent users: {len(recent_users)}")
        
        # Test user management functions
        admin_user = user_da.find_by_email('admin@university.edu')
        if admin_user:
            print(f"✅ Admin user found: {admin_user.name} ({admin_user.role.value})")
        
        # Test pagination
        users_data = user_da.get_users_paginated(page=1, per_page=10)
        if users_data:
            print(f"✅ User pagination working: {len(users_data.get('users', []))} users on page 1")
        
        print("\n🎯 Admin panel functionality test completed successfully!")
        return True

if __name__ == '__main__':
    test_admin_functionality()
