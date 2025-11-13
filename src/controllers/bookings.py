"""
Bookings controller for the Campus Resource Hub application.

This module handles booking-related routes including creating bookings,
managing approval workflow, and viewing booking history.

Author: AiDD 2025
Date: October 28, 2025
"""

from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user
from datetime import datetime, timedelta
from models.booking import Booking, BookingStatus
from models.resource import Resource
from models.user import UserRole
from data_access.booking_data_access import BookingDataAccess
from data_access.resource_data_access import ResourceDataAccess
from utils.decorators import role_required
from forms import BookingForm
from forms import ScheduleClassForm
from services.email_service import send_email_notification
from data_access.user_data_access import UserDataAccess
from data_access.notification_data_access import NotificationDataAccess
from models.notification import NotificationType
from flask import make_response, abort
from datetime import timezone

# Create blueprint
bookings_bp = Blueprint('bookings', __name__)

# Initialize data access
booking_da = BookingDataAccess()
resource_da = ResourceDataAccess()
user_da = UserDataAccess()
notif_da = NotificationDataAccess()


@bookings_bp.route('/')
@login_required
def index():
    """Display bookings listing."""
    # Get user's bookings
    user_bookings = booking_da.get_user_bookings(current_user.user_id)
    
    # If user is staff/admin, also show pending approvals
    pending_bookings = []
    if current_user.role in [UserRole.STAFF, UserRole.ADMIN]:
        pending_bookings = booking_da.get_pending_bookings()
    
    return render_template('bookings/index.html', 
                         title='Bookings',
                         user_bookings=user_bookings,
                         pending_bookings=pending_bookings)


@bookings_bp.route('/create/<int:resource_id>', methods=['GET', 'POST'])
@login_required
def create(resource_id):
    """Create a new booking for a resource."""
    # Get the resource
    resource = resource_da.get_by_id(resource_id)
    if not resource:
        flash('Resource not found.', 'error')
        return redirect(url_for('resources.index'))
    
    form = BookingForm()
    form.resource_id.data = resource_id
    
    if request.method == 'POST':
        print(f"DEBUG: Form data received: {request.form}")
        print(f"DEBUG: Form validation result: {form.validate_on_submit()}")
        print(f"DEBUG: Form errors: {form.errors}")
        
    if form.validate_on_submit():
        start_time = form.start_time.data
        end_time = form.end_time.data
        purpose = form.purpose.data.strip()
        attendees = form.attendees.data
        
        # Check if resource is available
        conflicts = booking_da.check_availability(resource_id, start_time, end_time)
        if conflicts:
            flash('Resource is not available during the selected time.', 'error')
            return render_template('bookings/create.html', 
                                 title='Create Booking', 
                                 form=form, 
                                 resource=resource)
        
        # Check capacity
        if attendees > resource.capacity:
            flash(f'Number of attendees ({attendees}) exceeds resource capacity ({resource.capacity}).', 'error')
            return render_template('bookings/create.html', 
                                 title='Create Booking', 
                                 form=form, 
                                 resource=resource)
        
        # Create booking
        booking = booking_da.create_booking(
            requester_id=current_user.user_id,
            resource_id=resource_id,
            start_time=start_time,
            end_time=end_time,
            purpose=purpose,
            attendees=attendees
        )
        
        if booking:
            flash('Booking request submitted successfully!', 'success')
            return redirect(url_for('bookings.detail', booking_id=booking.booking_id))
        else:
            flash('Failed to create booking. Please try again.', 'error')
    
    return render_template('bookings/create.html', 
                         title='Create Booking', 
                         form=form, 
                         resource=resource)


