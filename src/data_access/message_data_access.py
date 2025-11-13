"""
Message data access layer for Campus Resource Hub.

This module provides data access methods for message-related operations.

Author: AiDD 2025
Date: November 7, 2025
"""

from typing import List, Optional, Dict
from datetime import datetime
from database import db
from data_access.base import BaseDataAccess
from models.message import Message, MessageType, MessageStatus
from sqlalchemy import func


class MessageDataAccess(BaseDataAccess):
    """Data access layer for Message operations."""
    
    model = Message  # Set the model class
    
    def __init__(self):
        super().__init__()
    
    def create_message(self, sender_id: int, receiver_id: int, subject: str, 
                      content: str, message_type: MessageType = MessageType.GENERAL,
                      reply_to_id: Optional[int] = None) -> Optional[Message]:
        """
        Create a new message.
        
        Args:
            sender_id (int): ID of the sender
            receiver_id (int): ID of the receiver
            subject (str): Message subject
            content (str): Message content
            message_type (MessageType): Type of message
            reply_to_id (int): Optional ID of message being replied to
            
        Returns:
            Message instance or None if creation failed
        """
        try:
            message = Message(
                receiver_id=receiver_id,
                subject=subject,
                content=content,
                sender_id=sender_id,
                message_type=message_type,
                status=MessageStatus.UNREAD
            )
            
            if reply_to_id:
                message.reply_to_id = reply_to_id
            
            return message.save()
        except Exception as e:
            print(f"Error creating message: {str(e)}")
            return None
    
    def get_user_received_messages(self, user_id: int, 
                                 status: Optional[MessageStatus] = None) -> List[Message]:
        """
        Get messages received by a user.
        
        Args:
            user_id (int): User ID
            status (MessageStatus): Optional status filter
            
        Returns:
            List of received messages
        """
        try:
            query = db.session.query(Message).filter(
                Message.receiver_id == user_id,
                Message.status != MessageStatus.DELETED
            )
            
            if status:
                query = query.filter(Message.status == status)
            
            return query.order_by(Message.created_at.desc()).all()
        except Exception as e:
            print(f"Error getting received messages: {str(e)}")
            return []
    
    def get_user_sent_messages(self, user_id: int) -> List[Message]:
        """
        Get messages sent by a user.
        
        Args:
            user_id (int): User ID
            
        Returns:
            List of sent messages
        """
        try:
            return db.session.query(Message).filter(
                Message.sender_id == user_id,
                Message.status != MessageStatus.DELETED
            ).order_by(Message.created_at.desc()).all()
        except Exception as e:
            print(f"Error getting sent messages: {str(e)}")
            return []
    
    def get_unread_count(self, user_id: int) -> int:
        """
        Get count of unread messages for a user.
        
        Args:
            user_id (int): User ID
            
        Returns:
            Number of unread messages
        """
        try:
            return db.session.query(Message).filter(
                Message.receiver_id == user_id,
                Message.status == MessageStatus.UNREAD
            ).count()
        except Exception as e:
            print(f"Error getting unread count: {str(e)}")
            return 0
    
    def mark_as_read(self, message_id: int, user_id: int) -> bool:
        """
        Mark a message as read.
        
        Args:
            message_id (int): Message ID
            user_id (int): User ID (must be receiver)
            
        Returns:
            True if successful, False otherwise
        """
        try:
            message = db.session.query(Message).filter(
                Message.message_id == message_id,
                Message.receiver_id == user_id
            ).first()
            
            if message:
                message.mark_as_read()
                return True
            return False
        except Exception as e:
            print(f"Error marking message as read: {str(e)}")
            return False
    
    def get_conversation(self, user1_id: int, user2_id: int) -> List[Message]:
        """
        Get conversation between two users.
        
        Args:
            user1_id (int): First user ID
            user2_id (int): Second user ID
            
        Returns:
            List of messages in conversation
        """
        try:
            from sqlalchemy import or_, and_
            
            return db.session.query(Message).filter(
                or_(
                    and_(Message.sender_id == user1_id, Message.receiver_id == user2_id),
                    and_(Message.sender_id == user2_id, Message.receiver_id == user1_id)
                ),
                Message.status != MessageStatus.DELETED
            ).order_by(Message.created_at.asc()).all()
        except Exception as e:
            print(f"Error getting conversation: {str(e)}")
            return []
    
    def delete_message(self, message_id: int, user_id: int) -> bool:
        """
        Delete a message (mark as deleted).
        
        Args:
            message_id (int): Message ID
            user_id (int): User ID (must be sender or receiver)
            
        Returns:
            True if successful, False otherwise
        """
        try:
            from sqlalchemy import or_
            
            message = db.session.query(Message).filter(
                Message.message_id == message_id,
                or_(Message.sender_id == user_id, Message.receiver_id == user_id)
            ).first()
            
            if message:
                message.delete()
                return True
            return False
        except Exception as e:
            print(f"Error deleting message: {str(e)}")
            return False
    
    def get_recent_messages(self, limit: int = 10) -> List[Message]:
        """
        Get recent messages across all users.
        
        Args:
            limit (int): Maximum number of messages to return
            
        Returns:
            List of recent messages
        """
        try:
            return db.session.query(Message).filter(
                Message.status != MessageStatus.DELETED
            ).order_by(Message.created_at.desc()).limit(limit).all()
        except Exception as e:
            print(f"Error getting recent messages: {str(e)}")
            return []

    def get_user_conversations(self, user_id: int) -> List[dict]:
        """
        Get conversations for a user grouped by counterpart (other participant).

        Returns a list of dicts: {
            'counterpart_id': int,
            'counterpart': User or None,
            'last_message': Message,
            'unread_count': int
        }
        """
        try:
            msgs = db.session.query(Message).filter(
                (Message.receiver_id == user_id) | (Message.sender_id == user_id),
                Message.status != MessageStatus.DELETED
            ).order_by(Message.created_at.desc()).all()

            conv_map = {}
            from data_access.user_data_access import UserDataAccess
            udao = UserDataAccess()

            for m in msgs:
                counterpart_id = m.sender_id if m.receiver_id == user_id else m.receiver_id
                if counterpart_id not in conv_map:
                    # last_message is first encountered (msgs ordered desc)
                    unread_count = db.session.query(func.count(Message.message_id)).filter(
                        Message.receiver_id == user_id,
                        Message.sender_id == counterpart_id,
                        Message.status == MessageStatus.UNREAD
                    ).scalar()

                    conv_map[counterpart_id] = {
                        'counterpart_id': counterpart_id,
                        'counterpart': udao.get_by_id(counterpart_id),
                        'last_message': m,
                        'unread_count': int(unread_count or 0)
                    }

            # Return list ordered by last_message.created_at desc
            convs = sorted(conv_map.values(), key=lambda c: c['last_message'].created_at, reverse=True)
            return convs
        except Exception as e:
            print(f"Error getting conversations: {str(e)}")
            return []

    def get_unread_counts_by_counterpart(self, user_id: int) -> Dict[int, int]:
        """
        Return a mapping of counterpart_user_id -> unread_count for messages where
        the current user is the receiver.
        """
        try:
            results = db.session.query(
                Message.sender_id.label('counterpart_id'),
                func.count(Message.message_id).label('unread_count')
            ).filter(
                Message.receiver_id == user_id,
                Message.status == MessageStatus.UNREAD
            ).group_by(Message.sender_id).all()

            return {row.counterpart_id: int(row.unread_count) for row in results}
        except Exception as e:
            print(f"Error getting unread counts by counterpart: {str(e)}")
            return {}
