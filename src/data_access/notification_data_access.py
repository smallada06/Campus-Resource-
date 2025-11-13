"""
Notification data access layer.
"""
from typing import List
from database import db
from models.notification import Notification
from data_access import BaseDataAccess
from sqlalchemy.exc import OperationalError
from sqlalchemy import text


class NotificationDataAccess(BaseDataAccess):
    def __init__(self):
        super().__init__(Notification)
        self.session = db.session

    def get_for_user(self, user_id: int, only_unread: bool = False) -> List[Notification]:
        try:
            return Notification.find_for_user(user_id, only_unread=only_unread)
        except OperationalError as oe:
            # Attempt lightweight runtime migration for missing columns on older DBs
            msg = str(oe).lower()
            if 'no such column' in msg or 'no such table' in msg:
                try:
                    # Add commonly missing columns if table exists but column absent
                    # Use SQLAlchemy text() to execute raw SQL safely
                    # These ALTER statements are safe for SQLite (ADD COLUMN)
                    self.session.execute(text("ALTER TABLE notifications ADD COLUMN notif_type VARCHAR(50)"))
                    self.session.execute(text("ALTER TABLE notifications ADD COLUMN related_booking_id INTEGER"))
                    self.session.execute(text("ALTER TABLE notifications ADD COLUMN related_resource_id INTEGER"))
                    self.session.execute(text("ALTER TABLE notifications ADD COLUMN payload TEXT"))
                    self.session.execute(text("ALTER TABLE notifications ADD COLUMN is_read BOOLEAN DEFAULT 0"))
                    self.session.execute(text("ALTER TABLE notifications ADD COLUMN read_at DATETIME"))
                    self.session.commit()
                except Exception:
                    try:
                        self.session.rollback()
                    except Exception:
                        pass
            # Retry once
            return Notification.find_for_user(user_id, only_unread=only_unread)

    def create_notification(self, user_id: int, notif_type, related_booking_id=None, related_resource_id=None, payload=None):
        return Notification.create(user_id, notif_type, related_booking_id, related_resource_id, payload)

    def mark_as_read(self, notification_id: int):
        n = self.get_by_id(notification_id)
        if not n:
            return False
        n.mark_as_read()
        return True

    def mark_all_as_read(self, user_id: int):
        try:
            notifs = Notification.find_for_user(user_id, only_unread=True)
        except OperationalError:
            # Ensure columns exist and retry
            try:
                self.session.execute(text("ALTER TABLE notifications ADD COLUMN related_booking_id INTEGER"))
                self.session.execute(text("ALTER TABLE notifications ADD COLUMN related_resource_id INTEGER"))
                self.session.execute(text("ALTER TABLE notifications ADD COLUMN is_read BOOLEAN DEFAULT 0"))
                self.session.execute(text("ALTER TABLE notifications ADD COLUMN read_at DATETIME"))
                self.session.commit()
            except Exception:
                try:
                    self.session.rollback()
                except Exception:
                    pass
            notifs = Notification.find_for_user(user_id, only_unread=True)
        for n in notifs:
            n.mark_as_read()
        return len(notifs)

    def unread_count(self, user_id: int) -> int:
        try:
            return Notification.unread_count(user_id)
        except OperationalError as oe:
            msg = str(oe).lower()
            if 'no such column' in msg:
                try:
                    self.session.execute(text("ALTER TABLE notifications ADD COLUMN related_booking_id INTEGER"))
                    self.session.execute(text("ALTER TABLE notifications ADD COLUMN related_resource_id INTEGER"))
                    self.session.execute(text("ALTER TABLE notifications ADD COLUMN is_read BOOLEAN DEFAULT 0"))
                    self.session.commit()
                except Exception:
                    try:
                        self.session.rollback()
                    except Exception:
                        pass
            return Notification.unread_count(user_id)