@bookings_bp.route('/schedule-class', methods=['GET', 'POST'])
@login_required
@role_required([UserRole.STAFF, UserRole.ADMIN])
def schedule_class():
    """Staff feature: schedule a class (auto-approved)"""
    form = ScheduleClassForm()
    # Populate resources choices
    resources = resource_da.get_all_resources()
    form.resource_id.choices = [(r.resource_id, f"{r.title} — {r.location}") for r in resources]

    if form.validate_on_submit():
        # Build occurrences list
        start = form.start_time.data
        end = form.end_time.data
        recurrence = form.recurrence.data
        occurrences = []
        if recurrence == 'none':
            occurrences = [(start, end)]
        else:
            # Simple recurrence generation up to end date or count
            cur_start = start
            cur_end = end
            if form.recurrence_end_date.data:
                end_by = form.recurrence_end_date.data
                while cur_start <= end_by:
                    occurrences.append((cur_start, cur_end))
                    if recurrence == 'daily':
                        cur_start = cur_start + timedelta(days=1)
                        cur_end = cur_end + timedelta(days=1)
                    elif recurrence == 'weekly':
                        cur_start = cur_start + timedelta(weeks=1)
                        cur_end = cur_end + timedelta(weeks=1)
                    else:
                        # monthly - naive add 30 days
                        cur_start = cur_start + timedelta(days=30)
                        cur_end = cur_end + timedelta(days=30)
            else:
                count = form.recurrence_count.data or 1
                for i in range(count):
                    occurrences.append((cur_start, cur_end))
                    if recurrence == 'daily':
                        cur_start = cur_start + timedelta(days=1)
                        cur_end = cur_end + timedelta(days=1)
                    elif recurrence == 'weekly':
                        cur_start = cur_start + timedelta(weeks=1)
                        cur_end = cur_end + timedelta(weeks=1)
                    else:
                        cur_start = cur_start + timedelta(days=30)
                        cur_end = cur_end + timedelta(days=30)

        # Conflict check for any occurrence
        resource_id = form.resource_id.data
        resource_obj = resource_da.get_by_id(resource_id)
        conflict_details = []
        for s, e in occurrences:
            conflicts = booking_da.check_availability(resource_id, s, e)
            if conflicts:
                # Build detailed conflict description for this occurrence
                detail = {
                    'occurrence_start': s,
                    'occurrence_end': e,
                    'resource_title': resource_obj.title if resource_obj else 'Resource',
                    'conflicts': []
                }
                for c in conflicts:
                    detail['conflicts'].append({
                        'booking_id': c.booking_id,
                        'start': c.start_datetime,
                        'end': c.end_datetime,
                        'requester': getattr(c, 'requester', None).name if getattr(c, 'requester', None) else getattr(c, 'requester_id', None)
                    })
                conflict_details.append(detail)

        if conflict_details:
            # Present detailed conflict information back to the user for correction
            flash('One or more occurrences conflict with existing bookings. See details below.', 'error')
            return render_template('bookings/schedule_class.html', title='Schedule Class', form=form, conflict_details=conflict_details)

        # Create bookings and auto-approve
        created_bookings = []
        for s, e in occurrences:
            booking = booking_da.create_booking(
                requester_id=current_user.user_id,
                resource_id=resource_id,
                start_time=s,
                end_time=e,
                purpose=f"Class {form.class_name.data}",
                attendees=0,
                class_name=form.class_name.data
            )
            if booking:
                # Auto-approve
                booking_da.update_status(booking.booking_id, BookingStatus.APPROVED, current_user.user_id)
                created_bookings.append(booking)
                # Notify the staff requester with a booking confirmation notification
                try:
                    notif_da.create_notification(
                        user_id=current_user.user_id,
                        notif_type=NotificationType.BOOKING_CONFIRMED,
                        related_booking_id=booking.booking_id,
                        related_resource_id=booking.resource_id,
                        payload=f'Class {form.class_name.data} scheduled (Booking {booking.booking_id}) at {booking.start_datetime}'
                    )
                except Exception as e:
                    print(f"ERROR: failed to create booking confirmation notification for user {current_user.email if getattr(current_user, 'email', None) else current_user.user_id}: {e}")
                    import traceback
                    traceback.print_exc()

        # Notify enrolled students
        # Find students with matching student_class
        students = user_da.find_by_filter(lambda q: q.filter_by(student_class=form.class_name.data))
        for b in created_bookings:
            for s in students:
                try:
                    # create system message
                    from models.message import Message
                    try:
                        Message.create_system_message(
                            receiver_id=s.user_id,
                            subject=f'Class Scheduled: Class {form.class_name.data}',
                            content=f"Your class (Class {form.class_name.data}) has been scheduled at {b.start_datetime} in {b.resource.title if b.resource else 'the selected resource'}."
                        )
                    except Exception as e:
                        print(f"ERROR: failed to create system message for user {getattr(s, 'email', s.user_id)}: {e}")
                        import traceback
                        traceback.print_exc()
                    # also create a notification record
                    try:
                        notif_da.create_notification(
                            user_id=s.user_id,
                            notif_type=NotificationType.CLASS_SCHEDULED,
                            related_booking_id=b.booking_id,
                            related_resource_id=b.resource_id,
                            payload=f'Class {form.class_name.data} scheduled at {b.start_datetime}'
                        )
                    except Exception as e:
                        print(f"ERROR: failed to create notification for user {getattr(s, 'email', s.user_id)}: {e}")
                        import traceback
                        traceback.print_exc()
                except Exception as e:
                    print(f"ERROR: unexpected failure while notifying user {getattr(s, 'email', s.user_id)}: {e}")
                    import traceback
                    traceback.print_exc()

        flash('Class scheduled and students notified.', 'success')
        # Instead of redirecting, render the schedule page with an inline summary of created bookings
        return render_template('bookings/schedule_class.html', title='Schedule Class', form=ScheduleClassForm(), created_bookings=created_bookings)

    return render_template('bookings/schedule_class.html', title='Schedule Class', form=form)


