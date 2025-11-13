"""
Forms module for Campus Resource Hub

This module contains all form definitions used throughout the application.
Includes forms for user authentication, resource management, booking creation,
and reviews.

Author: AiDD 2025
Date: October 28, 2025
"""

from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField, BooleanField, TextAreaField, SelectField, IntegerField, HiddenField, DateTimeField, EmailField, FloatField
from wtforms.validators import DataRequired, Email, Length, EqualTo, Optional, ValidationError, NumberRange, URL
from wtforms.widgets import DateTimeLocalInput
from datetime import datetime
from datetime import datetime
from models.user import User
from models.resource import ResourceCategory, ResourceStatus
from models.user import UserRole


class DateTimeLocalField(DateTimeField):
    """
    Custom DateTimeField that works with HTML5 datetime-local input.
    Handles the datetime-local format (YYYY-MM-DDTHH:MM) properly.
    """
    widget = DateTimeLocalInput()
    
    def process_formdata(self, valuelist):
        if valuelist:
            date_str = valuelist[0]
            if date_str:
                try:
                    # Parse the datetime-local format: 2025-11-05T14:30
                    self.data = datetime.strptime(date_str, '%Y-%m-%dT%H:%M')
                except ValueError:
                    # Fallback to standard datetime parsing
                    try:
                        self.data = datetime.fromisoformat(date_str)
                    except ValueError:
                        self.data = None
                        raise ValueError(f'Invalid datetime format: {date_str}')
            else:
                self.data = None


class LoginForm(FlaskForm):
    """Form for user login."""
    
    email = EmailField(
        'Email',
        validators=[DataRequired(), Email()],
        render_kw={'placeholder': 'Enter your email address'}
    )
    password = PasswordField(
        'Password',
        validators=[DataRequired()],
        render_kw={'placeholder': 'Enter your password'}
    )
    remember_me = BooleanField('Remember Me')
    submit = SubmitField('Sign In')


class RegistrationForm(FlaskForm):
    """Form for user registration."""
    
    name = StringField(
        'Full Name',
        validators=[DataRequired(), Length(min=2, max=100)],
        render_kw={'placeholder': 'Enter your full name'}
    )
    email = EmailField(
        'Email',
        validators=[DataRequired(), Email()],
        render_kw={'placeholder': 'Enter your email address'}
    )
    password = PasswordField(
        'Password',
        validators=[DataRequired(), Length(min=6)],
        render_kw={'placeholder': 'Create a password (min 6 characters)'}
    )
    password2 = PasswordField(
        'Confirm Password',
        validators=[DataRequired(), EqualTo('password', message='Passwords must match')],
        render_kw={'placeholder': 'Confirm your password'}
    )
    department = StringField(
        'Department',
        validators=[Optional(), Length(max=100)],
        render_kw={'placeholder': 'Enter your department (optional)'}
    )
    student_id = StringField(
        'Student/Staff ID',
        validators=[Optional(), Length(max=20)],
        render_kw={'placeholder': 'Enter your ID (optional)'}
    )
    role = SelectField(
        'Role',
        choices=[(role.value, role.value.title()) for role in UserRole],
        validators=[DataRequired()],
        default=UserRole.STUDENT.value
    )
    student_class = SelectField(
        'Class',
        choices=[('', 'Select Class'), ('A', 'Class A'), ('B', 'Class B'), ('C', 'Class C'), ('D', 'Class D')],
        validators=[Optional()]
    )
    submit = SubmitField('Register')
    
    def validate_email(self, email):
        """Check if email is already registered."""
        from data_access.user_data_access import UserDataAccess
        user_da = UserDataAccess()
        user = user_da.find_by_email(email.data.lower())
        if user:
            raise ValidationError('Email already registered. Please use a different email.')


class ProfileEditForm(FlaskForm):
    """Form for editing user profile."""
    
    name = StringField(
        'Full Name',
        validators=[DataRequired(), Length(min=2, max=100)]
    )
    department = StringField(
        'Department',
        validators=[Optional(), Length(max=100)]
    )
    student_id = StringField(
        'Student/Staff ID',
        validators=[Optional(), Length(max=20)]
    )
    bio = TextAreaField(
        'Bio',
        validators=[Optional(), Length(max=500)],
        render_kw={'rows': 4, 'placeholder': 'Tell us about yourself...'}
    )
    submit = SubmitField('Update Profile')


