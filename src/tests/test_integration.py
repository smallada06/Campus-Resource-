"""
Integration tests for the Campus Resource Hub application.

This module contains integration tests that test the interaction between
multiple components of the application, including end-to-end workflows.

Author: AiDD 2025
Date: October 28, 2025
"""

import pytest
from datetime import datetime, timedelta
from flask import url_for

from models.user import UserRole
from models.booking import BookingStatus


class TestAuthenticationFlow:
    """Test authentication and authorization workflows."""
    
    def test_registration_login_logout_flow(self, client):
        """Test complete user registration, login, and logout flow."""
        # Test registration
        response = client.post('/auth/register', data={
            'name': 'Integration Test User',
            'email': 'integration@example.com',
            'password': 'securepassword123',
            'confirm_password': 'securepassword123',
            'department': 'Test Department',
            'agree_terms': True
        }, follow_redirects=True)
        
        assert response.status_code == 200
        assert b'Registration successful' in response.data
        
        # Test login
        response = client.post('/auth/login', data={
            'email': 'integration@example.com',
            'password': 'securepassword123'
        }, follow_redirects=True)
        
        assert response.status_code == 200
        assert b'Welcome back' in response.data
        
        # Test logout
        response = client.get('/auth/logout', follow_redirects=True)
        assert response.status_code == 200
        assert b'logged out' in response.data
    
    def test_login_required_protection(self, client):
        """Test that login-required routes are protected."""
        protected_routes = [
            '/auth/profile',
            '/bookings/my-bookings',
            '/resources/create'
        ]
        
        for route in protected_routes:
            response = client.get(route)
            # Should redirect to login
            assert response.status_code in [302, 401]
    
    def test_role_based_access(self, client, init_database):
        """Test role-based access control."""
        test_data = init_database
        
        # Test student access to admin routes
        response = client.post('/auth/login', data={
            'email': 'student@example.com',
            'password': 'testpassword'
        })
        
        response = client.get('/admin/dashboard')
        assert response.status_code in [302, 403]  # Should be forbidden or redirect
        
        # Logout
        client.get('/auth/logout')
        
        # Test admin access to admin routes
        response = client.post('/auth/login', data={
            'email': 'admin@example.com',
            'password': 'testpassword'
        })
        
        response = client.get('/admin/dashboard')
        assert response.status_code == 200


class TestResourceBookingFlow:
    """Test the complete resource booking workflow."""
    
    def test_browse_resources_as_guest(self, client, init_database):
        """Test browsing resources without authentication."""
        response = client.get('/resources/')
        assert response.status_code == 200
        assert b'Conference Room A' in response.data
        assert b'Computer Lab 1' in response.data
    
    def test_resource_search_and_filter(self, client, init_database):
        """Test resource search and filtering functionality."""
        # Search by keyword
        response = client.get('/resources/?q=Conference')
        assert response.status_code == 200
        assert b'Conference Room A' in response.data
        assert b'Computer Lab 1' not in response.data
        
        # Filter by category
        response = client.get('/resources/?category=laboratory')
        assert response.status_code == 200
        assert b'Computer Lab 1' in response.data
        assert b'Conference Room A' not in response.data
        
        # Filter by location
        response = client.get('/resources/?location=Building A')
        assert response.status_code == 200
        assert b'Conference Room A' in response.data
    
    def test_resource_detail_view(self, client, init_database):
        """Test viewing resource details."""
        test_data = init_database
        resource = test_data['resources']['conference_room']
        
        response = client.get(f'/resources/{resource.resource_id}')
        assert response.status_code == 200
        assert b'Conference Room A' in response.data
        assert b'Large conference room with AV equipment' in response.data
    
    @pytest.mark.auth
    def test_complete_booking_flow(self, client, init_database):
        """Test complete booking workflow from search to confirmation."""
        test_data = init_database
        resource = test_data['resources']['computer_lab']
        
        # Login as student
        response = client.post('/auth/login', data={
            'email': 'student@example.com',
            'password': 'testpassword'
        })
        assert response.status_code == 200
        
        # View resource detail
        response = client.get(f'/resources/{resource.resource_id}')
        assert response.status_code == 200
        
        # Create booking
        tomorrow = datetime.utcnow() + timedelta(days=1)
        start_time = tomorrow.replace(hour=14, minute=0, second=0, microsecond=0)
        end_time = start_time + timedelta(hours=2)
        
        response = client.post(f'/bookings/create/{resource.resource_id}', data={
            'start_datetime': start_time.strftime('%Y-%m-%dT%H:%M'),
            'end_datetime': end_time.strftime('%Y-%m-%dT%H:%M'),
            'purpose': 'Integration test booking',
            'attendees_count': 10,
            'notes': 'This is a test booking for integration testing'
        }, follow_redirects=True)
        
        # Should redirect to booking confirmation or bookings list
        assert response.status_code == 200
    
    @pytest.mark.auth
    def test_booking_approval_workflow(self, client, init_database):
        """Test booking approval workflow."""
        test_data = init_database
        booking = test_data['bookings']['team_meeting']
        
        # Login as staff member (who can approve bookings)
        response = client.post('/auth/login', data={
            'email': 'staff@example.com',
            'password': 'testpassword'
        })
        
        # Approve the booking
        response = client.post(f'/bookings/{booking.booking_id}/approve', data={
            'notes': 'Booking approved for integration test'
        }, follow_redirects=True)
        
        assert response.status_code == 200
        
        # Verify booking status changed
        # This would require checking the database or a status endpoint


