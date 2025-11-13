"""
User model for the Campus Resource Hub application.

This module defines the User model representing students, staff, and administrators
in the campus resource management system.

Author: AiDD 2025
Date: October 28, 2025
"""

from enum import Enum
from datetime import datetime
from flask_login import UserMixin
from database import db
from models import BaseModel
from utils.security import hash_password, verify_password


class UserRole(Enum):
    """Enumeration for user roles in the system."""
    STUDENT = 'student'
    STAFF = 'staff'
    ADMIN = 'admin'


class User(BaseModel, UserMixin):
    """
    User model representing system users with authentication and authorization.
    
    Attributes:
        user_id (int): Primary key
        name (str): Full name of the user
        email (str): Email address (unique)
        password_hash (str): Hashed password
        role (UserRole): User role (student, staff, admin)
        department (str): Department or organization
        is_active (bool): Whether the user account is active
        last_login (datetime): Timestamp of last login
    """
    
    __tablename__ = 'users'
    
    user_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.Enum(UserRole), nullable=False, default=UserRole.STUDENT)
    department = db.Column(db.String(100), nullable=True)
    student_id = db.Column(db.String(50), nullable=True)
    student_class = db.Column(db.String(10), nullable=True)
    bio = db.Column(db.Text, nullable=True)
    is_active = db.Column(db.Boolean, nullable=False, default=True)
    last_login = db.Column(db.DateTime, nullable=True)
    
    # Relationships
    owned_resources = db.relationship('Resource', backref='owner', lazy='dynamic')
    # Specify foreign_keys to disambiguate between requester and approver FKs on Booking
    bookings = db.relationship('Booking', backref='requester', lazy='dynamic', foreign_keys='Booking.requester_id')
    # Message relationships temporarily disabled to fix startup issues
    # sent_messages = db.relationship('Message', 
    #                                primaryjoin='User.user_id == Message.sender_id',
    #                                backref='sender', lazy='dynamic')
    # received_messages = db.relationship('Message', 
    #                                    primaryjoin='User.user_id == Message.receiver_id',
    #                                    backref='receiver', lazy='dynamic')
    # reviews: reviewer_id uniquely identifies reviewer on Review, no ambiguity
    reviews = db.relationship('Review', backref='reviewer', lazy='dynamic', foreign_keys='Review.reviewer_id')
    
    def __init__(self, name, email, password, role=UserRole.STUDENT, department=None, student_id=None, student_class=None, bio=None):
        """
        Initialize a new User instance.
        
        Args:
            name (str): Full name of the user
            email (str): Email address
            password (str): Plain text password (will be hashed)
            role (UserRole): User role
            department (str): Department or organization
            student_id (str): Optional student/staff ID
            student_class (str): Optional student class (A/B/C/D)
            bio (str): Optional user bio
        """
        self.name = name
        self.email = email.lower()  # Store emails in lowercase
        self.set_password(password)
        self.role = role
        self.department = department
        self.student_id = student_id
        self.student_class = student_class
        self.bio = bio
        self.is_active = True  # Set default active status
        self.created_at = datetime.now()
    
    def set_password(self, password):
        """
        Set the user's password (hashed).
        
        Args:
            password (str): Plain text password
        """
        self.password_hash = hash_password(password)
    
    def check_password(self, password):
        """
        Check if the provided password matches the user's password.
        
        Args:
            password (str): Plain text password to check
            
        Returns:
            bool: True if password matches, False otherwise
        """
        return verify_password(password, self.password_hash)
    
    def get_id(self):
        """
        Return the user ID as a string (required by Flask-Login).
        
        Returns:
            str: User ID as string
        """
        return str(self.user_id)
    
    def is_admin(self):
        """
        Check if the user has admin privileges.
        
        Returns:
            bool: True if user is admin
        """
        return self.role == UserRole.ADMIN
    
    def is_staff(self):
        """
        Check if the user is staff or admin.
        
        Returns:
            bool: True if user is staff or admin
        """
        return self.role in [UserRole.STAFF, UserRole.ADMIN]
    
    def can_manage_resource(self, resource):
        """
        Check if the user can manage a specific resource.
        
        Args:
            resource: Resource instance to check
            
        Returns:
            bool: True if user can manage the resource
        """
        return (self.is_admin() or 
                resource.owner_id == self.user_id or
                (self.is_staff() and self.department == resource.department))
    
    def can_approve_booking(self, booking):
        """
        Check if the user can approve a specific booking.
        
        Args:
            booking: Booking instance to check
            
        Returns:
            bool: True if user can approve the booking
        """
        return (self.is_admin() or 
                booking.resource.owner_id == self.user_id or
                (self.is_staff() and self.department == booking.resource.department))
    
    def get_active_bookings(self):
        """
        Get all active bookings for this user.
        
        Returns:
            list: List of active booking instances
        """
        from models.booking import Booking, BookingStatus
        return self.bookings.filter(
            Booking.status.in_([BookingStatus.PENDING, BookingStatus.APPROVED])
        ).all()
    
    def get_owned_resources_count(self):
        """
        Get the count of resources owned by this user.
        
        Returns:
            int: Number of resources owned
        """
        return self.owned_resources.count()
    
    def to_dict(self, include_sensitive=False):
        """
        Convert the user instance to a dictionary.
        
        Args:
            include_sensitive (bool): Whether to include sensitive information
            
        Returns:
            dict: Dictionary representation of the user
        """
        result = super().to_dict()
        
        # Remove sensitive information unless explicitly requested
        if not include_sensitive:
            result.pop('password_hash', None)
        
        # Convert enum to string
        result['role'] = self.role.value if self.role else None
        result['student_id'] = self.student_id
        result['student_class'] = self.student_class
        result['bio'] = self.bio
        
        return result
    
    @classmethod
    def find_by_email(cls, email):
        """
        Find a user by email address.
        
        Args:
            email (str): Email address to search for
            
        Returns:
            User or None: The found user or None
        """
        return cls.query.filter_by(email=email.lower()).first()
    
    @classmethod
    def find_by_role(cls, role):
        """
        Find all users with a specific role.
        
        Args:
            role (UserRole): Role to search for
            
        Returns:
            list: List of users with the specified role
        """
        return cls.query.filter_by(role=role).all()
    
    @classmethod
    def find_by_department(cls, department):
        """
        Find all users in a specific department.
        
        Args:
            department (str): Department to search for
            
        Returns:
            list: List of users in the specified department
        """
        return cls.query.filter_by(department=department).all()
    
    def __repr__(self):
        """String representation of the User."""
        return f'<User {self.name} ({self.email})>'