class ChangePasswordForm(FlaskForm):
    """Form for changing password."""
    
    current_password = PasswordField(
        'Current Password',
        validators=[DataRequired()],
        render_kw={'placeholder': 'Enter your current password'}
    )
    new_password = PasswordField(
        'New Password',
        validators=[DataRequired(), Length(min=6)],
        render_kw={'placeholder': 'Enter new password (min 6 characters)'}
    )
    new_password2 = PasswordField(
        'Confirm New Password',
        validators=[DataRequired(), EqualTo('new_password', message='Passwords must match')],
        render_kw={'placeholder': 'Confirm your new password'}
    )
    submit = SubmitField('Change Password')


class ForgotPasswordForm(FlaskForm):
    """Form for requesting password reset."""
    
    email = EmailField(
        'Email',
        validators=[DataRequired(), Email()],
        render_kw={'placeholder': 'Enter your registered email address'}
    )
    submit = SubmitField('Send Reset Link')


class ResetPasswordForm(FlaskForm):
    """Form for resetting password."""
    
    password = PasswordField(
        'New Password',
        validators=[DataRequired(), Length(min=6)],
        render_kw={'placeholder': 'Enter new password (min 6 characters)'}
    )
    password2 = PasswordField(
        'Confirm Password',
        validators=[DataRequired(), EqualTo('password', message='Passwords must match')],
        render_kw={'placeholder': 'Confirm your new password'}
    )
    submit = SubmitField('Reset Password')


class ResourceForm(FlaskForm):
    """Form for creating and editing resources."""
    
    name = StringField(
        'Resource Name',
        validators=[DataRequired(), Length(min=2, max=200)],
        render_kw={'placeholder': 'Enter resource name'}
    )
    description = TextAreaField(
        'Description',
        validators=[DataRequired(), Length(min=10, max=1000)],
        render_kw={'rows': 4, 'placeholder': 'Describe the resource...'}
    )
    type = SelectField(
        'Resource Type',
        choices=[(t.value, t.value.replace('_', ' ').title()) for t in ResourceCategory],
        validators=[DataRequired()]
    )
    location = StringField(
        'Location',
        validators=[DataRequired(), Length(max=200)],
        render_kw={'placeholder': 'Enter location (e.g., Building A, Room 101)'}
    )
    capacity = IntegerField(
        'Capacity',
        validators=[DataRequired(), NumberRange(min=1, max=1000)],
        render_kw={'placeholder': 'Maximum number of users'}
    )
    hourly_rate = FloatField(
        'Hourly Rate ($)',
        validators=[Optional(), NumberRange(min=0)],
        render_kw={'placeholder': 'Cost per hour (optional)'}
    )
    availability_hours = StringField(
        'Availability Hours',
        validators=[Optional(), Length(max=100)],
        render_kw={'placeholder': 'e.g., Mon-Fri 9AM-5PM'}
    )
    status = SelectField(
        'Status',
        choices=[(s.name, s.name.replace('_', ' ').title()) for s in ResourceStatus],
        validators=[Optional()],
        default='PUBLISHED'
    )
    submit = SubmitField('Save Resource')


class ResourceSearchForm(FlaskForm):
    """Form for searching resources."""
    
    query = StringField(
        'Search',
        validators=[Optional()],
        render_kw={'placeholder': 'Search resources...'}
    )
    type = SelectField(
        'Type',
        choices=[('', 'All Types')] + [(t.value, t.value.replace('_', ' ').title()) for t in ResourceCategory],
        validators=[Optional()]
    )
    location = StringField(
        'Location',
        validators=[Optional()],
        render_kw={'placeholder': 'Filter by location'}
    )
    min_capacity = IntegerField(
        'Minimum Capacity',
        validators=[Optional(), NumberRange(min=1)]
    )
    submit = SubmitField('Search')


class BookingForm(FlaskForm):
    """Form for creating bookings."""
    
    resource_id = HiddenField('Resource ID', validators=[DataRequired()])
    start_time = DateTimeLocalField(
        'Start Time',
        validators=[DataRequired()],
        render_kw={'class': 'form-control', 'min': datetime.now().strftime('%Y-%m-%dT%H:%M')}
    )
    end_time = DateTimeLocalField(
        'End Time',
        validators=[DataRequired()],
        render_kw={'class': 'form-control'}
    )
    purpose = TextAreaField(
        'Purpose/Notes',
        validators=[DataRequired(), Length(min=5, max=500)],
        render_kw={'rows': 3, 'placeholder': 'Describe the purpose of this booking...'}
    )
    attendees = IntegerField(
        'Number of Attendees',
        validators=[DataRequired(), NumberRange(min=1)],
        render_kw={'placeholder': 'How many people will attend?'}
    )
    submit = SubmitField('Request Booking')
    
    def validate_start_time(self, start_time):
        """Ensure start time is in the future."""
        if start_time.data <= datetime.now():
            raise ValidationError('Booking must be scheduled for the future.')
    
    def validate_end_time(self, end_time):
        """Ensure end time is after start time."""
        if end_time.data <= self.start_time.data:
            raise ValidationError('End time must be after start time.')


