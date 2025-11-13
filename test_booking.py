#!/usr/bin/env python3
"""
Test booking system functionality.
"""

import sys
import os
from datetime import datetime, timedelta

# Add the src directory to the Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from app import create_app
from data_access.booking_data_access import BookingDataAccess
from data_access.resource_data_access import ResourceDataAccess
from data_access.user_data_access import UserDataAccess

def test_booking_system():
    """Test the booking system functionality."""
    app = create_app()
    
    with app.app_context():
        booking_da = BookingDataAccess()
        resource_da = ResourceDataAccess()
        user_da = UserDataAccess()
        
        # Get test user and resource
        user = user_da.find_by_email('alice.smith@student.university.edu')
        resources = resource_da.get_all_resources()
        
        if not user:
            print("❌ Test user not found")
            return False
            
        if not resources:
            print("❌ No resources found")
            return False
            
        resource = resources[0]  # Get first resource
        
        print(f"📝 Testing booking system with:")
        print(f"   User: {user.name} ({user.email})")
        print(f"   Resource: {resource.title}")
        
        # Test booking creation - use future date to avoid conflicts
        start_time = datetime.now() + timedelta(days=7, hours=10)  # Next week at 10 AM
        end_time = start_time + timedelta(hours=2)
        
        booking = booking_da.create_booking(
            requester_id=user.user_id,
            resource_id=resource.resource_id,
            start_time=start_time,
            end_time=end_time,
            purpose="Testing booking system",
            attendees=1
        )
        
        if booking:
            print(f"✅ Booking created successfully! ID: {booking.booking_id}")
            print(f"   Status: {booking.status.value}")
            print(f"   Start: {booking.start_datetime}")
            print(f"   End: {booking.end_datetime}")
            
            # Test conflict detection
            conflict_booking = booking_da.create_booking(
                requester_id=user.user_id,
                resource_id=resource.resource_id,
                start_time=start_time,
                end_time=end_time,
                purpose="Testing conflict detection",
                attendees=1
            )
            
            if conflict_booking:
                print("❌ Conflict detection failed - overlapping booking was created")
                return False
            else:
                print("✅ Conflict detection working - overlapping booking rejected")
            
            # Test availability check
            conflicts = booking_da.check_availability(resource.resource_id, start_time, end_time)
            if conflicts:
                print(f"✅ Availability check working - found {len(conflicts)} conflicts")
            else:
                print("❌ Availability check failed - should have found conflicts")
                
            return True
        else:
            print("❌ Failed to create booking")
            return False

if __name__ == '__main__':
    test_booking_system()
