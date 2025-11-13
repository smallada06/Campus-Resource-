#!/usr/bin/env python3
"""
Test reviews and ratings system functionality.
"""

import sys
import os

# Add the src directory to the Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from app import create_app
from data_access.review_data_access import ReviewDataAccess
from data_access.resource_data_access import ResourceDataAccess
from data_access.user_data_access import UserDataAccess

def test_reviews_system():
    """Test the reviews and ratings system functionality."""
    app = create_app()
    
    with app.app_context():
        review_da = ReviewDataAccess()
        resource_da = ResourceDataAccess()
        user_da = UserDataAccess()
        
        # Get test user and resource
        user = user_da.find_by_email('alice.smith@student.university.edu')
        resources = resource_da.get_all_resources()
        
        if not user or not resources:
            print("❌ Test data not found")
            return False
            
        resource = resources[0]  # Get first resource
        
        print(f"📝 Testing reviews system:")
        print(f"   User: {user.name} ({user.email})")
        print(f"   Resource: {resource.title}")
        
        # Test review creation
        review = review_da.create_review(
            user_id=user.user_id,
            resource_id=resource.resource_id,
            rating=5,
            comment="Excellent resource! Very helpful for my project."
        )
        
        if review:
            print(f"✅ Review created successfully! ID: {review.review_id}")
            print(f"   Rating: {review.rating}/5")
            print(f"   Comment: {review.comment}")
            print(f"   Status: {review.status.value}")
            
            # Test getting resource reviews
            resource_reviews = review_da.get_resource_reviews(resource.resource_id)
            print(f"✅ Resource has {len(resource_reviews)} reviews")
            
            # Test getting user reviews
            user_reviews = review_da.get_user_reviews(user.user_id)
            print(f"✅ User has written {len(user_reviews)} reviews")
            
            # Test average rating calculation
            avg_rating = review_da.get_average_rating(resource.resource_id)
            print(f"✅ Resource average rating: {avg_rating:.2f}/5.00")
            
            # Test review statistics
            stats = review_da.get_review_stats(resource.resource_id)
            if stats:
                print(f"✅ Review statistics:")
                print(f"   Total reviews: {stats['total_reviews']}")
                print(f"   Average rating: {stats['average_rating']:.2f}")
                print(f"   Rating distribution: {stats['rating_distribution']}")
            
            return True
        else:
            print("❌ Failed to create review")
            return False

if __name__ == '__main__':
    test_reviews_system()
