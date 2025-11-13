import pytest

from app import create_app, db
from data_access.user_data_access import UserDataAccess
from data_access.resource_data_access import ResourceDataAccess
from data_access.notification_data_access import NotificationDataAccess
from models.user import UserRole
from datetime import datetime, timedelta


@pytest.fixture
def app():
    app = create_app('testing')
    app.config['WTF_CSRF_ENABLED'] = False
    yield app


def test_notifications_flow(app):
    with app.app_context():
        db.create_all()
        user_da = UserDataAccess()
        resource_da = ResourceDataAccess()
        notif_da = NotificationDataAccess()

        staff = user_da.create_user(name='Flow Staff', email='flowstaff@example.com', password='pw', role=UserRole.STAFF, department='IT')
        student = user_da.create_user(name='Flow Student', email='flowstudent@example.com', password='pw', role=UserRole.STUDENT, department='CS', student_class='A')
        res = resource_da.create_resource(owner_id=staff.user_id, title='Flow Room', description='desc', category='LABORATORY', location='Room F', capacity=20)

        client = app.test_client()
        # login as staff and schedule class
        client.post('/auth/login', data={'email': staff.email, 'password': 'pw'}, follow_redirects=True)

        start = (datetime.utcnow() + timedelta(days=1)).replace(microsecond=0, second=0, minute=0)
        form = {
            'class_name': 'A',
            'resource_id': str(res.resource_id),
            'start_time': start.strftime('%Y-%m-%dT%H:%M'),
            'end_time': (start + timedelta(hours=1)).strftime('%Y-%m-%dT%H:%M'),
            'recurrence': 'none',
            'notes': 'flow test'
        }
        resp = client.post('/bookings/schedule-class', data=form, follow_redirects=True)
        assert resp.status_code == 200

        # login as student and check notifications endpoints
        client.get('/auth/logout', follow_redirects=True)
        client.post('/auth/login', data={'email': student.email, 'password': 'pw'}, follow_redirects=True)

        r = client.get('/notifications/unread-count')
        assert r.status_code == 200
        j = r.get_json()
        assert 'notifications' in j
        assert j['notifications'] >= 1

        # Get notifications page
        r2 = client.get('/notifications/')
        assert r2.status_code == 200
        html = r2.get_data(as_text=True)
        assert 'Class Scheduled' in html or 'Booking ID' in html

        # Mark all read
        r3 = client.post('/notifications/mark-all-read')
        assert r3.status_code == 200
        j3 = r3.get_json()
        assert j3.get('success') is True

        # Check unread count is zero now
        r4 = client.get('/notifications/unread-count')
        assert r4.status_code == 200
        assert r4.get_json().get('notifications') == 0
