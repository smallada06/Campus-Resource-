"""
Admin controller for the Campus Resource Hub application.

This module handles administrative routes including user management,
resource oversight, system statistics, and admin dashboard.

Author: AiDD 2025
Date: October 28, 2025
"""

from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user
from datetime import datetime, timedelta
from models.user import User, UserRole
from models.resource import Resource, ResourceStatus
from models.booking import Booking, BookingStatus
from data_access.user_data_access import UserDataAccess
from data_access.resource_data_access import ResourceDataAccess
from data_access.booking_data_access import BookingDataAccess
from utils.decorators import role_required
from forms import AdminUserForm

# Create blueprint
admin_bp = Blueprint('admin', __name__)

# Initialize data access
user_da = UserDataAccess()
resource_da = ResourceDataAccess()
booking_da = BookingDataAccess()


@admin_bp.route('/dashboard')
@login_required
@role_required([UserRole.ADMIN, UserRole.STAFF])
def dashboard():
    """Display admin dashboard."""
    # Get statistics
    total_users = user_da.count_users()
    total_resources = resource_da.count_resources()
    total_bookings = booking_da.count_bookings()
    pending_bookings = booking_da.count_pending_bookings()
    
    # Recent activity
    recent_bookings = booking_da.get_recent_bookings(limit=5)
    recent_users = user_da.get_recent_users(limit=5)
    
    # Usage statistics
    today = datetime.now()
    week_ago = today - timedelta(days=7)
    bookings_this_week = booking_da.count_bookings_in_period(week_ago, today)
    
    stats = {
        'total_users': total_users,
        'total_resources': total_resources,
        'total_bookings': total_bookings,
        'pending_bookings': pending_bookings,
        'bookings_this_week': bookings_this_week,
        'recent_bookings': recent_bookings,
        'recent_users': recent_users
    }
    
    return render_template('admin/dashboard.html', title='Admin Dashboard', stats=stats)


@admin_bp.route('/users')
@login_required
@role_required([UserRole.ADMIN])
def users():
    """Manage users."""
    page = request.args.get('page', 1, type=int)
    per_page = 20
    search_query = request.args.get('q', '').strip()
    role_filter = request.args.get('role', '').strip()
    
    # Get users with pagination
    users_data = user_da.get_users_paginated(
        page=page,
        per_page=per_page,
        search_query=search_query,
        role_filter=role_filter
    )
    
    return render_template('admin/users.html', 
                         title='Manage Users',
                         users=users_data['users'],
                         pagination=users_data['pagination'],
                         search_query=search_query,
                         role_filter=role_filter,
                         user_roles=UserRole)


@admin_bp.route('/users/<int:user_id>/edit', methods=['GET', 'POST'])
@login_required
@role_required([UserRole.ADMIN])
def edit_user(user_id):
    """Edit user details."""
    user = user_da.get_by_id(user_id)
    if not user:
        flash('User not found.', 'error')
        return redirect(url_for('admin.users'))
    
    form = AdminUserForm(obj=user)
    
    if form.validate_on_submit():
        role = UserRole(form.role.data)
        is_active = form.is_active.data
        
        success = user_da.update(user_id, role=role, is_active=is_active)
        
        if success:
            flash(f'User {user.name} updated successfully!', 'success')
            return redirect(url_for('admin.users'))
        else:
            flash('Failed to update user.', 'error')
    
    return render_template('admin/edit_user.html', 
                         title='Edit User', 
                         form=form, 
                         user=user)


@admin_bp.route('/users/<int:user_id>/toggle-status', methods=['POST'])
@login_required
@role_required([UserRole.ADMIN])
def toggle_user_status(user_id):
    """Toggle user active status."""
    user = user_da.get_by_id(user_id)
    if not user:
        flash('User not found.', 'error')
        return redirect(url_for('admin.users'))
    
    if user.user_id == current_user.user_id:
        flash('Cannot deactivate your own account.', 'error')
        return redirect(url_for('admin.users'))
    
    new_status = not user.is_active
    success = user_da.update(user_id, is_active=new_status)
    
    if success:
        status_text = 'activated' if new_status else 'deactivated'
        flash(f'User {user.name} {status_text} successfully!', 'success')
    else:
        flash('Failed to update user status.', 'error')
    
    return redirect(url_for('admin.users'))


@admin_bp.route('/resources')
@login_required
@role_required([UserRole.ADMIN, UserRole.STAFF])
def resources():
    """Manage resources."""
    page = request.args.get('page', 1, type=int)
    per_page = 20
    search_query = request.args.get('q', '').strip()
    
    # Get resources with pagination
    resources_data = resource_da.get_resources_paginated(
        page=page,
        per_page=per_page,
        search_query=search_query
    )
    
    return render_template('admin/resources.html', 
                         title='Manage Resources',
                         resources=resources_data['resources'],
                         pagination=resources_data['pagination'],
                         search_query=search_query,
                         resource_statuses=ResourceStatus)


@admin_bp.route('/resources/<int:resource_id>/toggle-status', methods=['POST'])
@login_required
@role_required([UserRole.ADMIN, UserRole.STAFF])
def toggle_resource_status(resource_id):
    """Toggle resource active status."""
    resource = resource_da.get_by_id(resource_id)
    if not resource:
        flash('Resource not found.', 'error')
        return redirect(url_for('admin.resources'))
    
    from models.resource import ResourceStatus
    new_status = ResourceStatus.INACTIVE if resource.status == ResourceStatus.ACTIVE else ResourceStatus.ACTIVE
    
    success = resource_da.update_status(resource_id, new_status)
    
    if success:
        status_text = 'activated' if new_status == ResourceStatus.ACTIVE else 'deactivated'
        flash(f'Resource {resource.name} {status_text} successfully!', 'success')
    else:
        flash('Failed to update resource status.', 'error')
    
    return redirect(url_for('admin.resources'))


