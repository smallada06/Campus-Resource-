"""
AI Controller for Campus Resource Hub

This module handles AI assistant functionality, providing intelligent responses
and resource recommendations to users.

Author: AiDD 2025
Date: November 5, 2025
"""

from flask import Blueprint, request, jsonify, render_template
from flask_login import login_required, current_user
import json
import re
from datetime import datetime, timedelta
from data_access.resource_data_access import ResourceDataAccess
from data_access.booking_data_access import BookingDataAccess
from models.resource import ResourceCategory

# Create blueprint
ai_bp = Blueprint('ai', __name__)

@ai_bp.route('/concierge')
@login_required
def concierge():
    """AI Assistant chat interface."""
    return render_template('ai/concierge.html')

@ai_bp.route('/api/chat', methods=['POST'])
@login_required
def chat():
    """Handle AI chat messages and provide intelligent responses."""
    data = request.get_json()
    message = data.get('message', '').strip().lower()
    
    if not message:
        return jsonify({
            'message': 'Please type a message to get started. I can help you find resources, check availability, or answer questions about the Campus Resource Hub!',
            'type': 'error'
        })
    
    try:
        response = generate_ai_response(message)
        return jsonify(response)
    except Exception as e:
        return jsonify({
            'message': 'I apologize, but I encountered an error while processing your request. Please try again or contact support if the issue persists.',
            'type': 'error'
        })

