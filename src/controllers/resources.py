"""
Resources controller for the Campus Resource Hub application.

This module handles resource-related routes including listing, viewing,
creating, editing, and managing campus resources.

Author: AiDD 2025
Date: October 28, 2025
"""

from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user
from datetime import datetime, timedelta
from models.resource import Resource, ResourceCategory, ResourceStatus, AvailabilityRule
from models.user import UserRole
from data_access.resource_data_access import ResourceDataAccess
from utils.decorators import role_required
from utils.pagination import paginate_query
from forms import ResourceForm, ResourceSearchForm

# Create blueprint
resources_bp = Blueprint('resources', __name__)

# Initialize data access
resource_da = ResourceDataAccess()


@resources_bp.route('/')
def index():
    """
    Display resources listing with search and filtering.
    
    Query parameters:
    - q: Search query
    - category: Resource category filter
    - location: Location filter
    - page: Page number for pagination
    - per_page: Items per page
    """
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 12, type=int)
    search_query = request.args.get('q', '').strip()
    category_filter = request.args.get('category')
    location_filter = request.args.get('location', '').strip()
    min_capacity = request.args.get('min_capacity', type=int)
    max_price = request.args.get('max_price', type=float)
    
    # Convert category string to enum
    category_enum = None
    if category_filter:
        try:
            category_enum = ResourceCategory(category_filter)
        except ValueError:
            category_enum = None
    
    sort = request.args.get('sort', 'newest')
    # Search resources
    if search_query or category_enum or location_filter or min_capacity or max_price:
        resources = resource_da.search_resources(
            query=search_query,
            category=category_enum,
            location=location_filter,
            min_capacity=min_capacity,
            max_price=max_price,
            sort=sort
        )
    else:
        # Treat both PUBLISHED and ACTIVE as visible/available states and apply sort
        try:
            resources = resource_da.get_resources_paginated(page=page, per_page=per_page, search_query=None, sort=sort)['resources']
        except Exception:
            resources = resource_da.get_all_resources()
    
    # Paginate results
    total = len(resources)
    start = (page - 1) * per_page
    end = start + per_page
    paginated_resources = resources[start:end]
    
    # Calculate pagination info
    total_pages = (total + per_page - 1) // per_page
    has_prev = page > 1
    has_next = page < total_pages
    
    return render_template('resources/index.html',
                         title='Resources',
                         resources=paginated_resources,
                         categories=ResourceCategory,
                         search_query=search_query,
                         category_filter=category_filter,
                         location_filter=location_filter,
                         min_capacity=min_capacity,
                         max_price=max_price,
                         pagination={
                             'page': page,
                             'per_page': per_page,
                             'total': total,
                             'pages': total_pages,
                             'has_prev': has_prev,
                             'has_next': has_next,
                             'prev_num': page - 1 if has_prev else None,
                             'next_num': page + 1 if has_next else None
                         })


@resources_bp.route('/<int:resource_id>')
def detail(resource_id):
    """
    Display detailed resource information.
    
    Args:
        resource_id (int): Resource ID
    """
    resource = resource_da.get_by_id(resource_id)
    
    # Consider both PUBLISHED and ACTIVE as available for viewing
    if not resource or resource.status not in (ResourceStatus.ACTIVE, ResourceStatus.PUBLISHED):
        flash('Resource not found or not available.', 'error')
        return redirect(url_for('resources.index'))
    
    # Get recent bookings (for availability preview)
    recent_bookings = resource.get_active_bookings()
    
    # Get reviews and calculate average rating
    from models.review import Review
    reviews = resource.reviews.order_by(Review.created_at.desc()).limit(5).all()
    all_reviews = resource.reviews.all()
    avg_rating = sum(r.rating for r in all_reviews) / len(all_reviews) if all_reviews else 0
    
    # Check if current user can manage this resource
    can_manage = (current_user.is_authenticated and 
                 current_user.can_manage_resource(resource))
    
    return render_template('resources/detail.html',
                         title=resource.title,
                         resource=resource,
                         recent_bookings=recent_bookings,
                         reviews=reviews,
                         avg_rating=avg_rating,
                         can_manage=can_manage)


