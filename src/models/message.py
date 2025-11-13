"""
Message model for the Campus Resource Hub application.

This module defines the Message model for communication between users
regarding resources, bookings, and general inquiries.

Author: AiDD 2025
Date: October 28, 2025
"""

from enum import Enum
from datetime import datetime
from database import db
from models import BaseModel


class MessageType(Enum):
    """Enumeration for message types."""
    GENERAL = 'general'
    BOOKING_INQUIRY = 'booking_inquiry'
    BOOKING_CONFIRMATION = 'booking_confirmation'
    BOOKING_REMINDER = 'booking_reminder'
    RESOURCE_INQUIRY = 'resource_inquiry'
    SYSTEM_NOTIFICATION = 'system_notification'
    SUPPORT_REQUEST = 'support_request'


class MessageStatus(Enum):
    """Enumeration for message status."""
    UNREAD = 'unread'
    READ = 'read'
    ARCHIVED = 'archived'
    DELETED = 'deleted'


class Message(BaseModel):
    """
    Message model representing communication between users.
    
    Attributes:
        message_id (int): Primary key
        sender_id (int): Foreign key to the sender user
        receiver_id (int): Foreign key to the receiver user
        subject (str): Message subject
        content (str): Message content
        message_type (MessageType): Type of message
        status (MessageStatus): Message status
        is_system_message (bool): Whether this is a system-generated message
        related_booking_id (int): Optional reference to related booking
        related_resource_id (int): Optional reference to related resource
        read_at (datetime): Timestamp when message was read
        reply_to_id (int): Optional reference to original message for replies
    """
    
    __tablename__ = 'messages'
    
    message_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    sender_id = db.Column(db.Integer, db.ForeignKey('users.user_id'), 
                         nullable=True, index=True)  # Nullable for system messages
    receiver_id = db.Column(db.Integer, db.ForeignKey('users.user_id'), 
                           nullable=False, index=True)
    subject = db.Column(db.String(200), nullable=False)
    content = db.Column(db.Text, nullable=False)
    message_type = db.Column(db.Enum(MessageType), nullable=False, 
                            default=MessageType.GENERAL)
    status = db.Column(db.Enum(MessageStatus), nullable=False, 
                      default=MessageStatus.UNREAD, index=True)
    is_system_message = db.Column(db.Boolean, nullable=False, default=False)
    related_booking_id = db.Column(db.Integer, db.ForeignKey('bookings.booking_id'), 
                                  nullable=True, index=True)
    related_resource_id = db.Column(db.Integer, db.ForeignKey('resources.resource_id'), 
                                   nullable=True, index=True)
    read_at = db.Column(db.DateTime, nullable=True)
    reply_to_id = db.Column(db.Integer, db.ForeignKey('messages.message_id'), 
                           nullable=True)
    
    # Relationships
    related_booking = db.relationship('Booking', backref='messages')
    related_resource = db.relationship('Resource', backref='messages')
    original_message = db.relationship('Message', remote_side=[message_id], 
                                      backref='replies')
    # Link sender and receiver users (not all messages have a sender e.g. system messages)
    sender = db.relationship('User', foreign_keys=[sender_id], backref='sent_messages', lazy='joined')
    receiver = db.relationship('User', foreign_keys=[receiver_id], backref='received_messages', lazy='joined')
    
    def __init__(self, receiver_id, subject, content, sender_id=None, **kwargs):
        """
        Initialize a new Message instance.
        
        Args:
            receiver_id (int): ID of the receiving user
            subject (str): Message subject
            content (str): Message content
            sender_id (int): ID of the sending user (None for system messages)
            **kwargs: Additional optional parameters
        """
        self.receiver_id = receiver_id
        self.subject = subject
        self.content = content
        self.sender_id = sender_id
        self.is_system_message = sender_id is None
        
        # Set optional parameters
        for key, value in kwargs.items():
            if hasattr(self, key):
                setattr(self, key, value)
    
    def mark_as_read(self):
        """Mark the message as read."""
        if self.status == MessageStatus.UNREAD:
            self.status = MessageStatus.READ
            self.read_at = datetime.now()
            self.save()
    
    def mark_as_unread(self):
        """Mark the message as unread."""
        self.status = MessageStatus.UNREAD
        self.read_at = None
        self.save()
    
    def archive(self):
        """Archive the message."""
        self.status = MessageStatus.ARCHIVED
        self.save()
    
    def soft_delete(self):
        """Soft delete the message (mark as deleted)."""
        self.status = MessageStatus.DELETED
        self.save()
    
    def is_read(self):
        """
        Check if the message has been read.
        
        Returns:
            bool: True if message is read
        """
        return self.status in [MessageStatus.READ, MessageStatus.ARCHIVED]
    
    def is_reply(self):
        """
        Check if this message is a reply to another message.
        
        Returns:
            bool: True if this is a reply
        """
        return self.reply_to_id is not None
    
    def get_thread_messages(self):
        """
        Get all messages in the same thread (original + replies).
        
        Returns:
            list: List of messages in the thread
        """
        if self.reply_to_id:
            # This is a reply, get the original and all replies
            original = Message.find_by_id(self.reply_to_id)
            if original:
                return [original] + original.replies
        else:
            # This is the original, return it and all replies
            return [self] + self.replies
        
        return [self]
    
    def create_reply(self, sender_id, content, subject=None):
        """
        Create a reply to this message.
        
        Args:
            sender_id (int): ID of the replying user
            content (str): Reply content
            subject (str): Optional custom subject (defaults to "Re: original_subject")
            
        Returns:
            Message: The created reply message
        """
        if not subject:
            subject = f"Re: {self.subject}" if not self.subject.startswith("Re: ") else self.subject
        
        reply = Message(
            receiver_id=self.sender_id if self.sender_id else self.receiver_id,
            sender_id=sender_id,
            subject=subject,
            content=content,
            message_type=self.message_type,
            reply_to_id=self.reply_to_id or self.message_id,
            related_booking_id=self.related_booking_id,
            related_resource_id=self.related_resource_id
        )
        
        return reply.save()
    
    def get_formatted_timestamp(self):
        """
        Get a formatted timestamp for display.
        
        Returns:
            str: Formatted timestamp
        """
        if not self.created_at:
            return "Unknown"
        # Always show the full timestamp (local/timezone handling may be applied by the frontend)
        try:
            return self.created_at.strftime("%b %d, %Y at %I:%M %p")
        except Exception:
            return str(self.created_at)
    
    def to_dict(self, include_relations=False):
        """
        Convert the message instance to a dictionary.
        
        Args:
            include_relations (bool): Whether to include related data
            
        Returns:
            dict: Dictionary representation of the message
        """
        result = super().to_dict()
        
        # Convert enums to strings
        result['message_type'] = self.message_type.value if self.message_type else None
        result['status'] = self.status.value if self.status else None
        
        # Add computed fields
        result['is_read'] = self.is_read()
        result['is_reply'] = self.is_reply()
        result['formatted_timestamp'] = self.get_formatted_timestamp()
        
        if include_relations:
            result['sender'] = self.sender.to_dict() if self.sender else None
            result['receiver'] = self.receiver.to_dict() if self.receiver else None
            result['related_booking'] = self.related_booking.to_dict() if self.related_booking else None
            result['related_resource'] = self.related_resource.to_dict() if self.related_resource else None
            result['original_message'] = self.original_message.to_dict() if self.original_message else None
        
        return result
    
    @classmethod
    def create_system_message(cls, receiver_id, subject, content, message_type=MessageType.SYSTEM_NOTIFICATION, **kwargs):
        """
        Create a system-generated message.
        
        Args:
            receiver_id (int): ID of the receiving user
            subject (str): Message subject
            content (str): Message content
            message_type (MessageType): Type of system message
            **kwargs: Additional optional parameters
            
        Returns:
            Message: The created system message
        """
        message = cls(
            receiver_id=receiver_id,
            subject=subject,
            content=content,
            sender_id=None,
            message_type=message_type,
            is_system_message=True,
            **kwargs
        )
        return message.save()
    
    @classmethod
    def create_booking_notification(cls, receiver_id, booking, notification_type):
        """
        Create a booking-related notification message.
        
        Args:
            receiver_id (int): ID of the receiving user
            booking: Booking instance
            notification_type (str): Type of notification
            
        Returns:
            Message: The created notification message
        """
        subjects = {
            'booking_request': f'New booking request for {booking.resource.title}',
            'booking_approved': f'Your booking for {booking.resource.title} has been approved',
            'booking_rejected': f'Your booking for {booking.resource.title} has been rejected',
            'booking_cancelled': f'Booking for {booking.resource.title} has been cancelled',
            'booking_reminder': f'Reminder: Your booking for {booking.resource.title} starts soon'
        }
        
        contents = {
            'booking_request': f'A new booking request has been submitted for {booking.resource.title}. Please review and approve or reject the request.',
            'booking_approved': f'Great news! Your booking for {booking.resource.title} from {booking.start_datetime.strftime("%Y-%m-%d %H:%M")} to {booking.end_datetime.strftime("%Y-%m-%d %H:%M")} has been approved.',
            'booking_rejected': f'Unfortunately, your booking for {booking.resource.title} has been rejected. Reason: {booking.rejection_reason or "No reason provided"}',
            'booking_cancelled': f'The booking for {booking.resource.title} from {booking.start_datetime.strftime("%Y-%m-%d %H:%M")} to {booking.end_datetime.strftime("%Y-%m-%d %H:%M")} has been cancelled.',
            'booking_reminder': f'This is a reminder that your booking for {booking.resource.title} starts at {booking.start_datetime.strftime("%Y-%m-%d %H:%M")}. Location: {booking.resource.location}'
        }
        
        return cls.create_system_message(
            receiver_id=receiver_id,
            subject=subjects.get(notification_type, 'Booking Notification'),
            content=contents.get(notification_type, 'You have a booking notification.'),
            message_type=MessageType.BOOKING_CONFIRMATION,
            related_booking_id=booking.booking_id,
            related_resource_id=booking.resource_id
        )
    
    @classmethod
    def find_by_receiver(cls, receiver_id, status=None, limit=None):
        """
        Find messages by receiver.
        
        Args:
            receiver_id (int): Receiver user ID
            status (MessageStatus): Optional status filter
            limit (int): Optional limit on number of messages
            
        Returns:
            list: List of messages for the receiver
        """
        query = cls.query.filter_by(receiver_id=receiver_id)
        
        if status:
            query = query.filter_by(status=status)
        else:
            # Exclude deleted messages by default
            query = query.filter(cls.status != MessageStatus.DELETED)
        
        query = query.order_by(cls.created_at.desc())
        
        if limit:
            query = query.limit(limit)
        
        return query.all()
    
    @classmethod
    def find_unread_count(cls, receiver_id):
        """
        Get the count of unread messages for a user.
        
        Args:
            receiver_id (int): Receiver user ID
            
        Returns:
            int: Number of unread messages
        """
        return cls.query.filter_by(
            receiver_id=receiver_id,
            status=MessageStatus.UNREAD
        ).count()
    
    @classmethod
    def find_conversation(cls, user1_id, user2_id):
        """
        Find all messages in a conversation between two users.
        
        Args:
            user1_id (int): First user ID
            user2_id (int): Second user ID
            
        Returns:
            list: List of messages in the conversation
        """
        return cls.query.filter(
            db.or_(
                db.and_(cls.sender_id == user1_id, cls.receiver_id == user2_id),
                db.and_(cls.sender_id == user2_id, cls.receiver_id == user1_id)
            ),
            cls.status != MessageStatus.DELETED
        ).order_by(cls.created_at).all()
    
    def __repr__(self):
        """String representation of the Message."""
        sender_name = self.sender.name if self.sender else "System"
        return f'<Message {self.message_id}: {sender_name} to {self.receiver.name if self.receiver else "Unknown"}>'
