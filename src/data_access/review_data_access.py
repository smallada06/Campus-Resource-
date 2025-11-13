"""
Refrom typing import List, Optional, Dict, Any
from datetime import datetime
from sqlalchemy import and_, or_, func
from database import db
from models.review import Reviewdata access layer for the Campus Resource Hub application.

This module provides data access methods for review operations.
"""

from typing import List, Optional, Dict, Any
from datetime import datetime
from sqlalchemy import and_, or_, func
from database import db
from models.review import Review
from models.resource import Resource
from models.user import User
from data_access import BaseDataAccess


class ReviewDataAccess:
    """Data access class for review operations."""
    
    def __init__(self):
        # Simple session reference for query operations
        self.session = db.session
    
    def create_review(self, user_id: int, resource_id: int, rating: int, 
                     comment: str) -> Optional[Review]:
        """Create a new review."""
        review = Review(
            reviewer_id=user_id,
            resource_id=resource_id,
            rating=rating,
            comment=comment
        )
        
        return review.save()
    
    def get_user_reviews(self, user_id: int) -> List[Review]:
        """Get all reviews by a specific user."""
        return Review.query.filter_by(reviewer_id=user_id).all()
    
    def get_resource_reviews(self, resource_id: int) -> List[Review]:
        """Get all reviews for a specific resource."""
        return Review.query.filter_by(resource_id=resource_id).all()
    
    def get_average_rating(self, resource_id: int) -> float:
        """Get average rating for a resource."""
        try:
            from sqlalchemy import func
            result = db.session.query(func.avg(Review.rating)).filter_by(resource_id=resource_id).scalar()
            return float(result) if result else 0.0
        except Exception:
            return 0.0
    
    def get_review_stats(self, resource_id: int) -> dict:
        """Get review statistics for a resource."""
        try:
            from sqlalchemy import func
            reviews = self.get_resource_reviews(resource_id)
            total_reviews = len(reviews)
            
            if total_reviews == 0:
                return {
                    'total_reviews': 0,
                    'average_rating': 0.0,
                    'rating_distribution': {1: 0, 2: 0, 3: 0, 4: 0, 5: 0}
                }
            
            # Calculate rating distribution
            rating_dist = {1: 0, 2: 0, 3: 0, 4: 0, 5: 0}
            for review in reviews:
                rating_dist[review.rating] += 1
            
            average_rating = self.get_average_rating(resource_id)
            
            return {
                'total_reviews': total_reviews,
                'average_rating': average_rating,
                'rating_distribution': rating_dist
            }
        except Exception as e:
            print(f"Error getting review stats: {str(e)}")
            return {
                'total_reviews': 0,
                'average_rating': 0.0,
                'rating_distribution': {1: 0, 2: 0, 3: 0, 4: 0, 5: 0}
            }
    
    def get_user_resource_review(self, user_id: int, resource_id: int) -> Optional[Review]:
        """Get a user's review for a specific resource."""
        return self.session.query(Review).filter(
            and_(
                Review.reviewer_id == user_id,
                Review.resource_id == resource_id
            )
        ).first()
    
    def get_resource_reviews_paginated(self, resource_id: int, page: int = 1, 
                                     per_page: int = 10) -> Dict[str, Any]:
        """Get paginated reviews for a resource."""
        query = self.session.query(Review).filter(
            Review.resource_id == resource_id
        ).order_by(Review.created_at.desc())
        
        # Apply pagination
        offset = (page - 1) * per_page
        total = query.count()
        reviews = query.offset(offset).limit(per_page).all()
        
        # Calculate pagination metadata
        total_pages = (total + per_page - 1) // per_page
        has_prev = page > 1
        has_next = page < total_pages
        
        return {
            'reviews': reviews,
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
    
    def get_resource_rating_stats(self, resource_id: int) -> Dict[str, Any]:
        """Get rating statistics for a resource."""
        reviews = self.get_resource_reviews(resource_id)
        
        if not reviews:
            return {
                'average_rating': 0.0,
                'total_reviews': 0,
                'rating_distribution': {1: 0, 2: 0, 3: 0, 4: 0, 5: 0}
            }
        
        ratings = [review.rating for review in reviews]
        average_rating = sum(ratings) / len(ratings)
        
        # Count distribution
        rating_distribution = {1: 0, 2: 0, 3: 0, 4: 0, 5: 0}
        for rating in ratings:
            rating_distribution[rating] += 1
        
        return {
            'average_rating': round(average_rating, 1),
            'total_reviews': len(reviews),
            'rating_distribution': rating_distribution
        }
    
    def get_top_rated_resources(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Get top-rated resources."""
        # Query to get average ratings
        results = self.session.query(
            Review.resource_id,
            func.avg(Review.rating).label('avg_rating'),
            func.count(Review.review_id).label('review_count')
        ).group_by(Review.resource_id).having(
            func.count(Review.review_id) >= 3  # Minimum 3 reviews
        ).order_by(
            func.avg(Review.rating).desc()
        ).limit(limit).all()
        
        top_rated = []
        for result in results:
            resource = self.session.query(Resource).get(result.resource_id)
            if resource:
                top_rated.append({
                    'resource': resource,
                    'average_rating': round(float(result.avg_rating), 1),
                    'review_count': result.review_count
                })
        
        return top_rated
    
    def get_recent_reviews(self, limit: int = 10) -> List[Review]:
        """Get recent reviews ordered by creation date."""
        return self.session.query(Review).order_by(
            Review.created_at.desc()
        ).limit(limit).all()
    
    def count_reviews(self) -> int:
        """Count total number of reviews."""
        return self.session.query(Review).count()
    
    def count_reviews_for_resource(self, resource_id: int) -> int:
        """Count reviews for a specific resource."""
        return self.session.query(Review).filter(
            Review.resource_id == resource_id
        ).count()
    
    def get_user_review_stats(self, user_id: int) -> Dict[str, Any]:
        """Get review statistics for a user."""
        reviews = self.get_user_reviews(user_id)
        
        if not reviews:
            return {
                'total_reviews': 0,
                'average_rating_given': 0.0,
                'most_recent_review': None
            }
        
        ratings = [review.rating for review in reviews]
        average_rating = sum(ratings) / len(ratings)
        most_recent = max(reviews, key=lambda r: r.created_at)
        
        return {
            'total_reviews': len(reviews),
            'average_rating_given': round(average_rating, 1),
            'most_recent_review': most_recent
        }
    
    def update_review(self, review_id: int, rating: Optional[int] = None, 
                     comment: Optional[str] = None) -> bool:
        """Update a review."""
        update_data = {}
        
        if rating is not None:
            update_data['rating'] = rating
        
        if comment is not None:
            update_data['comment'] = comment
        
        if update_data:
            update_data['updated_at'] = datetime.utcnow()
            return self.update(review_id, **update_data)
        
        return False
    
    def delete_review(self, review_id: int) -> bool:
        """Delete a review."""
        return self.delete(review_id)
