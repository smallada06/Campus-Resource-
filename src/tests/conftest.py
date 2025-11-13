"""
Test configuration and fixtures for the Campus Resource Hub application.

This module provides pytest configuration, fixtures, and utilities
for testing the Flask application.

Author: AiDD 2025
Date: October 28, 2025
"""

import pytest
import tempfile
import os
from datetime import datetime, timedelta

# Import the Flask app and database
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app, db
from models.user import User, UserRole
from models.resource import Resource, ResourceCategory, ResourceStatus
from models.booking import Booking, BookingStatus
from models.message import Message, MessageType
from data_access.user_data_access import UserDataAccess
from data_access.resource_data_access import ResourceDataAccess


@pytest.fixture(scope='session')
def app():
    """Create and configure a test Flask application."""
    # Create a temporary file for the test database
    db_fd, db_path = tempfile.mkstemp()
    
    # Create app with testing configuration
    test_app = create_app('testing')
    test_app.config['DATABASE_URL'] = 'sqlite:///' + db_path
    test_app.config['WTF_CSRF_ENABLED'] = False
    test_app.config['TESTING'] = True
    
    # Create application context
    with test_app.app_context():
        db.create_all()
        yield test_app
        
    # Clean up
    os.close(db_fd)
    os.unlink(db_path)


@pytest.fixture(scope='function')
def client(app):
    """Create a test client for the Flask application."""
    return app.test_client()


@pytest.fixture(scope='function')
def runner(app):
    """Create a test CLI runner for the Flask application."""
    return app.test_cli_runner()


@pytest.fixture(scope='function')
def auth_client(client):
    """Create an authenticated test client."""
    class AuthClient:
        def __init__(self, client):
            self.client = client
            self._user = None
        
        def login(self, email='test@example.com', password='testpassword'):
            """Log in a user."""
            return self.client.post('/auth/login', data={
                'email': email,
                'password': password
            }, follow_redirects=True)
        
        def logout(self):
            """Log out the current user."""
            return self.client.get('/auth/logout', follow_redirects=True)
        
        @property
        def user(self):
            return self._user
        
        @user.setter
        def user(self, user):
            self._user = user
    
    return AuthClient(client)


@pytest.fixture(scope='function')
def init_database(app):
    """Initialize the database with test data."""
    with app.app_context():
        # Clear all tables
        db.drop_all()
        db.create_all()
        
        # Create test users
        user_da = UserDataAccess()
        
        # Student user
        student = user_da.create_user(
            name='Test Student',
            email='student@example.com',
            password='testpassword',
            role=UserRole.STUDENT,
            department='Computer Science'
        )
        
        # Staff user
        staff = user_da.create_user(
            name='Test Staff',
            email='staff@example.com',
            password='testpassword',
            role=UserRole.STAFF,
            department='IT Services'
        )
        
        # Admin user
        admin = user_da.create_user(
            name='Test Admin',
            email='admin@example.com',
            password='testpassword',
            role=UserRole.ADMIN,
            department='Administration'
        )
        
        # Create test resources
        resource_da = ResourceDataAccess()
        
        conference_room = resource_da.create_resource(
            owner_id=staff.user_id,
            title='Conference Room A',
            description='Large conference room with AV equipment',
            category=ResourceCategory.CONFERENCE_ROOM,
            location='Building A, Room 101',
            capacity=20,
            price_per_hour=25.0,
            requires_approval=True,
            department='IT Services'
        )
        
        computer_lab = resource_da.create_resource(
            owner_id=staff.user_id,
            title='Computer Lab 1',
            description='Computer lab with 30 workstations',
            category=ResourceCategory.LABORATORY,
            location='Tech Building, Room 201',
            capacity=30,
            price_per_hour=0.0,
            requires_approval=False,
            department='Computer Science'
        )
        
        # Create test bookings
        tomorrow = datetime.utcnow() + timedelta(days=1)
        booking_start = tomorrow.replace(hour=9, minute=0, second=0, microsecond=0)
        booking_end = booking_start + timedelta(hours=2)
        
        booking = Booking(
            resource_id=conference_room.resource_id,
            requester_id=student.user_id,
            start_datetime=booking_start,
            end_datetime=booking_end,
            purpose='Team meeting',
            attendees_count=5
        )
        booking.save()
        
        yield {
            'users': {
                'student': student,
                'staff': staff,
                'admin': admin
            },
            'resources': {
                'conference_room': conference_room,
                'computer_lab': computer_lab
            },
            'bookings': {
                'team_meeting': booking
            }
        }


@pytest.fixture
def sample_user_data():
    """Provide sample user data for testing."""
    return {
        'name': 'John Doe',
        'email': 'john.doe@example.com',
        'password': 'securepassword123',
        'department': 'Engineering'
    }


@pytest.fixture
def sample_resource_data():
    """Provide sample resource data for testing."""
    return {
        'title': 'Test Resource',
        'description': 'A test resource for unit testing',
        'category': ResourceCategory.CLASSROOM,
        'location': 'Test Building, Room 999',
        'capacity': 15,
        'price_per_hour': 10.0,
        'requires_approval': True
    }


