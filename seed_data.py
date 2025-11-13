#!/usr/bin/env python3
"""
Sample data seeding script for Campus Resource Hub.

This script populates the database with sample data for testing and demonstration purposes.
Run this script after setting up the database to have data to work with.

Usage:
    python seed_data.py

Author: AiDD 2025
Date: November 5, 2025
"""

import sys
import os
from datetime import datetime, timedelta
from werkzeug.security import generate_password_hash

# Add the src directory to the Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from app import create_app
from models import db
from models.user import User, UserRole
from models.resource import Resource, ResourceCategory, ResourceStatus
from models.booking import Booking, BookingStatus
from models.review import Review
from models.message import Message, MessageStatus
from utils.security import hash_password


def create_sample_users():
    """Create sample users with different roles."""
    print("Creating sample users...")
    
    users = [
        {
            'name': 'Admin User',
            'email': 'admin@university.edu',
            'password': 'admin123',
            'role': UserRole.ADMIN,
            'department': 'IT Department',
            'student_id': 'ADM001',
            'bio': 'System administrator responsible for managing campus resources.'
        },
        {
            'name': 'Dr. Sarah Johnson',
            'email': 'sarah.johnson@university.edu',
            'password': 'staff123',
            'role': UserRole.STAFF,
            'department': 'Computer Science',
            'student_id': 'CS001',
            'bio': 'Professor of Computer Science, specializing in AI and machine learning.'
        },
        {
            'name': 'Mike Wilson',
            'email': 'mike.wilson@university.edu',
            'password': 'staff123',
            'role': UserRole.STAFF,
            'department': 'Physics',
            'student_id': 'PHY001',
            'bio': 'Lab coordinator for the Physics department.'
        },
        {
            'name': 'Alice Smith',
            'email': 'alice.smith@student.university.edu',
            'password': 'student123',
            'role': UserRole.STUDENT,
            'department': 'Computer Science',
            'student_id': 'CS2021001',
            'bio': 'Senior computer science student interested in web development.'
        },
        {
            'name': 'Bob Brown',
            'email': 'bob.brown@student.university.edu',
            'password': 'student123',
            'role': UserRole.STUDENT,
            'department': 'Physics',
            'student_id': 'PHY2022002',
            'bio': 'Physics major focusing on quantum mechanics.'
        },
        {
            'name': 'Carol Davis',
            'email': 'carol.davis@student.university.edu',
            'password': 'student123',
            'role': UserRole.STUDENT,
            'department': 'Mathematics',
            'student_id': 'MATH2021003',
            'bio': 'Mathematics student with interests in applied statistics.'
        },
        {
            'name': 'David Miller',
            'email': 'david.miller@student.university.edu',
            'password': 'student123',
            'role': UserRole.STUDENT,
            'department': 'Engineering',
            'student_id': 'ENG2020004',
            'bio': 'Engineering student working on robotics projects.'
        },
        {
            'name': 'Emily Wilson',
            'email': 'emily.wilson@student.university.edu',
            'password': 'student123',
            'role': UserRole.STUDENT,
            'department': 'Computer Science',
            'student_id': 'CS2022005',
            'bio': 'Computer science student passionate about cybersecurity.'
        }
    ]
    
    created_users = []
    for user_data in users:
        # Check if user already exists
        existing_user = User.query.filter_by(email=user_data['email']).first()
        if existing_user:
            print(f"User {user_data['email']} already exists, skipping...")
            created_users.append(existing_user)
            continue
        
        user = User(
            name=user_data['name'],
            email=user_data['email'],
            password=user_data['password'],
            role=user_data['role'],
            department=user_data['department']
        )
        user.student_id = user_data['student_id']
        user.bio = user_data['bio']
        user.is_active = True
        user.created_at = datetime.utcnow()
        
        db.session.add(user)
        created_users.append(user)
        print(f"Created user: {user_data['name']} ({user_data['email']})")
    
    db.session.commit()
    return created_users


