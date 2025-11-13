"""
Resource model for the Campus Resource Hub application.

This module defines the Resource model representing bookable campus resources
such as rooms, equipment, facilities, and services.

Author: AiDD 2025
Date: October 28, 2025
"""

from enum import Enum
from datetime import datetime
from database import db
from models import BaseModel


class ResourceCategory(Enum):
    """Enumeration for resource categories."""
    CLASSROOM = 'classroom'
    LABORATORY = 'laboratory'
    CONFERENCE_ROOM = 'conference_room'
    AUDITORIUM = 'auditorium'
    EQUIPMENT = 'equipment'
    VEHICLE = 'vehicle'
    OUTDOOR_SPACE = 'outdoor_space'
    SPORTS_FACILITY = 'sports_facility'
    OTHER = 'other'


class ResourceStatus(Enum):
    """Enumeration for resource status."""
    DRAFT = 'draft'
    PUBLISHED = 'published'
    ACTIVE = 'active'  # legacy alias for published
    INACTIVE = 'inactive'
    MAINTENANCE = 'maintenance'
    ARCHIVED = 'archived'


class AvailabilityRule(Enum):
    """Enumeration for availability rules."""
    ALWAYS_AVAILABLE = 'always_available'
    BUSINESS_HOURS = 'business_hours'
    WEEKDAYS_ONLY = 'weekdays_only'
    CUSTOM_SCHEDULE = 'custom_schedule'
    APPROVAL_REQUIRED = 'approval_required'


