"""
Booking data access layer for the Campus Resource Hub application.

This module provides data access methods for booking operations.
"""

from typing import List, Optional, Dict, Any
from datetime import datetime, date
from sqlalchemy import and_, or_
from database import db
from models.booking import Booking, BookingStatus
from models.resource import Resource
from models.user import User
from data_access import BaseDataAccess


class BookingDataAccess(BaseDataAccess):
    """Data access class for booking operations."""
    
    def __init__(self):
        super().__init__(Booking)
        self.session = db.session
    
    def create_booking(self, requester_id: int, resource_id: int, start_time: datetime, 
                      end_time: datetime, purpose: str, attendees: int, class_name: str = None) -> Optional[Booking]:
        """Create a new booking."""
        try:
            # Check for conflicts first
            conflicts = self.check_availability(resource_id, start_time, end_time)
            if conflicts:
                print(f"Booking conflicts found: {len(conflicts)} overlapping bookings")
                return None
            
            booking = Booking(
                resource_id=resource_id,
                requester_id=requester_id,
                start_datetime=start_time,
                end_datetime=end_time,
                purpose=purpose,
                class_name=class_name,
                attendees_count=attendees,
                status=BookingStatus.PENDING
            )
            
            self.session.add(booking)
            self.session.commit()
            # Generate ICS for requester so user has calendar invite locally
            try:
                from utils.ics import generate_ics_for_booking
                from models.user import User
                user = User.find_by_id(requester_id)
                if user:
                    generate_ics_for_booking(booking, user)
            except Exception:
                # Don't fail booking if ICS generation fails
                pass
            return booking
        except Exception as e:
            self.session.rollback()
            print(f"Error creating booking: {str(e)}")
            return None
    
    def get_user_bookings(self, user_id: int) -> List[Booking]:
        """Get all bookings for a specific user.

        Includes bookings requested by the user as well as class-scheduled
        bookings that match the user's `student_class` so staff-scheduled
        classes appear in students' "My Bookings".
        """
        from models.user import User
        user = User.find_by_id(user_id)
        bookings = []
        if user:
            # Bookings requested by the user
            bookings = self.find_by(requester_id=user_id)
            # Include class-scheduled bookings for the user's class
            if getattr(user, 'student_class', None):
                class_bookings = self.session.query(Booking).filter(
                    Booking.class_name == user.student_class,
                    Booking.status == BookingStatus.APPROVED
                ).all()
                # Merge unique bookings
                by_id = {b.booking_id: b for b in bookings}
                for b in class_bookings:
                    if b.booking_id not in by_id:
                        bookings.append(b)
        else:
            bookings = []
        return bookings
    
    def get_resource_bookings(self, resource_id: int) -> List[Booking]:
        """Get all bookings for a specific resource."""
        return self.find_by(resource_id=resource_id)
    
    def get_user_resource_bookings(self, user_id: int, resource_id: int) -> List[Booking]:
        """Get all bookings for a specific user and resource combination."""
        return self.session.query(Booking).filter(
            and_(
                Booking.requester_id == user_id,
                Booking.resource_id == resource_id,
                Booking.status == BookingStatus.APPROVED
            )
        ).all()
    
    def get_resource_bookings_for_date(self, resource_id: int, target_date: date) -> List[Booking]:
        """Get all bookings for a resource on a specific date."""
        start_of_day = datetime.combine(target_date, datetime.min.time())
        end_of_day = datetime.combine(target_date, datetime.max.time())
        
        return self.session.query(Booking).filter(
            and_(
                Booking.resource_id == resource_id,
                Booking.start_datetime >= start_of_day,
                Booking.start_datetime <= end_of_day,
                Booking.status.in_([BookingStatus.APPROVED, BookingStatus.PENDING])
            )
        ).all()
    
    def check_availability(self, resource_id: int, start_time: datetime, 
                          end_time: datetime, exclude_booking_id: Optional[int] = None) -> List[Booking]:
        """Check for booking conflicts in a time range."""
        from sqlalchemy.exc import OperationalError
        from sqlalchemy import text

        # Build base query
        def _run_query():
            q = self.session.query(Booking).filter(
                and_(
                    Booking.resource_id == resource_id,
                    Booking.status.in_([BookingStatus.APPROVED, BookingStatus.PENDING]),
                    or_(
                        # Overlap conditions
                        and_(Booking.start_datetime < end_time, Booking.end_datetime > start_time)
                    )
                )
            )
            if exclude_booking_id:
                q = q.filter(Booking.booking_id != exclude_booking_id)
            return q.all()

        try:
            return _run_query()
        except OperationalError as oe:
            # If class_name column missing on older DBs, attempt a runtime ALTER TABLE and retry once
            msg = str(oe).lower()
            if 'no such column' in msg and 'class_name' in msg:
                try:
                    self.session.execute(text('ALTER TABLE bookings ADD COLUMN class_name VARCHAR(50)'))
                    self.session.commit()
                except Exception:
                    self.session.rollback()
                    raise
                # Retry query
                return _run_query()
            raise
    
    def get_pending_bookings(self) -> List[Booking]:
        """Get all pending bookings."""
        return self.find_by(status=BookingStatus.PENDING)
    
    def get_recent_bookings(self, limit: int = 10) -> List[Booking]:
        """Get recent bookings ordered by creation date."""
        return self.session.query(Booking).order_by(
            Booking.created_at.desc()
        ).limit(limit).all()
    
    def update_status(self, booking_id: int, status: BookingStatus, 
                     approved_by: Optional[int] = None, 
                     rejection_reason: Optional[str] = None) -> bool:
        """Update booking status."""
        update_data = {'status': status}
        
        if approved_by:
            update_data['approved_by'] = approved_by
            update_data['approved_at'] = datetime.utcnow()
        
        if rejection_reason:
            update_data['rejection_reason'] = rejection_reason
        
        success = self.update(booking_id, **update_data)

        # If booking was approved, generate ICS and log/send to requester
        try:
            if success and status == BookingStatus.APPROVED:
                booking = self.get_by_id(booking_id)
                if booking:
                    from utils.ics import generate_ics_for_booking
                    from utils.email_logger import log_email
                    user = User.find_by_id(booking.requester_id)
                    ics_path = None
                    try:
                        ics_path = generate_ics_for_booking(booking, user)
                    except Exception:
                        ics_path = None

                    # Log to outbox (simulate sending)
                    try:
                        subject = f'Booking Approved: {booking.resource.title if booking.resource else "Resource"}'
                        body = f'Your booking ({booking.booking_id}) has been approved. See attached calendar invite.'
                        attachments = [ics_path] if ics_path else None
                        if user and getattr(user, 'email', None):
                            log_email(user.email, subject, body, attachments)
                    except Exception:
                        pass
        except Exception:
            pass

        return success
    
    def count_bookings(self) -> int:
        """Count total number of bookings."""
        return self.session.query(Booking).count()
    
    def count_pending_bookings(self) -> int:
        """Count pending bookings."""
        return self.session.query(Booking).filter(
            Booking.status == BookingStatus.PENDING
        ).count()
    
    def count_bookings_in_period(self, start_date: datetime, end_date: datetime) -> int:
        """Count bookings in a specific time period."""
        return self.session.query(Booking).filter(
            and_(
                Booking.created_at >= start_date,
                Booking.created_at <= end_date
            )
        ).count()

    def count_bookings_by_day(self, start_date: datetime.date, end_date: datetime.date) -> dict:
        """Return a dict mapping dates (date objects) to booking counts between start_date and end_date inclusive."""
        from datetime import timedelta

        # Initialize counts for each day in range
        day_counts = {}
        cur = start_date
        while cur <= end_date:
            day_counts[cur] = 0
            cur = cur + timedelta(days=1)

        # Query bookings in range
        start_dt = datetime.combine(start_date, datetime.min.time())
        end_dt = datetime.combine(end_date, datetime.max.time())
        bookings = self.session.query(Booking).filter(
            and_(Booking.created_at >= start_dt, Booking.created_at <= end_dt)
        ).all()

        for b in bookings:
            d = b.created_at.date()
            if d in day_counts:
                day_counts[d] += 1

        return day_counts
    
    def get_bookings_paginated(self, page: int = 1, per_page: int = 20, 
                              status_filter: Optional[str] = None) -> Dict[str, Any]:
        """Get paginated bookings with optional status filter."""
        query = self.session.query(Booking)
        
        if status_filter:
            try:
                status_enum = BookingStatus(status_filter)
                query = query.filter(Booking.status == status_enum)
            except ValueError:
                pass  # Invalid status filter, ignore
        
        # Order by creation date (newest first)
        query = query.order_by(Booking.created_at.desc())
        
        # Apply pagination
        offset = (page - 1) * per_page
        total = query.count()
        bookings = query.offset(offset).limit(per_page).all()
        
        # Calculate pagination metadata
        total_pages = (total + per_page - 1) // per_page
        has_prev = page > 1
        has_next = page < total_pages
        
        return {
            'bookings': bookings,
            'pagination': {
                'page': page,
                'per_page': per_page,
                'total': total,
                'pages': total_pages,
                'has_prev': has_prev,
                'has_next': has_next,
                'prev_num': page - 1 if has_prev else None,
                'next_num': page + 1 if has_next else None
            }
        }
    
    def get_booking_trends(self, start_date: datetime, end_date: datetime) -> Dict[str, Any]:
        """Get booking trends for reporting."""
        bookings = self.session.query(Booking).filter(
            and_(
                Booking.created_at >= start_date,
                Booking.created_at <= end_date
            )
        ).all()
        
        # Count by status
        status_counts = {}
        for status in BookingStatus:
            status_counts[status.value] = sum(1 for b in bookings if b.status == status)
        
        # Count by day (simplified)
        daily_counts = {}
        for booking in bookings:
            day_key = booking.created_at.date().isoformat()
            daily_counts[day_key] = daily_counts.get(day_key, 0) + 1
        
        return {
            'total_bookings': len(bookings),
            'status_breakdown': status_counts,
            'daily_counts': daily_counts,
            'period_start': start_date,
            'period_end': end_date
        }