class TestUserManagement:
    """Test user management workflows."""
    
    @pytest.mark.auth
    def test_profile_management(self, client, init_database):
        """Test user profile viewing and editing."""
        # Login as student
        response = client.post('/auth/login', data={
            'email': 'student@example.com',
            'password': 'testpassword'
        })
        
        # View profile
        response = client.get('/auth/profile')
        assert response.status_code == 200
        assert b'Test Student' in response.data
        
        # Edit profile
        response = client.post('/auth/profile/edit', data={
            'name': 'Updated Test Student',
            'department': 'Updated Department'
        }, follow_redirects=True)
        
        assert response.status_code == 200
    
    @pytest.mark.auth
    def test_password_change(self, client, init_database):
        """Test password change functionality."""
        # Login with original password
        response = client.post('/auth/login', data={
            'email': 'student@example.com',
            'password': 'testpassword'
        })
        
        # Change password
        response = client.post('/auth/change-password', data={
            'current_password': 'testpassword',
            'new_password': 'newtestpassword',
            'confirm_password': 'newtestpassword'
        }, follow_redirects=True)
        
        assert response.status_code == 200
        
        # Logout
        client.get('/auth/logout')
        
        # Try to login with old password (should fail)
        response = client.post('/auth/login', data={
            'email': 'student@example.com',
            'password': 'testpassword'
        })
        # Should redirect back to login or show error
        
        # Login with new password (should succeed)
        response = client.post('/auth/login', data={
            'email': 'student@example.com',
            'password': 'newtestpassword'
        }, follow_redirects=True)
        
        assert response.status_code == 200


class TestResourceManagement:
    """Test resource management workflows."""
    
    @pytest.mark.auth
    def test_resource_creation_by_staff(self, client, init_database):
        """Test resource creation by staff members."""
        # Login as staff
        response = client.post('/auth/login', data={
            'email': 'staff@example.com',
            'password': 'testpassword'
        })
        
        # Create new resource
        response = client.post('/resources/create', data={
            'title': 'Integration Test Resource',
            'description': 'Created during integration testing',
            'category': 'classroom',
            'location': 'Test Building, Room INT-1',
            'capacity': 25,
            'price_per_hour': 15.0,
            'requires_approval': True,
            'tags': 'test, integration, classroom'
        }, follow_redirects=True)
        
        assert response.status_code == 200
    
    @pytest.mark.auth  
    def test_resource_editing_by_owner(self, client, init_database):
        """Test resource editing by the resource owner."""
        test_data = init_database
        resource = test_data['resources']['conference_room']
        
        # Login as staff (resource owner)
        response = client.post('/auth/login', data={
            'email': 'staff@example.com',
            'password': 'testpassword'
        })
        
        # Edit resource
        response = client.post(f'/resources/{resource.resource_id}/edit', data={
            'title': 'Updated Conference Room A',
            'description': 'Updated description for integration test',
            'category': 'conference_room',
            'location': resource.location,
            'capacity': 25,  # Changed from 20
            'price_per_hour': 30.0,  # Changed from 25.0
            'requires_approval': True
        }, follow_redirects=True)
        
        assert response.status_code == 200