class Resource(BaseModel):
    """
    Resource model representing bookable campus resources.
    
    Attributes:
        resource_id (int): Primary key
        owner_id (int): Foreign key to the owner (User)
        title (str): Resource name/title
        description (str): Detailed description
        category (ResourceCategory): Resource category
        location (str): Physical location
        capacity (int): Maximum capacity/users
        images (str): JSON string of image URLs
        availability_rules (AvailabilityRule): Availability rules
        status (ResourceStatus): Current status
        department (str): Owning department
        price_per_hour (float): Cost per hour (if applicable)
        requires_approval (bool): Whether bookings need approval
        advance_booking_days (int): How many days in advance can be booked
        max_booking_duration (int): Maximum booking duration in hours
        tags (str): Comma-separated tags for search
    """
    
    __tablename__ = 'resources'
    
    resource_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    owner_id = db.Column(db.Integer, db.ForeignKey('users.user_id'), nullable=False, index=True)
    title = db.Column(db.String(200), nullable=False, index=True)
    description = db.Column(db.Text, nullable=True)
    category = db.Column(db.Enum(ResourceCategory), nullable=False, index=True)
    location = db.Column(db.String(200), nullable=False)
    capacity = db.Column(db.Integer, nullable=False, default=1)
    images = db.Column(db.Text, nullable=True)  # JSON string of image URLs
    availability_rules = db.Column(db.Enum(AvailabilityRule), nullable=False, 
                                  default=AvailabilityRule.BUSINESS_HOURS)
    availability_hours = db.Column(db.String(100), nullable=True)
    status = db.Column(db.Enum(ResourceStatus), nullable=False, default=ResourceStatus.ACTIVE)
    department = db.Column(db.String(100), nullable=True, index=True)
    price_per_hour = db.Column(db.Float, nullable=True, default=0.0)
    requires_approval = db.Column(db.Boolean, nullable=False, default=True)
    advance_booking_days = db.Column(db.Integer, nullable=False, default=30)
    max_booking_duration = db.Column(db.Integer, nullable=False, default=24)  # hours
    tags = db.Column(db.String(500), nullable=True)
    
    # Relationships
    bookings = db.relationship('Booking', backref='resource', lazy='dynamic',
                              cascade='all, delete-orphan')
    reviews = db.relationship('Review', backref='resource', lazy='dynamic',
                             cascade='all, delete-orphan')
    
    def __init__(self, owner_id, title, description, category, location, 
                 capacity=1, **kwargs):
        """
        Initialize a new Resource instance.
        
        Args:
            owner_id (int): ID of the resource owner
            title (str): Resource title
            description (str): Resource description
            category (ResourceCategory): Resource category
            location (str): Resource location
            capacity (int): Resource capacity
            **kwargs: Additional optional parameters
        """
        self.owner_id = owner_id
        self.title = title
        self.description = description
        self.category = category
        self.location = location
        self.capacity = capacity
        
        # Set optional parameters
        for key, value in kwargs.items():
            if hasattr(self, key):
                setattr(self, key, value)
    
    def is_available(self):
        """
        Check if the resource is currently available for booking.
        
        Returns:
            bool: True if resource is available
        """
        return self.status == ResourceStatus.ACTIVE
    
    def is_bookable(self):
        """
        Check if the resource can be booked by users.
        
        Returns:
            bool: True if resource is bookable
        """
        return (self.status == ResourceStatus.ACTIVE and 
                self.availability_rules != AvailabilityRule.CUSTOM_SCHEDULE)
    
    def get_average_rating(self):
        """
        Calculate the average rating for this resource.
        
        Returns:
            float: Average rating (0.0 if no reviews)
        """
        reviews = self.reviews.all()
        if not reviews:
            return 0.0
        
        total_rating = sum(review.rating for review in reviews)
        return round(total_rating / len(reviews), 1)
    
    def get_total_reviews(self):
        """
        Get the total number of reviews for this resource.
        
        Returns:
            int: Total number of reviews
        """
        return self.reviews.count()
    
    def get_active_bookings(self):
        """
        Get all active bookings for this resource.
        
        Returns:
            list: List of active booking instances
        """
        from models.booking import Booking, BookingStatus
        return self.bookings.filter(
            Booking.status.in_([BookingStatus.PENDING, BookingStatus.APPROVED])
        ).all()
    
    def has_conflict(self, start_datetime, end_datetime, exclude_booking_id=None):
        """
        Check if there's a booking conflict for the given time period.
        
        Args:
            start_datetime (datetime): Start time
            end_datetime (datetime): End time
            exclude_booking_id (int): Booking ID to exclude from conflict check
            
        Returns:
            bool: True if there's a conflict
        """
        from models.booking import Booking, BookingStatus
        
        query = self.bookings.filter(
            Booking.status.in_([BookingStatus.APPROVED, BookingStatus.PENDING]),
            db.or_(
                db.and_(Booking.start_datetime <= start_datetime, 
                       Booking.end_datetime > start_datetime),
                db.and_(Booking.start_datetime < end_datetime, 
                       Booking.end_datetime >= end_datetime),
                db.and_(Booking.start_datetime >= start_datetime, 
                       Booking.end_datetime <= end_datetime)
            )
        )
        
        if exclude_booking_id:
            query = query.filter(Booking.booking_id != exclude_booking_id)
        
        return query.first() is not None
    
    def get_image_urls(self):
        """
        Get the list of image URLs for this resource.
        
        Returns:
            list: List of image URLs
        """
        if not self.images:
            return []
        
        try:
            import json
            return json.loads(self.images)
        except (json.JSONDecodeError, TypeError):
            return []
    
    def set_image_urls(self, urls):
        """
        Set the image URLs for this resource.
        
        Args:
            urls (list): List of image URLs
        """
        import json
        self.images = json.dumps(urls) if urls else None
    
    def get_tags_list(self):
        """
        Get the list of tags for this resource.
        
        Returns:
            list: List of tags
        """
        if not self.tags:
            return []
        return [tag.strip() for tag in self.tags.split(',') if tag.strip()]
    
    def set_tags_list(self, tags):
        """
        Set the tags for this resource.
        
        Args:
            tags (list): List of tags
        """
        self.tags = ', '.join(tags) if tags else None
    
    def to_dict(self, include_relations=False):
        """
        Convert the resource instance to a dictionary.
        
        Args:
            include_relations (bool): Whether to include related data
            
        Returns:
            dict: Dictionary representation of the resource
        """
        result = super().to_dict()
        
        # Convert enums to strings
        result['category'] = self.category.value if self.category else None
        result['status'] = self.status.value if self.status else None
        result['availability_rules'] = self.availability_rules.value if self.availability_rules else None
        result['availability_hours'] = self.availability_hours if hasattr(self, 'availability_hours') else None
        
        # Add computed fields
        result['average_rating'] = self.get_average_rating()
        result['total_reviews'] = self.get_total_reviews()
        result['image_urls'] = self.get_image_urls()
        result['tags_list'] = self.get_tags_list()
        
        if include_relations:
            result['owner'] = self.owner.to_dict() if self.owner else None
            result['active_bookings_count'] = len(self.get_active_bookings())
        
        return result

    @property
    def hourly_rate(self):
        """Compatibility property: alias `hourly_rate` to `price_per_hour`."""
        return self.price_per_hour

    @hourly_rate.setter
    def hourly_rate(self, value):
        self.price_per_hour = value
    
    @classmethod
    def find_by_category(cls, category):
        """
        Find all resources in a specific category.
        
        Args:
            category (ResourceCategory): Category to search for
            
        Returns:
            list: List of resources in the category
        """
        return cls.query.filter_by(category=category, status=ResourceStatus.ACTIVE).all()
    
    @classmethod
    def find_by_location(cls, location):
        """
        Find all resources at a specific location.
        
        Args:
            location (str): Location to search for
            
        Returns:
            list: List of resources at the location
        """
        return cls.query.filter(
            cls.location.ilike(f'%{location}%'),
            cls.status == ResourceStatus.ACTIVE
        ).all()
    
    @classmethod
    def find_by_owner(cls, owner_id):
        """
        Find all resources owned by a specific user.
        
        Args:
            owner_id (int): Owner user ID
            
        Returns:
            list: List of resources owned by the user
        """
        return cls.query.filter_by(owner_id=owner_id).all()
    
    @classmethod
    def search(cls, query, category=None, location=None):
        """
        Search resources by title, description, or tags.
        
        Args:
            query (str): Search query
            category (ResourceCategory): Optional category filter
            location (str): Optional location filter
            
        Returns:
            list: List of matching resources
        """
        search_filter = db.or_(
            cls.title.ilike(f'%{query}%'),
            cls.description.ilike(f'%{query}%'),
            cls.tags.ilike(f'%{query}%')
        )
        
        filters = [search_filter, cls.status == ResourceStatus.ACTIVE]
        
        if category:
            filters.append(cls.category == category)
        
        if location:
            filters.append(cls.location.ilike(f'%{location}%'))
        
        return cls.query.filter(*filters).all()
    
    def __repr__(self):
        """String representation of the Resource."""
        return f'<Resource {self.title} ({self.category.value if self.category else "Unknown"})>'