@bookings_bp.route('/scheduled-classes')
@login_required
@role_required([UserRole.STAFF, UserRole.ADMIN])
def scheduled_classes():
    """List classes scheduled by the current staff member."""
    # Find bookings created by this staff that have class_name set
    all_bookings = booking_da.get_user_bookings(current_user.user_id)
    scheduled = [b for b in all_bookings if b.class_name]
    return render_template('bookings/scheduled_classes.html', title='Scheduled Classes', scheduled=scheduled)


@bookings_bp.route('/<int:booking_id>/cancel_series', methods=['POST'])
@login_required
@role_required([UserRole.STAFF, UserRole.ADMIN])
def cancel_series(booking_id):
    """Cancel the entire series for bookings with the same class_name and requester."""
    booking = booking_da.get_by_id(booking_id)
    if not booking or not booking.class_name:
        flash('Booking not found or not a class booking.', 'error')
        return redirect(url_for('bookings.scheduled_classes'))

    # Find all bookings by this requester for the same class_name starting at or after this booking
    others = booking_da.session.query(Booking).filter(
        Booking.requester_id == booking.requester_id,
        Booking.class_name == booking.class_name,
        Booking.start_datetime >= booking.start_datetime
    ).all()

    for b in others:
        booking_da.update_status(b.booking_id, BookingStatus.CANCELLED, booking.requester_id)
        # notify students (simplified)
        try:
            from models.message import Message
            students = user_da.find_by_filter(lambda q: q.filter_by(student_class=b.class_name))
            for s in students:
                Message.create_system_message(
                    receiver_id=s.user_id,
                    subject=f'Class Cancelled: Class {b.class_name}',
                    content=f'The scheduled class on {b.start_datetime} at {b.resource.title if b.resource else "the resource"} has been cancelled.'
                )
                try:
                    notif_da.create_notification(
                        user_id=s.user_id,
                        notif_type=NotificationType.CLASS_CANCELLED,
                        related_booking_id=b.booking_id,
                        related_resource_id=b.resource_id,
                        payload=f'Class {b.class_name} cancelled on {b.start_datetime}'
                    )
                except Exception:
                    pass
        except Exception:
            pass

    flash('Series cancelled and students notified.', 'success')
    return redirect(url_for('bookings.scheduled_classes'))