@admin_bp.route('/resources/<int:resource_id>/set-status', methods=['POST'])
@login_required
@role_required([UserRole.ADMIN, UserRole.STAFF])
def set_resource_status(resource_id):
    """Set resource lifecycle status (draft/published/maintenance/archived)."""
    resource = resource_da.get_by_id(resource_id)
    if not resource:
        flash('Resource not found.', 'error')
        return redirect(url_for('admin.resources'))

    status_str = request.form.get('lifecycle_status', '').strip()
    if not status_str:
        flash('No status provided.', 'error')
        return redirect(url_for('admin.resources'))

    from models.resource import ResourceStatus
    try:
        new_status = ResourceStatus[status_str]
    except Exception:
        flash('Invalid status provided.', 'error')
        return redirect(url_for('admin.resources'))

    success = resource_da.update_status(resource_id, new_status)
    if success:
        flash(f'Resource "{resource.title}" status updated to {new_status.name}.', 'success')
    else:
        flash('Failed to update resource status.', 'error')

    return redirect(url_for('admin.resources'))


@admin_bp.route('/bookings')
@login_required
@role_required([UserRole.ADMIN, UserRole.STAFF])
def bookings():
    """Manage bookings."""
    page = request.args.get('page', 1, type=int)
    per_page = 20
    status_filter = request.args.get('status', '').strip()
    
    # Get bookings with pagination
    bookings_data = booking_da.get_bookings_paginated(
        page=page,
        per_page=per_page,
        status_filter=status_filter
    )
    
    return render_template('admin/bookings.html', 
                         title='Manage Bookings',
                         bookings=bookings_data['bookings'],
                         pagination=bookings_data['pagination'],
                         status_filter=status_filter,
                         booking_statuses=BookingStatus)


@admin_bp.route('/reports')
@login_required
@role_required([UserRole.ADMIN])
def reports():
    """Generate system reports."""
    # Usage reports
    today = datetime.now()
    last_month = today - timedelta(days=30)
    
    # Resource usage statistics
    popular_resources = resource_da.get_most_booked_resources(limit=10)
    booking_trends = booking_da.get_booking_trends(last_month, today)
    user_activity = user_da.get_user_activity_stats(last_month, today)
    
    # Redirect reports to the consolidated analytics view to avoid duplicate pages
    return redirect(url_for('admin.analytics'))


@admin_bp.route('/analytics')
@login_required
@role_required([UserRole.ADMIN, UserRole.STAFF])
def analytics():
    """Render admin analytics dashboard with charts."""
    return render_template('admin/analytics.html', title='Analytics')


@admin_bp.route('/analytics/data')
@login_required
@role_required([UserRole.ADMIN, UserRole.STAFF])
def analytics_data():
    """Return JSON data for analytics charts in the shape the frontend expects."""
    from models.booking import Booking, BookingStatus
    from models.resource import Resource
    from models.review import Review, ReviewStatus
    from sqlalchemy import func
    from database import db
    import datetime

    # Bookings timeseries for last 30 days
    today = datetime.date.today()
    start_date = today - datetime.timedelta(days=29)

    # Compare against stored enum names (DB stores enum names like 'APPROVED')
    cancelled_name = BookingStatus.CANCELLED.name

    date_col = func.strftime('%Y-%m-%d', Booking.start_datetime)
    # Compare date strings to avoid datetime-vs-date mismatches in SQLite
    bookings_q = db.session.query(date_col.label('date'), func.count(Booking.booking_id).label('count'))\
        .filter(date_col >= start_date.isoformat(), Booking.status != cancelled_name)\
        .group_by('date')\
        .order_by('date')\
        .all()

    dates = [(start_date + datetime.timedelta(days=i)).isoformat() for i in range(30)]
    counts_map = {r.date: r.count for r in bookings_q}
    bookings_values = [counts_map.get(d, 0) for d in dates]

    # Top booked resources (by number of non-cancelled bookings)
    top_q = db.session.query(Resource.title, func.count(Booking.booking_id).label('count'))\
        .join(Booking, Booking.resource_id == Resource.resource_id)\
        .filter(Booking.status != cancelled_name)\
        .group_by(Resource.resource_id)\
        .order_by(func.count(Booking.booking_id).desc())\
        .limit(10).all()
    top_labels = [t[0] for t in top_q]
    top_values = [t[1] for t in top_q]

    # Average ratings for top resources (by average rating)
    active_review_name = ReviewStatus.ACTIVE.name
    rating_q = db.session.query(Resource.title, func.avg(Review.rating).label('avg'))\
        .join(Review, Review.resource_id == Resource.resource_id)\
        .filter(Review.status == active_review_name)\
        .group_by(Resource.resource_id)\
        .order_by(func.avg(Review.rating).desc())\
        .limit(10).all()
    rating_labels = [r[0] for r in rating_q]
    rating_values = [round(float(r[1] or 0), 1) for r in rating_q]

    # Resources by department
    dept_q = db.session.query(Resource.department, func.count(Resource.resource_id).label('count'))\
        .group_by(Resource.department).all()
    dept_labels = [d[0] or 'Unknown' for d in dept_q]
    dept_values = [d[1] for d in dept_q]

    return jsonify({
        'bookings': {'labels': dates, 'values': bookings_values},
        'top_resources': {'labels': top_labels, 'values': top_values},
        'rating': {'labels': rating_labels, 'values': rating_values},
        'departments': {'labels': dept_labels, 'values': dept_values}
    })


@admin_bp.route('/settings')
@login_required
@role_required([UserRole.ADMIN])
def settings():
    """System settings."""
    return render_template('admin/settings.html', title='System Settings')
