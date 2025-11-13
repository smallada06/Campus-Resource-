"""
Booking model for the Campus Resource Hub application.

This module defines the Booking model representing reservation requests
for campus resources with approval workflow and conflict detection.

Author: AiDD 2025
Date: October 28, 2025
"""

from enum import Enum
from datetime import datetime, timedelta
from database import db
from models import BaseModel


class BookingStatus(Enum):
    """Enumeration for booking status."""
    PENDING = 'pending'
    APPROVED = 'approved'
    REJECTED = 'rejected'
    CANCELLED = 'cancelled'
    COMPLETED = 'completed'


class PriorityLevel(Enum):
    """Enumeration for booking priority levels."""
    LOW = 'low'
    NORMAL = 'normal'
    HIGH = 'high'
    URGENT = 'urgent'


class Booking(BaseModel):
    """
    Booking model representing resource reservation requests.
    
    Attributes:
        booking_id (int): Primary key
        resource_id (int): Foreign key to the resource
        requester_id (int): Foreign key to the requesting user
        start_datetime (datetime): Booking start time
        end_datetime (datetime): Booking end time
        status (BookingStatus): Current booking status
        priority (PriorityLevel): Booking priority level
        purpose (str): Purpose/reason for the booking
        notes (str): Additional notes
        approved_by (int): Foreign key to approving user
        approved_at (datetime): Timestamp of approval
        rejection_reason (str): Reason for rejection
        total_cost (float): Total cost of the booking
        attendees_count (int): Expected number of attendees
        equipment_needed (str): Additional equipment needed
        setup_requirements (str): Special setup requirements
    """
    
    __tablename__ = 'bookings'
    
    booking_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    resource_id = db.Column(db.Integer, db.ForeignKey('resources.resource_id'), 
                           nullable=False, index=True)
    requester_id = db.Column(db.Integer, db.ForeignKey('users.user_id'), 
                            nullable=False, index=True)
    start_datetime = db.Column(db.DateTime, nullable=False, index=True)
    end_datetime = db.Column(db.DateTime, nullable=False, index=True)
    status = db.Column(db.Enum(BookingStatus), nullable=False, 
                      default=BookingStatus.PENDING, index=True)
    priority = db.Column(db.Enum(PriorityLevel), nullable=False, 
                        default=PriorityLevel.NORMAL)
    purpose = db.Column(db.String(500), nullable=False)
    notes = db.Column(db.Text, nullable=True)
    approved_by = db.Column(db.Integer, db.ForeignKey('users.user_id'), nullable=True)
    approved_at = db.Column(db.DateTime, nullable=True)
    rejection_reason = db.Column(db.String(500), nullable=True)
    total_cost = db.Column(db.Float, nullable=False, default=0.0)
    attendees_count = db.Column(db.Integer, nullable=False, default=1)
    equipment_needed = db.Column(db.String(500), nullable=True)
    setup_requirements = db.Column(db.String(500), nullable=True)
    # Optional class name for staff-scheduled classes (e.g., Class A)
    class_name = db.Column(db.String(50), nullable=True, index=True)
    
    # Relationships
    approver = db.relationship('User', foreign_keys=[approved_by], 
                              backref='approved_bookings')
    
    def __init__(self, resource_id, requester_id, start_datetime, end_datetime, 
                 purpose, **kwargs):
        """
        Initialize a new Booking instance.
        
        Args:
            resource_id (int): ID of the resource to book
            requester_id (int): ID of the requesting user
            start_datetime (datetime): Booking start time
            end_datetime (datetime): Booking end time
            purpose (str): Purpose of the booking
            **kwargs: Additional optional parameters
        """
        self.resource_id = resource_id
        self.requester_id = requester_id
        self.start_datetime = start_datetime
        self.end_datetime = end_datetime
        self.purpose = purpose
        
        # Set optional parameters
        for key, value in kwargs.items():
            if hasattr(self, key):
                setattr(self, key, value)
        
        # Calculate total cost if resource has hourly rate
        self._calculate_total_cost()
    
    def _calculate_total_cost(self):
        """Calculate the total cost based on duration and resource price."""
        if self.resource and self.resource.price_per_hour:
            duration_hours = self.get_duration_hours()
            self.total_cost = duration_hours * self.resource.price_per_hour
        else:
            self.total_cost = 0.0
    
    def get_duration_hours(self):
        """
        Calculate the booking duration in hours.
        
        Returns:
            float: Duration in hours
        """
        if self.start_datetime and self.end_datetime:
            duration = self.end_datetime - self.start_datetime
            return duration.total_seconds() / 3600
        return 0.0
    
    def get_duration_string(self):
        """
        Get a human-readable duration string.
        
        Returns:
            str: Duration string (e.g., "2 hours 30 minutes")
        """
        hours = self.get_duration_hours()
        if hours < 1:
            minutes = int(hours * 60)
            return f"{minutes} minutes"
        elif hours == int(hours):
            return f"{int(hours)} hour{'s' if hours != 1 else ''}"
        else:
            h = int(hours)
            m = int((hours - h) * 60)
            return f"{h} hour{'s' if h != 1 else ''} {m} minutes"
    
    def is_upcoming(self):
        """
        Check if the booking is upcoming (starts in the future).
        
        Returns:
            bool: True if booking is upcoming
        """
        return self.start_datetime > datetime.utcnow()
    
    def is_ongoing(self):
        """
        Check if the booking is currently ongoing.
        
        Returns:
            bool: True if booking is ongoing
        """
        now = datetime.utcnow()
        return (self.start_datetime <= now <= self.end_datetime and 
                self.status == BookingStatus.APPROVED)
    
    def is_past(self):
        """
        Check if the booking is in the past.
        
        Returns:
            bool: True if booking is past
        """
        return self.end_datetime < datetime.utcnow()
    
    def can_be_cancelled(self):
        """
        Check if the booking can be cancelled by the requester.
        
        Returns:
            bool: True if booking can be cancelled
        """
        return (self.status in [BookingStatus.PENDING, BookingStatus.APPROVED] and
                self.is_upcoming())
    
    def can_be_modified(self):
        """
        Check if the booking can be modified.
        
        Returns:
            bool: True if booking can be modified
        """
        return (self.status == BookingStatus.PENDING and self.is_upcoming())
    
    def approve(self, approver_id, notes=None):
        """
        Approve the booking.
        
        Args:
            approver_id (int): ID of the user approving the booking
            notes (str): Optional approval notes
            
        Returns:
            bool: True if approval was successful
        """
        if self.status != BookingStatus.PENDING:
            return False
        
        # Check for conflicts before approving
        if self.resource.has_conflict(self.start_datetime, self.end_datetime, 
                                     self.booking_id):
            return False
        
        self.status = BookingStatus.APPROVED
        self.approved_by = approver_id
        self.approved_at = datetime.utcnow()
        if notes:
            self.notes = (self.notes or '') + f"\nApproval notes: {notes}"
        
        return True
    
    def reject(self, approver_id, reason):
        """
        Reject the booking.
        
        Args:
            approver_id (int): ID of the user rejecting the booking
            reason (str): Reason for rejection
            
        Returns:
            bool: True if rejection was successful
        """
        if self.status != BookingStatus.PENDING:
            return False
        
        self.status = BookingStatus.REJECTED
        self.approved_by = approver_id
        self.approved_at = datetime.utcnow()
        self.rejection_reason = reason
        
        return True
    
    def cancel(self, reason=None):
        """
        Cancel the booking.
        
        Args:
            reason (str): Optional cancellation reason
            
        Returns:
            bool: True if cancellation was successful
        """
        if not self.can_be_cancelled():
            return False
        
        self.status = BookingStatus.CANCELLED
        if reason:
            self.notes = (self.notes or '') + f"\nCancellation reason: {reason}"
        
        return True
    
    def complete(self):
        """
        Mark the booking as completed.
        
        Returns:
            bool: True if completion was successful
        """
        if (self.status == BookingStatus.APPROVED and 
            self.end_datetime <= datetime.utcnow()):
            self.status = BookingStatus.COMPLETED
            return True
        return False
    
    def has_conflict_with(self, other_booking):
        """
        Check if this booking conflicts with another booking.
        
        Args:
            other_booking (Booking): Other booking to check against
            
        Returns:
            bool: True if there's a conflict
        """
        if (self.resource_id != other_booking.resource_id or 
            self.booking_id == other_booking.booking_id):
            return False
        
        return not (self.end_datetime <= other_booking.start_datetime or 
                   self.start_datetime >= other_booking.end_datetime)
    
    def get_time_until_start(self):
        """
        Get the time remaining until the booking starts.
        
        Returns:
            timedelta or None: Time until start, None if already started
        """
        if self.is_upcoming():
            return self.start_datetime - datetime.utcnow()
        return None
    
    def to_dict(self, include_relations=False):
        """
        Convert the booking instance to a dictionary.
        
        Args:
            include_relations (bool): Whether to include related data
            
        Returns:
            dict: Dictionary representation of the booking
        """
        result = super().to_dict()
        
        # Convert enums to strings
        result['status'] = self.status.value if self.status else None
        result['priority'] = self.priority.value if self.priority else None
        
        # Add computed fields
        result['duration_hours'] = self.get_duration_hours()
        result['duration_string'] = self.get_duration_string()
        result['is_upcoming'] = self.is_upcoming()
        result['is_ongoing'] = self.is_ongoing()
        result['is_past'] = self.is_past()
        result['can_be_cancelled'] = self.can_be_cancelled()
        result['can_be_modified'] = self.can_be_modified()
        
        if include_relations:
            result['resource'] = self.resource.to_dict() if self.resource else None
            result['requester'] = self.requester.to_dict() if self.requester else None
            result['approver'] = self.approver.to_dict() if self.approver else None
        
        return result
    
    @classmethod
    def find_by_resource(cls, resource_id, status=None):
        """
        Find all bookings for a specific resource.
        
        Args:
            resource_id (int): Resource ID
            status (BookingStatus): Optional status filter
            
        Returns:
            list: List of bookings for the resource
        """
        query = cls.query.filter_by(resource_id=resource_id)
        if status:
            query = query.filter_by(status=status)
        return query.order_by(cls.start_datetime).all()
    
    @classmethod
    def find_by_requester(cls, requester_id, status=None):
        """
        Find all bookings by a specific user.
        
        Args:
            requester_id (int): Requester user ID
            status (BookingStatus): Optional status filter
            
        Returns:
            list: List of bookings by the user
        """
        query = cls.query.filter_by(requester_id=requester_id)
        if status:
            query = query.filter_by(status=status)
        return query.order_by(cls.start_datetime.desc()).all()
    
    @classmethod
    def find_pending_approvals(cls, approver_id=None):
        """
        Find all bookings pending approval.
        
        Args:
            approver_id (int): Optional filter by potential approver
            
        Returns:
            list: List of pending bookings
        """
        query = cls.query.filter_by(status=BookingStatus.PENDING)
        
        if approver_id:
            # Filter by resources the approver can manage
            from models.user import User
            approver = User.find_by_id(approver_id)
            if approver and not approver.is_admin():
                query = query.join(cls.resource).filter(
                    db.or_(
                        cls.resource.has(owner_id=approver_id),
                        cls.resource.has(department=approver.department)
                    )
                )
        
        return query.order_by(cls.created_at).all()
    
    @classmethod
    def find_upcoming(cls, days_ahead=7):
        """
        Find all upcoming bookings within a specified number of days.
        
        Args:
            days_ahead (int): Number of days to look ahead
            
        Returns:
            list: List of upcoming bookings
        """
        end_date = datetime.utcnow() + timedelta(days=days_ahead)
        return cls.query.filter(
            cls.start_datetime >= datetime.utcnow(),
            cls.start_datetime <= end_date,
            cls.status == BookingStatus.APPROVED
        ).order_by(cls.start_datetime).all()
    
    def __repr__(self):
        """String representation of the Booking."""
        return (f'<Booking {self.booking_id}: {self.resource.title if self.resource else "Unknown"} '
                f'on {self.start_datetime.strftime("%Y-%m-%d %H:%M") if self.start_datetime else "Unknown"}>')
