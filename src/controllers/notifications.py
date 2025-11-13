"""
Notifications controller: unified notifications page and APIs
"""
from flask import Blueprint, render_template, request, jsonify, redirect, url_for, flash
from flask_login import login_required, current_user
from data_access.notification_data_access import NotificationDataAccess
from data_access.user_data_access import UserDataAccess
from models.notification import NotificationType

notifications_bp = Blueprint('notifications', __name__)

notif_da = NotificationDataAccess()
user_da = UserDataAccess()


@notifications_bp.route('/')
@login_required
def index():
    """Unified Notifications Page: show notifications relevant to current user."""
    # For now, show all notifications except those that are chat/system messages handled elsewhere
    notifications = notif_da.get_for_user(current_user.user_id)
    return render_template('notifications/index.html', title='Notifications', notifications=notifications)


@notifications_bp.route('/<int:notification_id>/mark-read', methods=['POST'])
@login_required
def mark_read(notification_id):
    success = notif_da.mark_as_read(notification_id)
    if not success:
        return jsonify({'success': False, 'message': 'Notification not found'}), 404
    return jsonify({'success': True})


@notifications_bp.route('/mark-all-read', methods=['POST'])
@login_required
def mark_all_read():
    count = notif_da.mark_all_as_read(current_user.user_id)
    return jsonify({'success': True, 'marked': count})


@notifications_bp.route('/unread-count')
@login_required
def unread_count():
    c = notif_da.unread_count(current_user.user_id)
    return jsonify({'notifications': c})
