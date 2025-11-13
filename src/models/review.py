"""
Review model for the Campus Resource Hub application.

This module defines the Review model for user feedback and ratings
on campus resources after usage.

Author: AiDD 2025
Date: October 28, 2025
"""

from enum import Enum
from datetime import datetime
from database import db
from models import BaseModel


class ReviewStatus(Enum):
    """Enumeration for review status."""
    ACTIVE = 'active'
    HIDDEN = 'hidden'
    FLAGGED = 'flagged'
    DELETED = 'deleted'


class Review(BaseModel):
    """
    Review model representing user feedback on resources.
    
    Attributes:
        review_id (int): Primary key
        resource_id (int): Foreign key to the reviewed resource
        reviewer_id (int): Foreign key to the reviewing user
        booking_id (int): Optional foreign key to the related booking
        rating (int): Rating from 1 to 5 stars
        comment (str): Review comment/feedback
        status (ReviewStatus): Review status
        is_anonymous (bool): Whether the review should be displayed anonymously
        helpful_count (int): Number of users who found this review helpful
        reported_count (int): Number of times this review was reported
        verified_booking (bool): Whether this review is from a verified booking
    """
    
    __tablename__ = 'reviews'
    
    review_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    resource_id = db.Column(db.Integer, db.ForeignKey('resources.resource_id'), 
                           nullable=False, index=True)
    reviewer_id = db.Column(db.Integer, db.ForeignKey('users.user_id'), 
                           nullable=False, index=True)
    booking_id = db.Column(db.Integer, db.ForeignKey('bookings.booking_id'), 
                          nullable=True, index=True)
    rating = db.Column(db.Integer, nullable=False)
    comment = db.Column(db.Text, nullable=True)
    status = db.Column(db.Enum(ReviewStatus), nullable=False, 
                      default=ReviewStatus.ACTIVE, index=True)
    is_anonymous = db.Column(db.Boolean, nullable=False, default=False)
    helpful_count = db.Column(db.Integer, nullable=False, default=0)
    reported_count = db.Column(db.Integer, nullable=False, default=0)
    verified_booking = db.Column(db.Boolean, nullable=False, default=False)
    
    # Relationships
    booking = db.relationship('Booking', backref='review', uselist=False)
    
    # Constraints
    __table_args__ = (
        db.CheckConstraint('rating >= 1 AND rating <= 5', name='check_rating_range'),
        db.UniqueConstraint('reviewer_id', 'booking_id', name='unique_review_per_booking'),
    )
    
    def __init__(self, resource_id, reviewer_id, rating, comment=None, **kwargs):
        """
        Initialize a new Review instance.
        
        Args:
            resource_id (int): ID of the resource being reviewed
            reviewer_id (int): ID of the reviewing user
            rating (int): Rating from 1 to 5
            comment (str): Optional review comment
            **kwargs: Additional optional parameters
        """
        self.resource_id = resource_id
        self.reviewer_id = reviewer_id
        self.rating = self._validate_rating(rating)
        self.comment = comment
        
        # Set optional parameters
        for key, value in kwargs.items():
            if hasattr(self, key):
                setattr(self, key, value)
        
        # Verify if this review is from a completed booking
        self._verify_booking_status()
    
    def _validate_rating(self, rating):
        """
        Validate the rating value.
        
        Args:
            rating (int): Rating to validate
            
        Returns:
            int: Validated rating
            
        Raises:
            ValueError: If rating is not between 1 and 5
        """
        if not isinstance(rating, int) or rating < 1 or rating > 5:
            raise ValueError("Rating must be an integer between 1 and 5")
        return rating
    
    def _verify_booking_status(self):
        """Verify if this review is from a completed booking."""
        if self.booking_id:
            from models.booking import Booking, BookingStatus
            booking = Booking.find_by_id(self.booking_id)
            if booking and booking.status == BookingStatus.COMPLETED:
                self.verified_booking = True
    
    def set_rating(self, rating):
        """
        Set the review rating.
        
        Args:
            rating (int): Rating from 1 to 5
        """
        self.rating = self._validate_rating(rating)
    
    def get_star_display(self):
        """
        Get a string representation of the rating as stars.
        
        Returns:
            str: Star representation (e.g., "★★★☆☆")
        """
        filled_stars = "★" * self.rating
        empty_stars = "☆" * (5 - self.rating)
        return filled_stars + empty_stars
    
    def get_rating_text(self):
        """
        Get a text description of the rating.
        
        Returns:
            str: Rating description
        """
        rating_descriptions = {
            1: "Poor",
            2: "Fair", 
            3: "Good",
            4: "Very Good",
            5: "Excellent"
        }
        return rating_descriptions.get(self.rating, "Unknown")
    
    def is_visible(self):
        """
        Check if the review should be visible to users.
        
        Returns:
            bool: True if review is visible
        """
        return self.status == ReviewStatus.ACTIVE
    
    def can_be_edited(self, user_id):
        """
        Check if the review can be edited by a specific user.
        
        Args:
            user_id (int): User ID to check
            
        Returns:
            bool: True if the review can be edited
        """
        return (self.reviewer_id == user_id and 
                self.status == ReviewStatus.ACTIVE and
                (datetime.utcnow() - self.created_at).days <= 7)  # 7-day edit window
    
    def can_be_deleted(self, user_id):
        """
        Check if the review can be deleted by a specific user.
        
        Args:
            user_id (int): User ID to check
            
        Returns:
            bool: True if the review can be deleted
        """
        from models.user import User
        user = User.find_by_id(user_id)
        return (self.reviewer_id == user_id or 
                (user and user.is_admin()))
    
    def mark_helpful(self):
        """Increment the helpful count for this review."""
        self.helpful_count += 1
        self.save()
    
    def report(self):
        """Increment the reported count and flag if necessary."""
        self.reported_count += 1
        
        # Auto-flag if reported multiple times
        if self.reported_count >= 3 and self.status == ReviewStatus.ACTIVE:
            self.status = ReviewStatus.FLAGGED
        
        self.save()
    
    def hide(self):
        """Hide the review from public view."""
        self.status = ReviewStatus.HIDDEN
        self.save()
    
    def restore(self):
        """Restore a hidden or flagged review."""
        if self.status in [ReviewStatus.HIDDEN, ReviewStatus.FLAGGED]:
            self.status = ReviewStatus.ACTIVE
            self.reported_count = 0  # Reset report count
            self.save()
    
    def soft_delete(self):
        """Soft delete the review."""
        self.status = ReviewStatus.DELETED
        self.save()
    
    def get_reviewer_display_name(self):
        """
        Get the display name for the reviewer.
        
        Returns:
            str: Display name (anonymous if review is anonymous)
        """
        if self.is_anonymous:
            return "Anonymous User"
        return self.reviewer.name if self.reviewer else "Unknown User"
    
    def get_time_ago(self):
        """
        Get a human-readable time since the review was created.
        
        Returns:
            str: Time ago string
        """
        if not self.created_at:
            return "Unknown time"
        
        now = datetime.utcnow()
        diff = now - self.created_at
        
        if diff.days > 365:
            years = diff.days // 365
            return f"{years} year{'s' if years != 1 else ''} ago"
        elif diff.days > 30:
            months = diff.days // 30
            return f"{months} month{'s' if months != 1 else ''} ago"
        elif diff.days > 0:
            return f"{diff.days} day{'s' if diff.days != 1 else ''} ago"
        elif diff.seconds > 3600:
            hours = diff.seconds // 3600
            return f"{hours} hour{'s' if hours != 1 else ''} ago"
        elif diff.seconds > 60:
            minutes = diff.seconds // 60
            return f"{minutes} minute{'s' if minutes != 1 else ''} ago"
        else:
            return "Just now"
    
    def to_dict(self, include_relations=False, for_public=True):
        """
        Convert the review instance to a dictionary.
        
        Args:
            include_relations (bool): Whether to include related data
            for_public (bool): Whether this is for public display
            
        Returns:
            dict: Dictionary representation of the review
        """
        result = super().to_dict()
        
        # Convert enums to strings
        result['status'] = self.status.value if self.status else None
        
        # Add computed fields
        result['star_display'] = self.get_star_display()
        result['rating_text'] = self.get_rating_text()
        result['is_visible'] = self.is_visible()
        result['time_ago'] = self.get_time_ago()
        
        if for_public:
            result['reviewer_display_name'] = self.get_reviewer_display_name()
            # Remove sensitive information for public view
            if self.is_anonymous:
                result.pop('reviewer_id', None)
        
        if include_relations:
            if not (for_public and self.is_anonymous):
                result['reviewer'] = self.reviewer.to_dict() if self.reviewer else None
            result['resource'] = self.resource.to_dict() if self.resource else None
            result['booking'] = self.booking.to_dict() if self.booking else None
        
        return result
    
    @classmethod
    def find_by_resource(cls, resource_id, status=ReviewStatus.ACTIVE, limit=None):
        """
        Find reviews for a specific resource.
        
        Args:
            resource_id (int): Resource ID
            status (ReviewStatus): Optional status filter
            limit (int): Optional limit on number of reviews
            
        Returns:
            list: List of reviews for the resource
        """
        query = cls.query.filter_by(resource_id=resource_id)
        
        if status:
            query = query.filter_by(status=status)
        
        query = query.order_by(cls.created_at.desc())
        
        if limit:
            query = query.limit(limit)
        
        return query.all()
    
    @classmethod
    def find_by_reviewer(cls, reviewer_id, status=None):
        """
        Find reviews by a specific reviewer.
        
        Args:
            reviewer_id (int): Reviewer user ID
            status (ReviewStatus): Optional status filter
            
        Returns:
            list: List of reviews by the reviewer
        """
        query = cls.query.filter_by(reviewer_id=reviewer_id)
        
        if status:
            query = query.filter_by(status=status)
        else:
            # Exclude deleted reviews by default
            query = query.filter(cls.status != ReviewStatus.DELETED)
        
        return query.order_by(cls.created_at.desc()).all()
    
    @classmethod
    def get_average_rating(cls, resource_id):
        """
        Calculate the average rating for a resource.
        
        Args:
            resource_id (int): Resource ID
            
        Returns:
            float: Average rating (0.0 if no reviews)
        """
        result = db.session.query(db.func.avg(cls.rating)).filter_by(
            resource_id=resource_id,
            status=ReviewStatus.ACTIVE
        ).scalar()
        
        return round(float(result), 1) if result else 0.0
    
    @classmethod
    def get_rating_distribution(cls, resource_id):
        """
        Get the distribution of ratings for a resource.
        
        Args:
            resource_id (int): Resource ID
            
        Returns:
            dict: Rating distribution {1: count, 2: count, ...}
        """
        distribution = {1: 0, 2: 0, 3: 0, 4: 0, 5: 0}
        
        results = db.session.query(
            cls.rating, 
            db.func.count(cls.rating)
        ).filter_by(
            resource_id=resource_id,
            status=ReviewStatus.ACTIVE
        ).group_by(cls.rating).all()
        
        for rating, count in results:
            distribution[rating] = count
        
        return distribution
    
    @classmethod
    def find_flagged_reviews(cls):
        """
        Find all flagged reviews that need moderation.
        
        Returns:
            list: List of flagged reviews
        """
        return cls.query.filter_by(status=ReviewStatus.FLAGGED).order_by(
            cls.reported_count.desc(), 
            cls.created_at.desc()
        ).all()
    
    def __repr__(self):
        """String representation of the Review."""
        return (f'<Review {self.review_id}: {self.rating}★ for '
                f'{self.resource.title if self.resource else "Unknown Resource"}>')
