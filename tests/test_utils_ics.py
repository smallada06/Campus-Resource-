from datetime import datetime, timedelta

from src.utils import ics


class Dummy:
    def __init__(self, **kwargs):
        for k, v in kwargs.items():
            setattr(self, k, v)


def make_booking(with_requester=True):
    resource = Dummy(title='Room 101')
    requester = Dummy(email='alice@example.com') if with_requester else None
    now = datetime.utcnow()
    booking = Dummy(
        booking_id=42,
        resource=resource,
        start_datetime=now,
        end_datetime=now + timedelta(hours=1),
        purpose='Team meeting',
        requester=requester,
    )
    return booking


def test_generate_vevent_contains_expected_lines():
    b = make_booking()
    vevent = ics.generate_vevent(b)
    assert 'BEGIN:VEVENT' in vevent
    assert f'UID:booking-{b.booking_id}@campus.example' in vevent
    assert 'SUMMARY:Booking: Room 101' in vevent
    assert 'DESCRIPTION:Team meeting' in vevent
    assert 'ORGANIZER:MAILTO:alice@example.com' in vevent


def test_generate_ics_for_bookings_wraps_calendar():
    b1 = make_booking()
    b2 = make_booking()
    cal = ics.generate_ics_for_bookings([b1, b2])
    assert cal.startswith('BEGIN:VCALENDAR')
    assert cal.endswith('END:VCALENDAR')
    # should contain two VEVENTs
    assert cal.count('BEGIN:VEVENT') == 2


def test_generate_handles_missing_requester():
    b = make_booking(with_requester=False)
    vevent = ics.generate_vevent(b)
    # Organizer line present but empty email after MAILTO:
    assert 'ORGANIZER:MAILTO:' in vevent