@resources_bp.route('/create', methods=['GET', 'POST'])
@login_required
@role_required(UserRole.STAFF, UserRole.ADMIN)
def create():
    """
    Handle resource creation.
    
    GET: Display resource creation form
    POST: Process new resource creation
    """
    form = ResourceForm()
    
    if form.validate_on_submit():
        title = form.name.data.strip()
        description = form.description.data.strip()
        type_str = form.type.data
        location = form.location.data.strip()
        capacity = form.capacity.data
        hourly_rate = form.hourly_rate.data or 0.0
        availability_hours = form.availability_hours.data.strip() if form.availability_hours.data else None
        # Lifecycle status (optional)
        status_val = None
        if hasattr(form, 'status') and form.status.data:
            try:
                from models.resource import ResourceStatus
                status_val = ResourceStatus[form.status.data]
            except Exception:
                status_val = None
        
        # Convert type string to enum (use ResourceCategory)
        try:
            from models.resource import ResourceCategory
            resource_type = ResourceCategory(type_str)
        except ValueError:
            flash('Invalid resource type selected.', 'error')
            return render_template('resources/create.html',
                                 title='Create Resource',
                                 form=form)
        # Build kwargs and avoid passing explicit None so DB defaults apply
        create_kwargs = {
            'owner_id': current_user.user_id,
            'title': title,
            'description': description,
            'category': resource_type,
            'location': location,
            'capacity': capacity,
            'price_per_hour': hourly_rate,
            'department': current_user.department
        }
        if availability_hours:
            create_kwargs['availability_hours'] = availability_hours
        if status_val is not None:
            create_kwargs['status'] = status_val

        # Create resource
        # Sanity-check that the Resource table has the expected columns to avoid
        # surprising OperationalErrors when the DB schema is out-of-sync.
        try:
            table_cols = {c.name for c in Resource.__table__.columns}
        except Exception:
            table_cols = set()

        required_cols = {'title', 'description', 'category', 'location', 'capacity'}
        missing = required_cols - table_cols
        if missing:
            flash(f'Failed to create resource: missing DB columns {sorted(missing)}. Please run migrations or update the database schema.', 'error')
            return render_template('resources/create.html',
                                 title='Create Resource',
                                 form=form)

        try:
            resource = resource_da.create_resource(**create_kwargs)
        except Exception as e:
            import traceback
            traceback.print_exc()
            flash('Failed to create resource due to a server error. Check server logs for details.', 'error')
            return render_template('resources/create.html',
                                 title='Create Resource',
                                 form=form)
        
        if resource:
            flash(f'Resource "{title}" created successfully!', 'success')
            return redirect(url_for('resources.detail', resource_id=resource.resource_id))
        else:
            flash('Failed to create resource. Please try again.', 'error')
    
    return render_template('resources/create.html',
                         title='Create Resource',
                         form=form)


@resources_bp.route('/<int:resource_id>/edit', methods=['GET', 'POST'])
@login_required
def edit(resource_id):
    """
    Handle resource editing.
    
    Args:
        resource_id (int): Resource ID
    """
    resource = resource_da.get_by_id(resource_id)
    
    if not resource:
        flash('Resource not found.', 'error')
        return redirect(url_for('resources.index'))
    
    # Check permissions
    if not current_user.can_manage_resource(resource):
        flash('You do not have permission to edit this resource.', 'error')
        return redirect(url_for('resources.detail', resource_id=resource_id))
    
    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        description = request.form.get('description', '').strip()
        category_str = request.form.get('category', '')
        location = request.form.get('location', '').strip()
        capacity = request.form.get('capacity', 1, type=int)
        price_per_hour = request.form.get('price_per_hour', 0.0, type=float)
        requires_approval = request.form.get('requires_approval') == 'on'
        tags = request.form.get('tags', '').strip()
        
        # Validate required fields
        if not all([title, description, category_str, location]):
            flash('Please fill in all required fields.', 'error')
            return render_template('resources/edit.html',
                                 title='Edit Resource',
                                 resource=resource,
                                 categories=ResourceCategory)
        
        # Convert category string to enum
        try:
            category = ResourceCategory(category_str)
        except ValueError:
            flash('Invalid category selected.', 'error')
            return render_template('resources/edit.html',
                                 title='Edit Resource',
                                 resource=resource,
                                 categories=ResourceCategory)
        
        # Update resource
        updated_resource = resource_da.update(
            resource_id,
            title=title,
            description=description,
            category=category,
            location=location,
            capacity=capacity,
            price_per_hour=price_per_hour,
            requires_approval=requires_approval
        )
        
        if updated_resource:
            # Update tags if provided
            if tags:
                updated_resource.set_tags_list([tag.strip() for tag in tags.split(',')])
                updated_resource.save()
            
            flash(f'Resource "{title}" updated successfully!', 'success')
            return redirect(url_for('resources.detail', resource_id=resource_id))
        else:
            flash('Failed to update resource. Please try again.', 'error')
    
    return render_template('resources/edit.html',
                         title='Edit Resource',
                         resource=resource,
                         categories=ResourceCategory,
                         availability_rules=AvailabilityRule)


