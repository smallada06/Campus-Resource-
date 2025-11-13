"""
Notification model for the Campus Resource Hub application.

This model represents lightweight notifications shown on the Unified
Notifications Page (separate from chat/messages). It is intentionally
minimal: a notification belongs to a single user and may reference a
booking/resource.
"""
from datetime import datetime
from enum import Enum
from database import db
from models import BaseModel


class NotificationType(Enum):
    BOOKING_REQUEST = 'booking_request'
    BOOKING_CONFIRMED = 'booking_confirmed'
    BOOKING_CANCELLED = 'booking_cancelled'
    CLASS_SCHEDULED = 'class_scheduled'
    CLASS_CANCELLED = 'class_cancelled'
    GENERIC = 'generic'


class Notification(BaseModel):
    __tablename__ = 'notifications'

    notification_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.user_id'), nullable=False, index=True)
    notif_type = db.Column(db.Enum(NotificationType), nullable=False, default=NotificationType.GENERIC)
    related_booking_id = db.Column(db.Integer, db.ForeignKey('bookings.booking_id'), nullable=True, index=True)
    related_resource_id = db.Column(db.Integer, db.ForeignKey('resources.resource_id'), nullable=True, index=True)
    payload = db.Column(db.Text, nullable=True)
    is_read = db.Column(db.Boolean, nullable=False, default=False, index=True)
    read_at = db.Column(db.DateTime, nullable=True)

    # Relationships for convenience
    related_booking = db.relationship('Booking', backref='notifications')
    related_resource = db.relationship('Resource', backref='notifications')

    def mark_as_read(self):
        if not self.is_read:
            self.is_read = True
            self.read_at = datetime.utcnow()
            self.save()

    @classmethod
    def create(cls, user_id, notif_type, related_booking_id=None, related_resource_id=None, payload=None):
        n = cls(
            user_id=user_id,
            notif_type=notif_type,
            related_booking_id=related_booking_id,
            related_resource_id=related_resource_id,
            payload=payload
        )
        return n.save()

    @classmethod
    def find_for_user(cls, user_id, only_unread=False):
        q = cls.query.filter_by(user_id=user_id)
        if only_unread:
            q = q.filter_by(is_read=False)
        return q.order_by(cls.created_at.desc()).all()

    @classmethod
    def unread_count(cls, user_id):
        return cls.query.filter_by(user_id=user_id, is_read=False).count()