@pytest.fixture
def sample_booking_data():
    """Provide sample booking data for testing."""
    start_time = datetime.utcnow() + timedelta(days=1, hours=10)
    end_time = start_time + timedelta(hours=2)
    
    return {
        'start_datetime': start_time,
        'end_datetime': end_time,
        'purpose': 'Test booking purpose',
        'attendees_count': 8,
        'notes': 'This is a test booking'
    }


# Test utilities
class TestHelpers:
    """Helper methods for testing."""
    
    @staticmethod
    def create_test_user(email=None, role=UserRole.STUDENT, name=None):
        """Create a test user with default or custom attributes."""
        user_da = UserDataAccess()
        return user_da.create_user(
            name=name or 'Test User',
            email=email or 'test@example.com',
            password='testpassword',
            role=role,
            department='Test Department'
        )
    
    @staticmethod
    def create_test_resource(owner_id, title=None, category=None):
        """Create a test resource with default or custom attributes."""
        resource_da = ResourceDataAccess()
        return resource_da.create_resource(
            owner_id=owner_id,
            title=title or 'Test Resource',
            description='Test resource description',
            category=category or ResourceCategory.CLASSROOM,
            location='Test Location',
            capacity=10
        )
    
    @staticmethod
    def create_test_booking(resource_id, requester_id, hours_from_now=24):
        """Create a test booking starting at specified hours from now."""
        start_time = datetime.utcnow() + timedelta(hours=hours_from_now)
        end_time = start_time + timedelta(hours=2)
        
        booking = Booking(
            resource_id=resource_id,
            requester_id=requester_id,
            start_datetime=start_time,
            end_datetime=end_time,
            purpose='Test booking'
        )
        return booking.save()
    
    @staticmethod
    def assert_user_attributes(user, expected_data):
        """Assert that a user has expected attributes."""
        assert user.name == expected_data['name']
        assert user.email == expected_data['email']
        if 'department' in expected_data:
            assert user.department == expected_data['department']
        if 'role' in expected_data:
            assert user.role == expected_data['role']
    
    @staticmethod
    def assert_resource_attributes(resource, expected_data):
        """Assert that a resource has expected attributes."""
        assert resource.title == expected_data['title']
        assert resource.description == expected_data['description']
        assert resource.category == expected_data['category']
        assert resource.location == expected_data['location']
        assert resource.capacity == expected_data['capacity']
    
    @staticmethod
    def assert_booking_attributes(booking, expected_data):
        """Assert that a booking has expected attributes."""
        assert booking.purpose == expected_data['purpose']
        assert booking.attendees_count == expected_data['attendees_count']
        if 'notes' in expected_data:
            assert booking.notes == expected_data['notes']


# Make TestHelpers available as a fixture
@pytest.fixture
def helpers():
    """Provide test helper methods."""
    return TestHelpers


# Mock external services
@pytest.fixture
def mock_email_service(monkeypatch):
    """Mock email service for testing."""
    emails_sent = []
    
    def mock_send_email(to, subject, body, **kwargs):
        emails_sent.append({
            'to': to,
            'subject': subject,
            'body': body,
            **kwargs
        })
        return True
    
    # monkeypatch.setattr('app.email.send_email', mock_send_email)
    return emails_sent


@pytest.fixture
def mock_ai_service(monkeypatch):
    """Mock AI service for testing."""
    ai_requests = []
    
    def mock_ai_request(message, context=None):
        ai_requests.append({
            'message': message,
            'context': context,
            'timestamp': datetime.utcnow()
        })
        return {
            'message': f'Mock AI response to: {message}',
            'suggestions': ['Suggestion 1', 'Suggestion 2']
        }
    
    # monkeypatch.setattr('controllers.ai.ai_service.process_message', mock_ai_request)
    return ai_requests


# Performance testing fixtures
@pytest.fixture
def performance_timer():
    """Timer for performance testing."""
    import time
    
    class Timer:
        def __init__(self):
            self.start_time = None
            self.end_time = None
        
        def start(self):
            self.start_time = time.time()
        
        def stop(self):
            self.end_time = time.time()
        
        @property
        def elapsed(self):
            if self.start_time and self.end_time:
                return self.end_time - self.start_time
            return None
    
    return Timer()


# Database state management
@pytest.fixture(autouse=True)
def reset_database(app):
    """Reset database state before each test."""
    with app.app_context():
        # Clear all data but keep tables
        from sqlalchemy import text
        db.session.execute(text('DELETE FROM messages'))
        db.session.execute(text('DELETE FROM reviews'))
        db.session.execute(text('DELETE FROM bookings'))
        db.session.execute(text('DELETE FROM resources'))
        db.session.execute(text('DELETE FROM users'))
        db.session.commit()
        
        yield
        
        # Rollback any uncommitted changes
        db.session.rollback()


# Pytest configuration
def pytest_configure(config):
    """Configure pytest with custom markers."""
    config.addinivalue_line(
        "markers", "slow: marks tests as slow (deselect with '-m \"not slow\"')"
    )
    config.addinivalue_line(
        "markers", "integration: marks tests as integration tests"
    )
    config.addinivalue_line(
        "markers", "unit: marks tests as unit tests"
    )
    config.addinivalue_line(
        "markers", "auth: marks tests that require authentication"
    )
    config.addinivalue_line(
        "markers", "admin: marks tests that require admin privileges"
    )