def generate_ai_response(message):
    """Generate intelligent AI responses based on user input."""
    message = message.lower().strip()
    
    # Initialize data access objects
    resource_da = ResourceDataAccess()
    booking_da = BookingDataAccess()
    
    # Greeting patterns
    greeting_patterns = ['hello', 'hi', 'hey', 'good morning', 'good afternoon', 'good evening', 'start', 'help']
    if any(pattern in message for pattern in greeting_patterns):
        return {
            'message': f"Hello {current_user.first_name}! 👋 I'm your Campus Resource Hub AI Assistant. I can help you with:\n\n"
                      "🔍 **Finding Resources**: Search for classrooms, labs, equipment, and more\n"
                      "📅 **Checking Availability**: See when resources are free\n"
                      "📚 **Booking Help**: Guide you through the booking process\n"
                      "💡 **Recommendations**: Suggest resources based on your needs\n"
                      "❓ **General Questions**: Answer questions about policies and procedures\n\n"
                      "What would you like to help with today?",
            'type': 'greeting',
            'suggestions': [
                'Show me available classrooms',
                'I need a projector for tomorrow',
                'How do I book a conference room?',
                'What equipment is available?'
            ]
        }
    
    # Search patterns for specific resources
    classroom_patterns = ['classroom', 'class room', 'lecture hall', 'lecture room', 'teaching space', 'study room', 'study rooms', 'quiet room', 'group study']
    equipment_patterns = ['projector', 'laptop', 'computer', 'camera', 'microphone', 'speaker', 'equipment']
    lab_patterns = ['lab', 'laboratory', 'computer lab', 'science lab']
    conference_patterns = ['conference room', 'meeting room', 'conference', 'meeting space']
    
    # Resource search logic
    if any(pattern in message for pattern in classroom_patterns):
        return search_resources_response(ResourceCategory.CLASSROOM, 'classrooms', message, resource_da)
    elif any(pattern in message for pattern in equipment_patterns):
        return search_resources_response(ResourceCategory.EQUIPMENT, 'equipment', message, resource_da)
    elif any(pattern in message for pattern in lab_patterns):
        return search_resources_response(ResourceCategory.LABORATORY, 'laboratories', message, resource_da)
    elif any(pattern in message for pattern in conference_patterns):
        return search_resources_response(ResourceCategory.CONFERENCE_ROOM, 'conference rooms', message, resource_da)
    
    # Booking-related queries
    booking_patterns = ['book', 'reserve', 'schedule', 'appointment', 'booking']
    if any(pattern in message for pattern in booking_patterns):
        return {
            'message': "📅 **Booking Resources Made Easy!**\n\n"
                      "Here's how to book a resource:\n\n"
                      "1. **Browse Resources**: Go to the Resources page to see all available options\n"
                      "2. **Check Details**: Click 'View Details' to see capacity, features, and pricing\n"
                      "3. **Check Availability**: Use the availability checker to find free time slots\n"
                      "4. **Make Your Booking**: Click 'Book Resource' and fill out the form\n"
                      "5. **Wait for Approval**: Most bookings require approval (you'll get notified)\n\n"
                      "💡 **Pro Tips**:\n"
                      "• Book at least 24 hours in advance\n"
                      "• Provide detailed purpose information\n"
                      "• Check our terms and conditions\n"
                      "• Cancel at least 2 hours before if plans change",
            'type': 'helpful_guide',
            'action': 'booking_guide',
            'suggestions': [
                'Show me available resources',
                'Check my current bookings',
                'What are the booking policies?'
            ]
        }
    
    # Availability queries
    availability_patterns = ['available', 'free', 'open', 'when', 'time', 'schedule']
    if any(pattern in message for pattern in availability_patterns):
        return {
            'message': "⏰ **Checking Resource Availability**\n\n"
                      "To check if a resource is available:\n\n"
                      "1. **Go to Resource Details**: Find the resource you're interested in\n"
                      "2. **Use Availability Checker**: Click 'Check Availability' button\n"
                      "3. **Select Your Date**: Choose the date you need\n"
                      "4. **View Time Slots**: See all available time slots for that day\n\n"
                      "📊 **Current Quick Stats**:\n"
                      f"• You have {len(booking_da.get_user_bookings(current_user.user_id))} active bookings\n"
                      f"• Total resources available: {len(resource_da.get_all_resources())}\n"
                      f"• Most resources are available 8 AM - 6 PM weekdays\n\n"
                      "Need help finding something specific?",
            'type': 'availability_info',
            'suggestions': [
                'Show me my bookings',
                'Find available classrooms for tomorrow',
                'I need equipment for next week'
            ]
        }
    
    # Policy and general information
    policy_patterns = ['policy', 'rule', 'term', 'condition', 'cancel', 'refund', 'cost', 'price']
    if any(pattern in message for pattern in policy_patterns):
        return {
            'message': "📋 **Campus Resource Hub Policies**\n\n"
                      "**Key Policies You Should Know**:\n\n"
                      "🕐 **Booking Window**: 24 hours advance booking required\n"
                      "⏰ **Cancellation**: Cancel at least 2 hours before your booking\n"
                      "💰 **Costs**: Many resources are free; some have hourly rates\n"
                      "👥 **Approval**: Most bookings require approval from resource managers\n"
                      "📝 **Purpose**: You must provide a valid reason for your booking\n"
                      "🚫 **No-Shows**: Repeated no-shows may restrict your booking privileges\n"
                      "🔧 **Damage**: You're responsible for any damage to resources\n\n"
                      "📄 **For complete details**, check our Terms and Conditions page\n\n"
                      "Have specific questions about policies?",
            'type': 'policy_info',
            'suggestions': [
                'View full terms and conditions',
                'How much does booking cost?',
                'What if I need to cancel?'
            ]
        }
    
    # Personal account queries
    account_patterns = ['my booking', 'my reservation', 'account', 'history', 'dashboard']
    if any(pattern in message for pattern in account_patterns):
        user_bookings = booking_da.get_user_bookings(current_user.user_id)
        active_bookings = [b for b in user_bookings if b.end_datetime > datetime.now()]
        past_bookings = [b for b in user_bookings if b.end_datetime <= datetime.now()]
        
        # Map any faculty-like roles to 'Staff' to match current UserRole enum
        account_status = 'Student' if getattr(current_user, 'role', None) and getattr(current_user, 'role').value == 'student' else 'Staff' if getattr(current_user, 'role', None) else 'User'

        return {
            'message': f"👤 **Your Account Summary**\n\n"
                      f"**Active Bookings**: {len(active_bookings)} upcoming\n"
                      f"**Booking History**: {len(past_bookings)} completed\n"
                      f"**Account Status**: {account_status}\n"
                      f"**Member Since**: {current_user.created_at.strftime('%B %Y')}\n\n"
                      "📱 **Quick Actions**:\n"
                      "• View your bookings on the 'My Bookings' page\n"
                      "• Check your booking history and status\n"
                      "• Download booking confirmations\n"
                      "• Cancel or modify upcoming bookings\n\n"
                      "What would you like to do with your account?",
            'type': 'account_info',
            'suggestions': [
                'Show my active bookings',
                'View booking history',
                'Cancel a booking'
            ]
        }
    
    # Help with specific problems
    problem_patterns = ['problem', 'issue', 'error', 'not work', 'broken', 'bug']
    if any(pattern in message for pattern in problem_patterns):
        return {
            'message': "🛠️ **Troubleshooting Help**\n\n"
                      "I'm here to help resolve any issues! Common solutions:\n\n"
                      "**Booking Problems**:\n"
                      "• Make sure you're logged in\n"
                      "• Check if the resource requires approval\n"
                      "• Verify your booking is at least 24 hours in advance\n\n"
                      "**Website Issues**:\n"
                      "• Try refreshing the page\n"
                      "• Clear your browser cache\n"
                      "• Check your internet connection\n\n"
                      "**Resource Access**:\n"
                      "• Confirm your booking was approved\n"
                      "• Check if you have the right permissions\n"
                      "• Contact facility management for physical access\n\n"
                      "📞 **Still need help?** Contact support at resourcehub@university.edu\n\n"
                      "What specific issue are you experiencing?",
            'type': 'troubleshooting',
            'suggestions': [
                'I can\'t make a booking',
                'My booking was rejected',
                'I can\'t access a resource'
            ]
        }
    
    # Default intelligent response
    return {
        'message': f"🤔 I understand you're asking about: \"{message}\"\n\n"
                  "I'm designed to help with campus resource management! Here are some things I can assist with:\n\n"
                  "🔍 **Resource Search**: \"Find me a classroom\" or \"Show available equipment\"\n"
                  "📅 **Booking Help**: \"How do I book a room?\" or \"Check my bookings\"\n"
                  "⏰ **Availability**: \"When is Room 101 free?\" or \"Check availability\"\n"
                  "📋 **Policies**: \"What are the booking rules?\" or \"Cancellation policy\"\n"
                  "👤 **Account**: \"My bookings\" or \"Account status\"\n\n"
                  "Try rephrasing your question, or choose from the suggestions below!",
        'type': 'clarification',
        'suggestions': [
            'Show me available resources',
            'How do I make a booking?',
            'Check resource availability',
            'View my account information'
        ]
    }

