"""Simple ICS generator for bookings.

Generates a basic iCalendar `.ics` file for a booking and returns the file path.
"""
import os
from datetime import datetime, timezone


def _ensure_ics_dir(app_root=None):
    base = app_root or os.getcwd()
    ics_dir = os.path.join(base, 'instance', 'ics')
    os.makedirs(ics_dir, exist_ok=True)
    return ics_dir


def _format_dt(dt):
    # Ensure UTC naive -> Z format
    if dt.tzinfo is None:
        dt_utc = dt.replace(tzinfo=timezone.utc)
    else:
        dt_utc = dt.astimezone(timezone.utc)
    return dt_utc.strftime('%Y%m%dT%H%M%SZ')


def generate_ics_for_booking(booking, user=None, app_root=None):
    """Create an .ics file for the booking and optionally attach recipient info.

    Returns the filesystem path of the created .ics file.
    """
    ics_dir = _ensure_ics_dir(app_root)
    filename = f'booking-{booking.booking_id}.ics'
    path = os.path.join(ics_dir, filename)

    uid = f'booking-{booking.booking_id}@campus.local'
    dtstamp = _format_dt(datetime.utcnow())
    dtstart = _format_dt(booking.start_datetime)
    dtend = _format_dt(booking.end_datetime)

    organizer = ''
    if user and getattr(user, 'email', None):
        organizer = f'ORGANIZER:MAILTO:{user.email}\n'

    summary = f'SUMMARY:Booking: {booking.resource.title if booking.resource else "Resource"}'
    description = f'DESCRIPTION:{booking.purpose or ""}'

    ical = (
        'BEGIN:VCALENDAR\n'
        'VERSION:2.0\n'
        'PRODID:-//Campus Resource Hub//EN\n'
        'BEGIN:VEVENT\n'
        f'UID:{uid}\n'
        f'DTSTAMP:{dtstamp}\n'
        f'DTSTART:{dtstart}\n'
        f'DTEND:{dtend}\n'
        f'{organizer}'
        f'{summary}\n'
        f'{description}\n'
        'END:VEVENT\n'
        'END:VCALENDAR\n'
    )

    with open(path, 'w', encoding='utf-8') as f:
        f.write(ical)

    return path