@bookings_bp.route('/my-bookings')
@login_required
def my_bookings():
    """Display current user's bookings."""
    bookings = booking_da.get_user_bookings(current_user.user_id)
    
    # Separate by status
    upcoming = [b for b in bookings if b.status == BookingStatus.APPROVED and b.start_datetime > datetime.now()]
    past = [b for b in bookings if b.status == BookingStatus.APPROVED and b.end_datetime < datetime.now()]
    pending = [b for b in bookings if b.status == BookingStatus.PENDING]
    rejected = [b for b in bookings if b.status == BookingStatus.REJECTED]
    
    return render_template('bookings/my_bookings.html', 
                         title='My Bookings',
                         upcoming=upcoming,
                         past=past,
                         pending=pending,
                         rejected=rejected,
                         now=datetime.now(),
                         timedelta=timedelta)



@bookings_bp.route('/<int:booking_id>/download-ics')
def download_ics(booking_id):
    """Return an iCalendar (.ics) file for the given booking.

    Public: no access restriction so anyone may download the .ics file.
    """
    booking = booking_da.get_by_id(booking_id)
    if not booking:
        abort(404)


    # Build ICS content
    def _fmt(dt):
        # ensure UTC Z format
        if dt is None:
            return ''
        if dt.tzinfo is None:
            dt_utc = dt.replace(tzinfo=timezone.utc)
        else:
            dt_utc = dt.astimezone(timezone.utc)
        return dt_utc.strftime('%Y%m%dT%H%M%SZ')

    uid = f"booking-{booking.booking_id}@campus-resource-hub"
    dtstamp = _fmt(datetime.utcnow())
    dtstart = _fmt(booking.start_datetime)
    dtend = _fmt(booking.end_datetime)
    summary = booking.resource.title if getattr(booking, 'resource', None) else f'Booking {booking.booking_id}'
    location = booking.resource.location if getattr(booking, 'resource', None) else ''
    description = booking.purpose or ''
    organizer = ''
    try:
        requester = booking.requester
        if requester:
            organizer = f"MAILTO:{requester.email}"
    except Exception:
        organizer = ''

    ics_lines = [
        'BEGIN:VCALENDAR',
        'VERSION:2.0',
        'PRODID:-//Campus Resource Hub//EN',
        'CALSCALE:GREGORIAN',
        'BEGIN:VEVENT',
        f'UID:{uid}',
        f'DTSTAMP:{dtstamp}',
        f'DTSTART:{dtstart}',
        f'DTEND:{dtend}',
        f'SUMMARY:{summary}',
        f'LOCATION:{location}',
        f'DESCRIPTION:{description}',
    ]
    if organizer:
        ics_lines.append(f'ORGANIZER:{organizer}')
    ics_lines.append('END:VEVENT')
    ics_lines.append('END:VCALENDAR')

    ics_content = '\r\n'.join(ics_lines) + '\r\n'

    filename = f'booking-{booking.booking_id}.ics'
    resp = make_response(ics_content)
    resp.headers['Content-Type'] = 'text/calendar; charset=utf-8'
    resp.headers['Content-Disposition'] = f'attachment; filename="{filename}"'
    return resp