@resources_bp.route('/<int:resource_id>/delete', methods=['POST'])
@login_required
def delete(resource_id):
    """
    Handle resource deletion.
    
    Args:
        resource_id (int): Resource ID
    """
    resource = resource_da.get_by_id(resource_id)
    
    if not resource:
        flash('Resource not found.', 'error')
        return redirect(url_for('resources.index'))
    
    # Check permissions
    if not current_user.can_manage_resource(resource):
        flash('You do not have permission to delete this resource.', 'error')
        return redirect(url_for('resources.detail', resource_id=resource_id))
    
    # Check for active bookings
    active_bookings = resource.get_active_bookings()
    if active_bookings:
        flash('Cannot delete resource with active bookings. Please cancel bookings first.', 'error')
        return redirect(url_for('resources.detail', resource_id=resource_id))
    
    # Soft delete by setting status to archived
    success = resource_da.update(resource_id, status=ResourceStatus.ARCHIVED)
    
    if success:
        flash(f'Resource "{resource.title}" has been deleted.', 'success')
        return redirect(url_for('resources.index'))
    else:
        flash('Failed to delete resource. Please try again.', 'error')
        return redirect(url_for('resources.detail', resource_id=resource_id))


@resources_bp.route('/<int:resource_id>/toggle-status', methods=['POST'])
@login_required
@role_required(UserRole.ADMIN)
def toggle_status(resource_id):
    """
    Toggle resource active/inactive status.
    
    Args:
        resource_id (int): Resource ID
    """
    resource = resource_da.get_by_id(resource_id)
    
    if not resource:
        flash('Resource not found.', 'error')
        return redirect(url_for('resources.index'))
    
    # Toggle status
    new_status = (ResourceStatus.INACTIVE 
                 if resource.status == ResourceStatus.ACTIVE 
                 else ResourceStatus.ACTIVE)
    
    success = resource_da.update(resource_id, status=new_status)
    
    if success:
        status_text = 'activated' if new_status == ResourceStatus.ACTIVE else 'deactivated'
        flash(f'Resource "{resource.title}" has been {status_text}.', 'success')
    else:
        flash('Failed to update resource status.', 'error')
    
    return redirect(url_for('resources.detail', resource_id=resource_id))


@resources_bp.route('/api/availability/<int:resource_id>')
@login_required
def check_availability(resource_id):
    """
    API endpoint to check resource availability for a time period.
    
    Args:
        resource_id (int): Resource ID
        
    Query parameters:
    - start: Start datetime (ISO format)
    - end: End datetime (ISO format)
    """
    resource = resource_da.get_by_id(resource_id)
    
    if not resource:
        return jsonify({'error': 'Resource not found'}), 404
    
    start_str = request.args.get('start')
    end_str = request.args.get('end')
    
    if not start_str or not end_str:
        return jsonify({'error': 'Start and end times are required'}), 400
    
    try:
        start_datetime = datetime.fromisoformat(start_str)
        end_datetime = datetime.fromisoformat(end_str)
    except ValueError:
        return jsonify({'error': 'Invalid datetime format'}), 400
    
    # Check availability
    is_available = not resource.has_conflict(start_datetime, end_datetime)
    
    return jsonify({
        'available': is_available,
        'resource_id': resource_id,
        'start': start_str,
        'end': end_str
    })


@resources_bp.route('/my-resources')
@login_required
def my_resources():
    """Display resources owned by the current user."""
    resources = resource_da.find_by_owner(current_user.user_id)
    
    return render_template('resources/my_resources.html',
                         title='My Resources',
                         resources=resources)


# Error handlers for resources blueprint
@resources_bp.errorhandler(404)
def not_found_error(error):
    """Handle 404 errors in resource routes."""
    return render_template('errors/404.html'), 404


@resources_bp.errorhandler(500)
def internal_error(error):
    """Handle 500 errors in resource routes."""
    return render_template('errors/500.html'), 500


# Context processor for resources blueprint
@resources_bp.context_processor
def inject_resource_data():
    """Inject resource-related data into templates."""
    return {
        'resource_categories': ResourceCategory,
        'resource_statuses': ResourceStatus,
        'availability_rules': AvailabilityRule
    }
