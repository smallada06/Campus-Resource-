"""
Reviews controller for the Campus Resource Hub application.

This module handles review and rating functionality for resources.

Author: AiDD 2025
Date: October 28, 2025
"""

from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user
from datetime import datetime
from models.review import Review
from models.resource import Resource
from data_access.review_data_access import ReviewDataAccess
from data_access.resource_data_access import ResourceDataAccess
from data_access.booking_data_access import BookingDataAccess
from forms import ReviewForm

# Create blueprint
reviews_bp = Blueprint('reviews', __name__)

# Initialize data access
review_da = ReviewDataAccess()
resource_da = ResourceDataAccess()
booking_da = BookingDataAccess()


@reviews_bp.route('/create/<int:resource_id>', methods=['GET', 'POST'])
@login_required
def create(resource_id):
    """Create a review for a resource."""
    # Get the resource
    resource = resource_da.get_by_id(resource_id)
    if not resource:
        flash('Resource not found.', 'error')
        return redirect(url_for('resources.index'))
    
    # Allow any user to review a resource (no booking required)
    
    # Check if user has already reviewed this resource
    existing_review = review_da.get_user_resource_review(current_user.user_id, resource_id)
    if existing_review:
        flash('You have already reviewed this resource.', 'error')
        return redirect(url_for('resources.detail', resource_id=resource_id))
    
    form = ReviewForm()
    # Load existing reviews and stats to show on the page
    reviews = review_da.get_resource_reviews_paginated(resource_id=resource_id, page=1, per_page=10)
    stats = review_da.get_resource_rating_stats(resource_id)

    if form.validate_on_submit():
        rating = int(form.rating.data)
        comment = form.comment.data.strip()
        
        # Create review
        review = review_da.create_review(
            user_id=current_user.user_id,
            resource_id=resource_id,
            rating=rating,
            comment=comment
        )
        
        if review:
            flash('Review submitted successfully!', 'success')
            return redirect(url_for('reviews.create', resource_id=resource_id))
        else:
            flash('Failed to submit review. Please try again.', 'error')
    
    return render_template('reviews/create.html', 
                         title='Write Review', 
                         form=form, 
                         resource=resource,
                         reviews=reviews['reviews'],
                         pagination=reviews['pagination'],
                         stats=stats)


# Note: modal endpoints were removed — review UI uses the existing create page.


@reviews_bp.route('/<int:review_id>/edit', methods=['GET', 'POST'])
@login_required
def edit(review_id):
    """Edit a review."""
    review = review_da.get_by_id(review_id)
    if not review:
        flash('Review not found.', 'error')
        return redirect(url_for('resources.index'))
    
    # Check if user owns the review
    if review.reviewer_id != current_user.user_id:
        flash('You can only edit your own reviews.', 'error')
        return redirect(url_for('resources.detail', resource_id=review.resource_id))
    
    # Get the resource
    resource = resource_da.get_by_id(review.resource_id)
    
    form = ReviewForm(obj=review)
    form.rating.data = str(review.rating)  # Convert to string for SelectField
    
    if form.validate_on_submit():
        rating = int(form.rating.data)
        comment = form.comment.data.strip()
        
        success = review_da.update(review_id, rating=rating, comment=comment)
        
        if success:
            flash('Review updated successfully!', 'success')
            return redirect(url_for('resources.detail', resource_id=review.resource_id))
        else:
            flash('Failed to update review. Please try again.', 'error')
    
    return render_template('reviews/edit.html', 
                         title='Edit Review', 
                         form=form, 
                         review=review, 
                         resource=resource)


@reviews_bp.route('/<int:review_id>/delete', methods=['POST'])
@login_required
def delete(review_id):
    """Delete a review."""
    review = review_da.get_by_id(review_id)
    if not review:
        flash('Review not found.', 'error')
        return redirect(url_for('resources.index'))
    
    # Check if user owns the review
    if review.reviewer_id != current_user.user_id:
        flash('You can only delete your own reviews.', 'error')
        return redirect(url_for('resources.detail', resource_id=review.resource_id))
    
    resource_id = review.resource_id
    success = review_da.delete(review_id)
    
    if success:
        flash('Review deleted successfully!', 'success')
    else:
        flash('Failed to delete review. Please try again.', 'error')
    
    return redirect(url_for('resources.detail', resource_id=resource_id))


@reviews_bp.route('/my-reviews')
@login_required
def my_reviews():
    """Display current user's reviews."""
    reviews = review_da.get_user_reviews(current_user.user_id)
    return render_template('reviews/my_reviews.html', 
                         title='My Reviews', 
                         reviews=reviews)


@reviews_bp.route('/api/resource/<int:resource_id>/reviews')
def api_resource_reviews(resource_id):
    """API endpoint to get reviews for a resource."""
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    
    reviews_data = review_da.get_resource_reviews_paginated(
        resource_id=resource_id,
        page=page,
        per_page=per_page
    )
    
    return jsonify({
        'reviews': [review.to_dict() for review in reviews_data['reviews']],
        'pagination': reviews_data['pagination']
    })


@reviews_bp.route('/api/resource/<int:resource_id>/rating-stats')
def api_resource_rating_stats(resource_id):
    """API endpoint to get rating statistics for a resource."""
    stats = review_da.get_resource_rating_stats(resource_id)
    return jsonify(stats)