def search_resources_response(category, category_name, message, resource_da):
    """Generate response for resource search queries."""
    try:
        resources = resource_da.get_resources_by_category(category, limit=5)
        
        if not resources:
            return {
                'message': f"😔 **No {category_name} currently available**\n\n"
                          f"Unfortunately, I couldn't find any {category_name} in our system right now. This could be because:\n\n"
                          "• All resources are currently booked\n"
                          "• Resources are under maintenance\n"
                          "• New resources haven't been added yet\n\n"
                          "💡 **What you can do**:\n"
                          "• Check back later for newly available resources\n"
                          "• Browse other resource categories\n"
                          "• Contact facility management for more options\n\n"
                          "Would you like me to help you find alternative resources?",
                'type': 'no_results',
                'suggestions': [
                    'Show all resource categories',
                    'Contact facility management',
                    'Check my existing bookings'
                ]
            }
        
        # Extract specific requirements from message
        capacity_match = re.search(r'(\d+)\s*(people|person|student)', message)
        time_match = re.search(r'(tomorrow|today|next week|morning|afternoon|evening)', message)
        
        response_message = f"🎯 **Found {len(resources)} {category_name} for you!**\n\n"
        
        for i, resource in enumerate(resources, 1):
            # Calculate a simple availability estimate
            availability_status = "📅 Available" if resource.is_available() else "⏰ Check availability"
            cost_info = f"💰 ${resource.price_per_hour:.2f}/hour" if resource.price_per_hour and resource.price_per_hour > 0 else "🆓 Free to use"
            
            response_message += f"**{i}. {resource.title}**\n"
            response_message += f"📍 Location: {resource.location}\n"
            response_message += f"👥 Capacity: {resource.capacity} people\n"
            response_message += f"{cost_info}\n"
            response_message += f"Status: {availability_status}\n\n"
        
        # Add contextual advice based on user's query
        if capacity_match:
            requested_capacity = int(capacity_match.group(1))
            suitable_resources = [r for r in resources if r.capacity >= requested_capacity]
            if suitable_resources:
                response_message += f"✅ **Good news!** {len(suitable_resources)} of these can accommodate {requested_capacity} people.\n\n"
            else:
                response_message += f"⚠️ **Note**: You requested space for {requested_capacity} people. Consider the capacity when making your choice.\n\n"
        
        if time_match:
            time_preference = time_match.group(1)
            response_message += f"🕐 **For {time_preference}**: Use the 'Check Availability' feature to see exact time slots.\n\n"
        
        response_message += "**Next Steps**:\n"
        response_message += "1. Click on a resource name to view full details\n"
        response_message += "2. Use 'Check Availability' to see free time slots\n"
        response_message += "3. Click 'Book Resource' when you're ready\n\n"
        response_message += "Need help with something specific about these resources?"
        
        return {
            'message': response_message,
            'type': 'resource_search',
            'action': 'search_resources',
            'resource_type': category.value,
            'resources': [
                {
                    'id': r.resource_id,
                    'name': r.title,
                    'location': r.location,
                    'capacity': r.capacity,
                    'hourly_rate': r.price_per_hour or 0.0
                } for r in resources
            ],
            'suggestions': [
                f'Check availability for {resources[0].title}',
                f'Book {resources[0].title}',
                'Show me more options',
                'How do I make a booking?'
            ]
        }
    except Exception as e:
        return {
            'message': f"I encountered an issue while searching for {category_name}. Please try again or browse resources manually on the Resources page.",
            'type': 'error'
        }