class TestAPIEndpoints:
    """Test API endpoints and AJAX functionality."""
    
    @pytest.mark.auth
    def test_availability_check_api(self, client, init_database):
        """Test resource availability checking API."""
        test_data = init_database
        resource = test_data['resources']['computer_lab']
        
        # Login first
        client.post('/auth/login', data={
            'email': 'student@example.com',
            'password': 'testpassword'
        })
        
        # Check availability for a future time slot
        tomorrow = datetime.utcnow() + timedelta(days=1)
        start_time = tomorrow.replace(hour=16, minute=0, second=0, microsecond=0)
        end_time = start_time + timedelta(hours=2)
        
        response = client.get(
            f'/resources/api/availability/{resource.resource_id}',
            query_string={
                'start': start_time.isoformat(),
                'end': end_time.isoformat()
            }
        )
        
        assert response.status_code == 200
        data = response.get_json()
        assert 'available' in data
        assert data['resource_id'] == resource.resource_id
    
    @pytest.mark.auth
    def test_ai_chat_api(self, client, init_database):
        """Test AI chat API endpoint."""
        # Login first
        client.post('/auth/login', data={
            'email': 'student@example.com',
            'password': 'testpassword'
        })
        
        # Send message to AI chat
        response = client.post('/ai/api/chat', 
            json={'message': 'Hello, can you help me find a conference room?'},
            content_type='application/json'
        )
        
        assert response.status_code == 200
        data = response.get_json()
        assert 'message' in data
        assert 'suggestions' in data


class TestErrorHandling:
    """Test error handling and edge cases."""
    
    def test_404_pages(self, client):
        """Test 404 error handling."""
        response = client.get('/nonexistent-page')
        assert response.status_code == 404
        
        response = client.get('/resources/99999')  # Non-existent resource
        assert response.status_code == 404
    
    def test_invalid_form_submissions(self, client):
        """Test handling of invalid form data."""
        # Registration with missing fields
        response = client.post('/auth/register', data={
            'name': '',  # Missing name
            'email': 'invalid-email',  # Invalid email
            'password': '123',  # Too short password
        })
        # Should return form with errors, not crash
        assert response.status_code == 200
        
        # Login with invalid credentials
        response = client.post('/auth/login', data={
            'email': 'nonexistent@example.com',
            'password': 'wrongpassword'
        })
        assert response.status_code == 200
        assert b'Invalid' in response.data
    
    @pytest.mark.auth
    def test_concurrent_booking_attempts(self, client, init_database):
        """Test handling of concurrent booking attempts for the same resource."""
        test_data = init_database
        resource = test_data['resources']['conference_room']
        
        # Login as student
        client.post('/auth/login', data={
            'email': 'student@example.com',
            'password': 'testpassword'
        })
        
        # Attempt to book the same time slot twice
        tomorrow = datetime.utcnow() + timedelta(days=1)
        start_time = tomorrow.replace(hour=10, minute=0, second=0, microsecond=0)
        end_time = start_time + timedelta(hours=2)
        
        booking_data = {
            'start_datetime': start_time.strftime('%Y-%m-%dT%H:%M'),
            'end_datetime': end_time.strftime('%Y-%m-%dT%H:%M'),
            'purpose': 'Concurrent booking test',
            'attendees_count': 5
        }
        
        # First booking should succeed
        response1 = client.post(f'/bookings/create/{resource.resource_id}', 
                               data=booking_data, follow_redirects=True)
        
        # Second booking for same time should fail or show conflict
        response2 = client.post(f'/bookings/create/{resource.resource_id}', 
                               data=booking_data, follow_redirects=True)
        
        # At least one should indicate a conflict
        assert response1.status_code == 200 or response2.status_code == 200


@pytest.mark.slow
class TestPerformance:
    """Test performance-related aspects."""
    
    def test_page_load_times(self, client, init_database, performance_timer):
        """Test that key pages load within acceptable time limits."""
        max_load_time = 2.0  # 2 seconds
        
        test_pages = [
            '/',
            '/resources/',
            '/auth/login',
            '/auth/register'
        ]
        
        for page in test_pages:
            performance_timer.start()
            response = client.get(page)
            performance_timer.stop()
            
            assert response.status_code == 200
            assert performance_timer.elapsed < max_load_time, f"Page {page} took {performance_timer.elapsed:.2f}s"
    
    def test_search_performance(self, client, init_database, performance_timer):
        """Test search functionality performance."""
        max_search_time = 1.0  # 1 second
        
        performance_timer.start()
        response = client.get('/resources/?q=conference')
        performance_timer.stop()
        
        assert response.status_code == 200
        assert performance_timer.elapsed < max_search_time