class ScheduleClassForm(FlaskForm):
    """Form specifically for staff to schedule classes."""
    class_name = SelectField(
        'Class',
        choices=[('A','Class A'),('B','Class B'),('C','Class C'),('D','Class D')],
        validators=[DataRequired()]
    )
    resource_id = SelectField('Resource', choices=[], coerce=int, validators=[DataRequired()])
    start_time = DateTimeLocalField('Start Time', validators=[DataRequired()], render_kw={'min': datetime.now().strftime('%Y-%m-%dT%H:%M')})
    end_time = DateTimeLocalField('End Time', validators=[DataRequired()])
    recurrence = SelectField('Recurrence', choices=[('none','None'),('daily','Daily'),('weekly','Weekly'),('monthly','Monthly')], default='none')
    recurrence_end_date = DateTimeLocalField('Recurrence Ends On', validators=[Optional()])
    recurrence_count = IntegerField('Occurrences', validators=[Optional(), NumberRange(min=1)])
    notes = TextAreaField('Notes', validators=[Optional(), Length(max=500)])
    submit = SubmitField('Schedule Class')

    def validate_end_time(self, end_time):
        if end_time.data <= self.start_time.data:
            raise ValidationError('End time must be after start time.')
        # duration constraints (min 30 minutes, max 4 hours)
        duration = (end_time.data - self.start_time.data).total_seconds() / 60
        if duration < 30:
            raise ValidationError('Class must be at least 30 minutes long.')
        if duration > 240:
            raise ValidationError('Class cannot be longer than 4 hours.')

    def validate(self, extra_validators=None):
        rv = super().validate(extra_validators=extra_validators)
        if not rv:
            return False
        if self.recurrence.data != 'none' and not (self.recurrence_end_date.data or self.recurrence_count.data):
            self.recurrence_end_date.errors.append('Recurrence requires an end date or number of occurrences.')
            return False
        return True


class ReviewForm(FlaskForm):
    """Form for submitting reviews."""
    
    rating = SelectField(
        'Rating',
        choices=[
            ('5', '★★★★★ - Excellent'),
            ('4', '★★★★☆ - Very Good'),
            ('3', '★★★☆☆ - Good'),
            ('2', '★★☆☆☆ - Fair'),
            ('1', '★☆☆☆☆ - Poor')
        ],
        validators=[DataRequired()]
    )
    comment = TextAreaField(
        'Review Comment',
        validators=[DataRequired(), Length(min=10, max=500)],
        render_kw={'rows': 4, 'placeholder': 'Share your experience with this resource...'}
    )
    submit = SubmitField('Submit Review')


class MessageForm(FlaskForm):
    """Form for sending messages."""
    # Allow either selecting recipient by id (hidden) or entering an email
    recipient_id = HiddenField('Recipient ID')
    receiver_email = EmailField(
        'Recipient Email',
        validators=[Optional(), Email()],
        render_kw={'placeholder': 'Recipient email address'}
    )
    subject = StringField(
        'Subject',
        validators=[DataRequired(), Length(min=3, max=200)],
        render_kw={'placeholder': 'Enter message subject'}
    )
    content = TextAreaField(
        'Message',
        validators=[DataRequired(), Length(min=5, max=2000)],
        render_kw={'rows': 6, 'placeholder': 'Type your message here...'}
    )
    submit = SubmitField('Send Message')


class AdminUserForm(FlaskForm):
    """Form for admin user management."""
    
    role = SelectField(
        'User Role',
        choices=[(role.value, role.value.replace('_', ' ').title()) for role in UserRole],
        validators=[DataRequired()]
    )
    is_active = BooleanField('Account Active')
    submit = SubmitField('Update User')


class ContactForm(FlaskForm):
    """Form for contact/support requests."""
    
    name = StringField(
        'Name',
        validators=[DataRequired(), Length(min=2, max=100)],
        render_kw={'placeholder': 'Your full name'}
    )
    email = EmailField(
        'Email',
        validators=[DataRequired(), Email()],
        render_kw={'placeholder': 'Your email address'}
    )
    subject = StringField(
        'Subject',
        validators=[DataRequired(), Length(min=3, max=200)],
        render_kw={'placeholder': 'What is this regarding?'}
    )
    message = TextAreaField(
        'Message',
        validators=[DataRequired(), Length(min=10, max=2000)],
        render_kw={'rows': 6, 'placeholder': 'Describe your issue or question...'}
    )
    submit = SubmitField('Send Message')
