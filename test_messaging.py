#!/usr/bin/env python3
"""
Test messaging system functionality.
"""

import sys
import os

# Add the src directory to the Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from app import create_app
from data_access.message_data_access import MessageDataAccess
from data_access.user_data_access import UserDataAccess
from models.message import MessageType

def test_messaging_system():
    """Test the messaging system functionality."""
    app = create_app()
    
    with app.app_context():
        message_da = MessageDataAccess()
        user_da = UserDataAccess()
        
        # Get test users
        sender = user_da.find_by_email('alice.smith@student.university.edu')
        receiver = user_da.find_by_email('sarah.johnson@university.edu')
        
        if not sender or not receiver:
            print("❌ Test users not found")
            return False
            
        print(f"📝 Testing messaging system:")
        print(f"   Sender: {sender.name} ({sender.email})")
        print(f"   Receiver: {receiver.name} ({receiver.email})")
        
        # Test message creation
        message = message_da.create_message(
            sender_id=sender.user_id,
            receiver_id=receiver.user_id,
            subject="Test Message from Script",
            content="This is a test message to verify the messaging system is working correctly.",
            message_type=MessageType.GENERAL
        )
        
        if message:
            print(f"✅ Message created successfully! ID: {message.message_id}")
            print(f"   Subject: {message.subject}")
            print(f"   Status: {message.status.value}")
            
            # Test getting received messages
            received_messages = message_da.get_user_received_messages(receiver.user_id)
            print(f"✅ Receiver has {len(received_messages)} messages")
            
            # Test getting sent messages
            sent_messages = message_da.get_user_sent_messages(sender.user_id)
            print(f"✅ Sender has sent {len(sent_messages)} messages")
            
            # Test unread count
            unread_count = message_da.get_unread_count(receiver.user_id)
            print(f"✅ Receiver has {unread_count} unread messages")
            
            # Test marking as read
            success = message_da.mark_as_read(message.message_id, receiver.user_id)
            if success:
                print("✅ Message marked as read successfully")
                
                # Check unread count again
                new_unread_count = message_da.get_unread_count(receiver.user_id)
                print(f"✅ Unread count after reading: {new_unread_count}")
            else:
                print("❌ Failed to mark message as read")
                
            return True
        else:
            print("❌ Failed to create message")
            return False

if __name__ == '__main__':
    test_messaging_system()