def create_sample_resources(users):
    """Create sample resources."""
    print("Creating sample resources...")
    
    # Find staff/admin users to be resource owners
    staff_users = [u for u in users if u.role in [UserRole.STAFF, UserRole.ADMIN]]
    
    resources = [
        {
            'name': 'Computer Lab A',
            'description': 'Modern computer lab with 30 high-performance workstations, perfect for programming and data analysis courses.',
            'type': ResourceCategory.CLASSROOM,
            'location': 'Science Building, Room 101',
            'capacity': 30,
            'hourly_rate': 0.0,
            'availability_hours': 'Mon-Fri 8AM-8PM, Sat 9AM-5PM',
            'department': 'Computer Science'
        },
        {
            'name': 'Physics Research Lab',
            'description': 'Advanced physics laboratory equipped with quantum optics and laser systems for research projects.',
            'type': ResourceCategory.LABORATORY,
            'location': 'Physics Building, Room 201',
            'capacity': 12,
            'hourly_rate': 25.0,
            'availability_hours': 'Mon-Fri 9AM-6PM',
            'department': 'Physics'
        },
        {
            'name': 'Main Auditorium',
            'description': 'Large auditorium with 200 seats, projection system, and audio equipment for lectures and presentations.',
            'type': ResourceCategory.AUDITORIUM,
            'location': 'Main Building, Auditorium',
            'capacity': 200,
            'hourly_rate': 50.0,
            'availability_hours': 'Mon-Sun 8AM-10PM',
            'department': 'General'
        },
        {
            'name': 'Study Room 1',
            'description': 'Quiet study room with whiteboard and comfortable seating for group study sessions.',
            'type': ResourceCategory.CLASSROOM,  # Using classroom as study room category
            'location': 'Library, Level 2',
            'capacity': 8,
            'hourly_rate': 0.0,
            'availability_hours': '24/7',
            'department': 'Library'
        },
        {
            'name': 'Study Room 2',
            'description': 'Small study room perfect for team meetings and collaborative work.',
            'type': ResourceCategory.CLASSROOM,  # Using classroom as study room category
            'location': 'Library, Level 3',
            'capacity': 6,
            'hourly_rate': 0.0,
            'availability_hours': '24/7',
            'department': 'Library'
        },
        {
            'name': 'Projector Cart A',
            'description': 'Portable projector with cart, cables, and wireless presentation adapter.',
            'type': ResourceCategory.EQUIPMENT,
            'location': 'AV Department',
            'capacity': 1,
            'hourly_rate': 10.0,
            'availability_hours': 'Mon-Fri 8AM-5PM',
            'department': 'AV Services'
        },
        {
            'name': 'Conference Room B',
            'description': 'Executive conference room with video conferencing capabilities and seating for 12.',
            'type': ResourceCategory.CONFERENCE_ROOM,
            'location': 'Administration Building, 3rd Floor',
            'capacity': 12,
            'hourly_rate': 30.0,
            'availability_hours': 'Mon-Fri 7AM-7PM',
            'department': 'Administration'
        },
        {
            'name': 'Laptop Cart - 20 units',
            'description': 'Mobile cart with 20 laptops for classroom use, includes charging station.',
            'type': ResourceCategory.EQUIPMENT,
            'location': 'IT Services',
            'capacity': 20,
            'hourly_rate': 5.0,
            'availability_hours': 'Mon-Fri 8AM-6PM',
            'department': 'IT Services'
        },
        {
            'name': 'Chemistry Lab 1',
            'description': 'General chemistry laboratory with fume hoods and safety equipment.',
            'type': ResourceCategory.LABORATORY,
            'location': 'Science Building, Room 301',
            'capacity': 20,
            'hourly_rate': 15.0,
            'availability_hours': 'Mon-Fri 8AM-6PM',
            'department': 'Chemistry'
        },
        {
            'name': 'Seminar Room C',
            'description': 'Small seminar room ideal for workshops and small group discussions.',
            'type': ResourceCategory.CLASSROOM,
            'location': 'Academic Building, Room 205',
            'capacity': 15,
            'hourly_rate': 0.0,
            'availability_hours': 'Mon-Fri 8AM-9PM',
            'department': 'Academic Affairs'
        }
    ]
    
    created_resources = []
    for i, resource_data in enumerate(resources):
        # Assign resource to a staff member (cycle through staff users)
        owner = staff_users[i % len(staff_users)]
        
        resource = Resource(
            owner_id=owner.user_id,
            title=resource_data['name'],
            description=resource_data['description'],
            category=resource_data['type'],
            location=resource_data['location'],
            capacity=resource_data['capacity'],
            hourly_rate=resource_data['hourly_rate'],
            availability_hours=resource_data['availability_hours'],
            department=resource_data['department'],
            status=ResourceStatus.ACTIVE,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        
        db.session.add(resource)
        created_resources.append(resource)
        print(f"Created resource: {resource_data['name']}")
    
    db.session.commit()
    return created_resources


def create_sample_bookings(users, resources):
    """Create sample bookings."""
    print("Creating sample bookings...")
    
    student_users = [u for u in users if u.role == UserRole.STUDENT]
    
    # Create bookings for the next few weeks
    base_date = datetime.now().replace(hour=9, minute=0, second=0, microsecond=0)
    
    bookings_data = [
        # Future bookings
        {
            'user': student_users[0],  # Alice
            'resource': resources[0],  # Computer Lab A
            'start_time': base_date + timedelta(days=1, hours=2),
            'end_time': base_date + timedelta(days=1, hours=4),
            'purpose': 'Data structures assignment - need to work on binary trees implementation',
            'attendees': 1,
            'status': BookingStatus.APPROVED
        },
        {
            'user': student_users[1],  # Bob
            'resource': resources[3],  # Study Room 1
            'start_time': base_date + timedelta(days=2, hours=1),
            'end_time': base_date + timedelta(days=2, hours=3),
            'purpose': 'Group study session for physics exam preparation',
            'attendees': 4,
            'status': BookingStatus.PENDING
        },
        {
            'user': student_users[2],  # Carol
            'resource': resources[1],  # Physics Research Lab
            'start_time': base_date + timedelta(days=3, hours=3),
            'end_time': base_date + timedelta(days=3, hours=5),
            'purpose': 'Senior thesis research - quantum optics experiments',
            'attendees': 2,
            'status': BookingStatus.APPROVED
        },
        {
            'user': student_users[3],  # David
            'resource': resources[6],  # Conference Room B
            'start_time': base_date + timedelta(days=4, hours=2),
            'end_time': base_date + timedelta(days=4, hours=4),
            'purpose': 'Engineering capstone project team meeting',
            'attendees': 8,
            'status': BookingStatus.PENDING
        },
        {
            'user': student_users[0],  # Alice
            'resource': resources[4],  # Study Room 2
            'start_time': base_date + timedelta(days=5, hours=1),
            'end_time': base_date + timedelta(days=5, hours=3),
            'purpose': 'Algorithm design study group',
            'attendees': 5,
            'status': BookingStatus.APPROVED
        },
        # Past bookings
        {
            'user': student_users[1],  # Bob
            'resource': resources[0],  # Computer Lab A
            'start_time': base_date - timedelta(days=3, hours=-2),
            'end_time': base_date - timedelta(days=3, hours=0),
            'purpose': 'Web development project work',
            'attendees': 1,
            'status': BookingStatus.APPROVED
        },
        {
            'user': student_users[2],  # Carol
            'resource': resources[3],  # Study Room 1
            'start_time': base_date - timedelta(days=2, hours=-1),
            'end_time': base_date - timedelta(days=2, hours=1),
            'purpose': 'Statistics homework group session',
            'attendees': 6,
            'status': BookingStatus.APPROVED
        }
    ]
    
    created_bookings = []
    for booking_data in bookings_data:
        booking = Booking(
            resource_id=booking_data['resource'].resource_id,
            requester_id=booking_data['user'].user_id,
            start_datetime=booking_data['start_time'],
            end_datetime=booking_data['end_time'],
            purpose=booking_data['purpose'],
            attendees=booking_data['attendees'],
            status=booking_data['status'],
            created_at=datetime.utcnow()
        )
        
        # If booking is approved, set approval details
        if booking_data['status'] == BookingStatus.APPROVED:
            # Find a staff member to be the approver
            staff_user = next(u for u in users if u.role in [UserRole.STAFF, UserRole.ADMIN])
            booking.approved_by_id = staff_user.user_id
            booking.approved_at = datetime.utcnow()
        
        db.session.add(booking)
        created_bookings.append(booking)
        print(f"Created booking: {booking_data['user'].name} -> {booking_data['resource'].title}")
    
    db.session.commit()
    return created_bookings


def create_sample_reviews(users, resources, bookings):
    """Create sample reviews for resources."""
    print("Creating sample reviews...")
    
    reviews_data = [
        {
            'user': users[3],  # Alice (student)
            'resource': resources[0],  # Computer Lab A
            'rating': 5,
            'comment': 'Excellent lab with fast computers and reliable internet. Perfect for coding assignments!'
        },
        {
            'user': users[4],  # Bob (student)
            'resource': resources[0],  # Computer Lab A
            'rating': 4,
            'comment': 'Great facility overall. Could use a few more power outlets, but the equipment is top-notch.'
        },
        {
            'user': users[5],  # Carol (student)
            'resource': resources[3],  # Study Room 1
            'rating': 5,
            'comment': 'Perfect quiet space for group study. Love the whiteboard and comfortable chairs.'
        },
        {
            'user': users[6],  # David (student)
            'resource': resources[1],  # Physics Research Lab
            'rating': 4,
            'comment': 'Well-equipped lab with advanced instruments. Staff is very helpful with equipment setup.'
        },
        {
            'user': users[3],  # Alice (student)
            'resource': resources[4],  # Study Room 2
            'rating': 3,
            'comment': 'Good space but could be a bit larger. Sometimes feels cramped with 6 people.'
        }
    ]
    
    created_reviews = []
    for review_data in reviews_data:
        review = Review(
            reviewer_id=review_data['user'].user_id,
            resource_id=review_data['resource'].resource_id,
            rating=review_data['rating'],
            comment=review_data['comment'],
            created_at=datetime.utcnow()
        )
        
        db.session.add(review)
        created_reviews.append(review)
        print(f"Created review: {review_data['user'].name} -> {review_data['resource'].title} ({review_data['rating']} stars)")
    
    db.session.commit()
    return created_reviews


def create_sample_messages(users):
    """Create sample messages between users."""
    print("Creating sample messages...")
    
    messages_data = [
        {
            'sender': users[3],  # Alice (student)
            'recipient': users[1],  # Dr. Sarah Johnson (staff)
            'subject': 'Question about Computer Lab A availability',
            'content': 'Hi Dr. Johnson, I wanted to ask about the availability of Computer Lab A for our upcoming hackathon event. Would it be possible to book it for the entire weekend?'
        },
        {
            'sender': users[1],  # Dr. Sarah Johnson (staff)
            'recipient': users[3],  # Alice (student)
            'subject': 'Re: Question about Computer Lab A availability',
            'content': 'Hi Alice, thanks for reaching out. The lab is available for weekend bookings. Please submit a formal booking request through the system and I\'ll approve it promptly.'
        },
        {
            'sender': users[4],  # Bob (student)
            'recipient': users[2],  # Mike Wilson (staff)
            'subject': 'Physics Research Lab training request',
            'content': 'Hello Mr. Wilson, I\'m interested in using the Physics Research Lab for my senior thesis project. Could we schedule a training session for the quantum optics equipment?'
        }
    ]
    
    created_messages = []
    for msg_data in messages_data:
        message = Message(
            sender_id=msg_data['sender'].user_id,
            receiver_id=msg_data['recipient'].user_id,
            subject=msg_data['subject'],
            content=msg_data['content'],
            status=MessageStatus.READ,
            created_at=datetime.utcnow()
        )
        
        db.session.add(message)
        created_messages.append(message)
        print(f"Created message: {msg_data['sender'].name} -> {msg_data['recipient'].name}")
    
    db.session.commit()
    return created_messages


def main():
    """Main function to seed all sample data."""
    print("🌱 Starting Campus Resource Hub data seeding...")
    print("=" * 50)
    
    # Create Flask app and database context
    app = create_app()
    
    with app.app_context():
        try:
            # Create all tables
            print("Creating database tables...")
            db.create_all()
            
            # Seed data
            users = create_sample_users()
            resources = create_sample_resources(users)
            bookings = create_sample_bookings(users, resources)
            reviews = create_sample_reviews(users, resources, bookings)
            messages = create_sample_messages(users)
            
            print("=" * 50)
            print("✅ Sample data seeding completed successfully!")
            print(f"Created:")
            print(f"  - {len(users)} users")
            print(f"  - {len(resources)} resources")
            print(f"  - {len(bookings)} bookings")
            print(f"  - {len(reviews)} reviews")
            print(f"  - {len(messages)} messages")
            
            print("\n📋 Test Accounts:")
            print("  Admin: admin@university.edu / admin123")
            print("  Staff: sarah.johnson@university.edu / staff123")
            print("  Student: alice.smith@student.university.edu / student123")
            
            print("\n🚀 You can now start the application and test with this data!")
            
        except Exception as e:
            print(f"❌ Error during seeding: {e}")
            db.session.rollback()
            return 1
    
    return 0


if __name__ == "__main__":
    exit(main())