@bookings_bp.route('/<int:booking_id>/approve', methods=['POST'])
@login_required
@role_required([UserRole.STAFF, UserRole.ADMIN])
def approve(booking_id):
    """Approve a booking."""
    booking = booking_da.get_by_id(booking_id)
    if not booking:
        flash('Booking not found.', 'error')
        if request.referrer and 'admin/bookings' in request.referrer:
            return redirect(url_for('admin.bookings'))
        return redirect(url_for('bookings.my_bookings'))
    
    if booking.status != BookingStatus.PENDING:
        flash('Only pending bookings can be approved.', 'error')
        if request.referrer and 'admin/bookings' in request.referrer:
            return redirect(url_for('admin.bookings'))
        return redirect(url_for('bookings.my_bookings'))
    
    # Check for conflicts again
    conflicts = booking_da.check_availability(
        booking.resource_id, 
        booking.start_datetime, 
        booking.end_datetime,
        exclude_booking_id=booking_id
    )
    
    if conflicts:
        flash('Cannot approve booking due to scheduling conflicts.', 'error')
        if request.referrer and 'admin/bookings' in request.referrer:
            return redirect(url_for('admin.bookings'))
        return redirect(url_for('bookings.my_bookings'))
    
    success = booking_da.update_status(booking_id, BookingStatus.APPROVED, current_user.user_id)
    
    if success:
        flash('Booking approved successfully!', 'success')
    else:
        flash('Failed to approve booking.', 'error')
    
    # Check if this request came from admin panel
    if request.referrer and 'admin/bookings' in request.referrer:
        return redirect(url_for('admin.bookings'))
    return redirect(url_for('bookings.my_bookings'))


@bookings_bp.route('/<int:booking_id>/reject', methods=['POST'])
@login_required
@role_required([UserRole.STAFF, UserRole.ADMIN])
def reject(booking_id):
    """Reject a booking."""
    booking = booking_da.get_by_id(booking_id)
    if not booking:
        flash('Booking not found.', 'error')
        if request.referrer and 'admin/bookings' in request.referrer:
            return redirect(url_for('admin.bookings'))
        return redirect(url_for('bookings.my_bookings'))
    
    if booking.status != BookingStatus.PENDING:
        flash('Only pending bookings can be rejected.', 'error')
        if request.referrer and 'admin/bookings' in request.referrer:
            return redirect(url_for('admin.bookings'))
        return redirect(url_for('bookings.my_bookings'))
    
    reason = request.form.get('reason', '').strip()
    
    success = booking_da.update_status(
        booking_id, 
        BookingStatus.REJECTED, 
        current_user.user_id,
        rejection_reason=reason
    )
    
    if success:
        flash('Booking rejected successfully!', 'success')
    else:
        flash('Failed to reject booking.', 'error')
    
    # Check if this request came from admin panel
    if request.referrer and 'admin/bookings' in request.referrer:
        return redirect(url_for('admin.bookings'))
    return redirect(url_for('bookings.my_bookings'))


@bookings_bp.route('/<int:booking_id>')
@login_required
def detail(booking_id):
    """Display booking details."""
    booking = booking_da.get_by_id(booking_id)
    if not booking:
        flash('Booking not found.', 'error')
        return redirect(url_for('bookings.index'))
    
    # Check if user has permission to view this booking
    if (booking.requester_id != current_user.user_id and 
        current_user.role not in [UserRole.STAFF, UserRole.ADMIN]):
        flash('You do not have permission to view this booking.', 'error')
        return redirect(url_for('bookings.index'))
    
    return render_template('bookings/detail.html', 
                         title='Booking Details', 
                         booking=booking)


@bookings_bp.route('/<int:booking_id>/cancel', methods=['POST'])
@login_required
def cancel(booking_id):
    """Cancel a booking."""
    booking = booking_da.get_by_id(booking_id)
    if not booking:
        flash('Booking not found.', 'error')
        return redirect(url_for('bookings.index'))
    
    # Check if user owns the booking or is staff/admin
    if (booking.requester_id != current_user.user_id and 
        current_user.role not in [UserRole.STAFF, UserRole.ADMIN]):
        flash('You do not have permission to cancel this booking.', 'error')
        return redirect(url_for('bookings.index'))
    
    # Check if booking can be cancelled (not in the past)
    if booking.start_datetime <= datetime.now():
        flash('Cannot cancel a booking that has already started.', 'error')
        return redirect(url_for('bookings.detail', booking_id=booking_id))
    
    success = booking_da.update_status(booking_id, BookingStatus.CANCELLED, current_user.user_id)
    
    if success:
        flash('Booking cancelled successfully!', 'success')
    else:
        flash('Failed to cancel booking.', 'error')
    
    return redirect(url_for('bookings.my_bookings'))
