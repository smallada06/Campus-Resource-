"""
Resource data access layer for the Campus Resource Hub application.

This module provides specialized data access methods for Resource operations
including search, filtering, availability checks, and resource management.

Author: AiDD 2025
Date: October 28, 2025
"""

from typing import List, Optional, Dict, Any, Tuple
from datetime import datetime, timedelta
from sqlalchemy import or_, and_, desc, func
from models.resource import Resource, ResourceCategory, ResourceStatus, AvailabilityRule
from data_access import BaseDataAccess


class ResourceDataAccess(BaseDataAccess):
    """
    Data access layer for Resource model with specialized resource operations.
    """
    
    def __init__(self):
        """Initialize ResourceDataAccess with Resource model."""
        super().__init__(Resource)
    
    def create_resource(self, owner_id: int, title: str, description: str, 
                       category: ResourceCategory, location: str, 
                       capacity: int = 1, **kwargs) -> Optional[Resource]:
        """
        Create a new resource with validation.
        
        Args:
            owner_id (int): ID of the resource owner
            title (str): Resource title
            description (str): Resource description
            category (ResourceCategory): Resource category
            location (str): Resource location
            capacity (int): Resource capacity
            **kwargs: Additional optional parameters
            
        Returns:
            Resource instance or None if creation failed
        """
        try:
            resource = Resource(
                owner_id=owner_id,
                title=title,
                description=description,
                category=category,
                location=location,
                capacity=capacity,
                **kwargs
            )
            return resource.save()
        except Exception as e:
            import traceback
            traceback.print_exc()
            print(f"Error creating resource: {str(e)}")
            # Re-raise so callers (and dev server) see the full error and can fail fast
            raise
    
    def get_all_resources(self, active_only: bool = True) -> List[Resource]:
        """
        Get all resources.
        
        Args:
            active_only (bool): If True, only return active resources
            
        Returns:
            List of all resources
        """
        try:
            query = Resource.query
            if active_only:
                # Treat PUBLISHED and ACTIVE as visible/active states
                query = query.filter(Resource.status.in_([ResourceStatus.ACTIVE, ResourceStatus.PUBLISHED]))
            return query.all()
        except Exception as e:
            print(f"Error getting all resources: {str(e)}")
            return []
    
    def find_by_category(self, category: ResourceCategory, 
                        status: ResourceStatus = ResourceStatus.ACTIVE) -> List[Resource]:
        """
        Find resources by category.
        
        Args:
            category (ResourceCategory): Category to search for
            status (ResourceStatus): Optional status filter
            
        Returns:
            List of resources in the category
        """
        # If caller asked for ACTIVE, accept both ACTIVE and PUBLISHED as matches
        if status == ResourceStatus.ACTIVE:
            return Resource.query.filter(Resource.category == category, Resource.status.in_([ResourceStatus.ACTIVE, ResourceStatus.PUBLISHED])).all()
        return self.find_by(category=category, status=status)
    
    def find_by_location(self, location: str, 
                        status: ResourceStatus = ResourceStatus.ACTIVE) -> List[Resource]:
        """
        Find resources by location.
        
        Args:
            location (str): Location to search for
            status (ResourceStatus): Optional status filter
            
        Returns:
            List of resources at the location
        """
        try:
            # If status is ACTIVE treat PUBLISHED as active as well
            if status == ResourceStatus.ACTIVE:
                return Resource.query.filter(
                    Resource.location.ilike(f'%{location}%'),
                    Resource.status.in_([ResourceStatus.ACTIVE, ResourceStatus.PUBLISHED])
                ).all()
            return Resource.query.filter(
                Resource.location.ilike(f'%{location}%'),
                Resource.status == status
            ).all()
        except Exception as e:
            print(f"Error finding resources by location: {str(e)}")
            return []
    
    def get_resources_by_category(self, category: ResourceCategory, limit: Optional[int] = None) -> List[Resource]:
        """Get resources by category with optional limit."""
        try:
            query = Resource.query.filter(
                Resource.category == category,
                Resource.status.in_([ResourceStatus.ACTIVE, ResourceStatus.PUBLISHED])
            )
            if limit:
                query = query.limit(limit)
            return query.all()
        except Exception as e:
            print(f"Error getting resources by category: {str(e)}")
            return []
    
    def get_resources_by_department(self, department: str, limit: Optional[int] = None) -> List[Resource]:
        """Get resources by department with optional limit."""
        try:
            query = Resource.query.filter(
                Resource.department == department,
                Resource.status.in_([ResourceStatus.ACTIVE, ResourceStatus.PUBLISHED])
            )
            if limit:
                query = query.limit(limit)
            return query.all()
        except Exception as e:
            print(f"Error getting resources by department: {str(e)}")
            return []
    
    def get_most_booked_resources(self, limit: int = 10) -> List[Resource]:
        """Get most popular resources (simplified implementation)."""
        try:
            # For now, just return active resources ordered by creation date
            # In a real implementation, this would join with bookings table
            return Resource.query.filter(
                Resource.status.in_([ResourceStatus.ACTIVE, ResourceStatus.PUBLISHED])
            ).order_by(Resource.created_at.desc()).limit(limit).all()
        except Exception as e:
            print(f"Error getting most booked resources: {str(e)}")
            return []
    
    def count_resources(self) -> int:
        """Count total number of active resources."""
        try:
            return Resource.query.filter(Resource.status.in_([ResourceStatus.ACTIVE, ResourceStatus.PUBLISHED])).count()
        except Exception as e:
            print(f"Error counting resources: {str(e)}")
            return 0
    
    def get_resources_paginated(self, page: int = 1, per_page: int = 20, 
                               search_query: Optional[str] = None,
                               sort: Optional[str] = None) -> Dict[str, Any]:
        """Get paginated resources with optional search."""
        try:
            query = Resource.query.filter(Resource.status.in_([ResourceStatus.ACTIVE, ResourceStatus.PUBLISHED]))
            
            if search_query:
                from sqlalchemy import or_
                query = query.filter(
                    or_(
                        Resource.title.ilike(f'%{search_query}%'),
                        Resource.description.ilike(f'%{search_query}%'),
                        Resource.location.ilike(f'%{search_query}%')
                    )
                )
            
            # Apply sorting
            if sort == 'newest':
                query = query.order_by(Resource.created_at.desc())
            elif sort == 'capacity':
                query = query.order_by(Resource.capacity.desc())
            else:
                # default to newest
                query = query.order_by(Resource.created_at.desc())
            
            # Apply pagination
            offset = (page - 1) * per_page
            total = query.count()
            resources = query.offset(offset).limit(per_page).all()
            
            # Calculate pagination metadata
            total_pages = (total + per_page - 1) // per_page
            has_prev = page > 1
            has_next = page < total_pages
            
            return {
                'resources': resources,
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
        except Exception as e:
            print(f"Error getting paginated resources: {str(e)}")
            return {
                'resources': [],
                'pagination': {'page': 1, 'per_page': per_page, 'total': 0, 'pages': 0, 
                             'has_prev': False, 'has_next': False, 'prev_num': None, 'next_num': None}
            }
    
    def update_status(self, resource_id: int, status: ResourceStatus) -> bool:
        """Update resource status."""
        return self.update(resource_id, status=status)
    
    def find_by_owner(self, owner_id: int, 
                     status: Optional[ResourceStatus] = None) -> List[Resource]:
        """
        Find resources owned by a specific user.
        
        Args:
            owner_id (int): Owner user ID
            status (ResourceStatus): Optional status filter
            
        Returns:
            List of resources owned by the user
        """
        filters = {'owner_id': owner_id}
        if status:
            filters['status'] = status
        return self.find_by(**filters)
    
    def find_by_department(self, department: str, 
                          status: ResourceStatus = ResourceStatus.ACTIVE) -> List[Resource]:
        """
        Find resources by department.
        
        Args:
            department (str): Department to search for
            status (ResourceStatus): Optional status filter
            
        Returns:
            List of resources in the department
        """
        return self.find_by(department=department, status=status)
    
    def search_resources(self, query: str, category: Optional[ResourceCategory] = None,
                        location: Optional[str] = None, 
                        status: ResourceStatus = ResourceStatus.ACTIVE,
                        min_capacity: Optional[int] = None,
                        max_price: Optional[float] = None,
                        limit: Optional[int] = None,
                        sort: Optional[str] = None) -> List[Resource]:
        """
        Advanced search for resources with multiple filters.
        
        Args:
            query (str): Search query for title, description, or tags
            category (ResourceCategory): Optional category filter
            location (str): Optional location filter
            status (ResourceStatus): Status filter
            min_capacity (int): Minimum capacity filter
            max_price (float): Maximum price per hour filter
            limit (int): Optional limit on results
            
        Returns:
            List of matching resources
        """
        try:
            from database import db
            from sqlalchemy import or_, and_
            
            # Start with base query
            # If status is ACTIVE treat PUBLISHED as active as well
            if status == ResourceStatus.ACTIVE:
                query_obj = Resource.query.filter(Resource.status.in_([ResourceStatus.ACTIVE, ResourceStatus.PUBLISHED]))
            else:
                query_obj = Resource.query.filter(Resource.status == status)
            
            # Add text search
            if query:
                search_conditions = or_(
                    Resource.title.ilike(f'%{query}%'),
                    Resource.description.ilike(f'%{query}%'),
                    Resource.tags.ilike(f'%{query}%')
                )
                query_obj = query_obj.filter(search_conditions)
            
            # Add category filter
            if category:
                query_obj = query_obj.filter(Resource.category == category)
            
            # Add location filter
            if location:
                query_obj = query_obj.filter(Resource.location.ilike(f'%{location}%'))
            
            # Add capacity filter
            if min_capacity:
                query_obj = query_obj.filter(Resource.capacity >= min_capacity)
            
            # Add price filter
            if max_price is not None:
                query_obj = query_obj.filter(
                    or_(
                        Resource.price_per_hour <= max_price,
                        Resource.price_per_hour.is_(None),
                        Resource.price_per_hour == 0
                    )
                )
            
            # Apply sort
            if sort == 'newest':
                query_obj = query_obj.order_by(Resource.created_at.desc())
                results = query_obj.all()
            elif sort == 'capacity':
                query_obj = query_obj.order_by(Resource.capacity.desc())
                results = query_obj.all()
            elif sort == 'top_rated':
                results = query_obj.all()
                results.sort(key=lambda r: r.get_average_rating(), reverse=True)
            elif sort == 'most_booked':
                # Use popularity (booking counts) to order
                results = query_obj.all()
                # minimally compute booking counts
                results.sort(key=lambda r: len(r.get_active_bookings()), reverse=True)
            else:
                if limit:
                    query_obj = query_obj.limit(limit)
                results = query_obj.all()

            if limit and sort in ('top_rated', 'most_booked'):
                return results[:limit]

            return results
        except Exception as e:
            print(f"Error searching resources: {str(e)}")
            return []
    
    def get_available_resources(self, start_datetime: datetime, 
                               end_datetime: datetime,
                               category: Optional[ResourceCategory] = None,
                               min_capacity: Optional[int] = None) -> List[Resource]:
        """
        Find resources available for a specific time period.
        
        Args:
            start_datetime (datetime): Booking start time
            end_datetime (datetime): Booking end time
            category (ResourceCategory): Optional category filter
            min_capacity (int): Optional minimum capacity
            
        Returns:
            List of available resources
        """
        try:
            # Get all active resources (treat PUBLISHED as active)
            resources = self.get_all_resources()
            if category:
                resources = [r for r in resources if r.category == category]
            if min_capacity:
                resources = [r for r in resources if r.capacity >= min_capacity]
            
            # Filter out resources with conflicts
            available_resources = []
            for resource in resources:
                if not resource.has_conflict(start_datetime, end_datetime):
                    available_resources.append(resource)
            
            return available_resources
        except Exception as e:
            print(f"Error finding available resources: {str(e)}")
            return []
    
    def get_popular_resources(self, limit: int = 10, 
                             days: int = 30) -> List[Dict[str, Any]]:
        """
        Get most popular resources based on booking frequency.
        
        Args:
            limit (int): Number of top resources to return
            days (int): Number of days to look back
            
        Returns:
            List of dictionaries with resource and booking count
        """
        try:
            from models.booking import Booking
            from database import db
            
            cutoff_date = datetime.utcnow() - timedelta(days=days)
            
            results = db.session.query(
                Resource,
                db.func.count(Booking.booking_id).label('booking_count')
            ).outerjoin(Booking, Resource.resource_id == Booking.resource_id
            ).filter(
                Resource.status.in_([ResourceStatus.ACTIVE, ResourceStatus.PUBLISHED]),
                or_(Booking.created_at >= cutoff_date, Booking.created_at.is_(None))
            ).group_by(Resource.resource_id
            ).order_by(db.desc('booking_count')
            ).limit(limit).all()
            
            return [
                {
                    'resource': resource.to_dict(),
                    'booking_count': count
                }
                for resource, count in results
            ]
        except Exception as e:
            print(f"Error getting popular resources: {str(e)}")
            return []
    
    def get_highly_rated_resources(self, min_rating: float = 4.0, 
                                  min_reviews: int = 3,
                                  limit: Optional[int] = None) -> List[Resource]:
        """
        Get resources with high ratings.
        
        Args:
            min_rating (float): Minimum average rating
            min_reviews (int): Minimum number of reviews
            limit (int): Optional limit on results
            
        Returns:
            List of highly rated resources
        """
        try:
            # Consider both PUBLISHED and ACTIVE as active
            resources = self.get_all_resources()
            highly_rated = []
            
            for resource in resources:
                avg_rating = resource.get_average_rating()
                total_reviews = resource.get_total_reviews()
                
                if avg_rating >= min_rating and total_reviews >= min_reviews:
                    highly_rated.append(resource)
            
            # Sort by rating descending
            highly_rated.sort(key=lambda r: r.get_average_rating(), reverse=True)
            
            if limit:
                highly_rated = highly_rated[:limit]
            
            return highly_rated
        except Exception as e:
            print(f"Error getting highly rated resources: {str(e)}")
            return []
    
    def get_resource_statistics(self) -> Dict[str, Any]:
        """
        Get resource statistics for dashboard.
        
        Returns:
            Dictionary with resource statistics
        """
        total_resources = self.count()
        active_resources = self.count(status=ResourceStatus.ACTIVE)
        inactive_resources = self.count(status=ResourceStatus.INACTIVE)
        maintenance_resources = self.count(status=ResourceStatus.MAINTENANCE)
        
        # Count by category
        category_stats = {}
        for category in ResourceCategory:
            category_stats[category.value] = Resource.query.filter(
                Resource.category == category,
                Resource.status.in_([ResourceStatus.ACTIVE, ResourceStatus.PUBLISHED])
            ).count()
        
        # Recent additions (last 30 days)
        thirty_days_ago = datetime.utcnow() - timedelta(days=30)
        recent_additions = Resource.query.filter(
            Resource.created_at >= thirty_days_ago,
            Resource.status.in_([ResourceStatus.ACTIVE, ResourceStatus.PUBLISHED])
        ).count()
        
        return {
            'total_resources': total_resources,
            'active_resources': active_resources,
            'inactive_resources': inactive_resources,
            'maintenance_resources': maintenance_resources,
            'category_stats': category_stats,
            'recent_additions': recent_additions
        }
    
    def get_resource_utilization(self, resource_id: int, 
                                days: int = 30) -> Dict[str, Any]:
        """
        Get utilization statistics for a specific resource.
        
        Args:
            resource_id (int): Resource ID
            days (int): Number of days to analyze
            
        Returns:
            Dictionary with utilization statistics
        """
        try:
            from models.booking import Booking, BookingStatus
            
            resource = self.get_by_id(resource_id)
            if not resource:
                return {}
            
            cutoff_date = datetime.utcnow() - timedelta(days=days)
            
            # Get completed bookings in the period
            completed_bookings = Booking.query.filter(
                Booking.resource_id == resource_id,
                Booking.status == BookingStatus.COMPLETED,
                Booking.start_datetime >= cutoff_date
            ).all()
            
            # Calculate total booked hours
            total_booked_hours = sum(
                booking.get_duration_hours() 
                for booking in completed_bookings
            )
            
            # Calculate total available hours (assuming 12 hours/day availability)
            total_available_hours = days * 12
            utilization_rate = (total_booked_hours / total_available_hours) * 100 if total_available_hours > 0 else 0
            
            return {
                'resource': resource.to_dict(),
                'period_days': days,
                'total_bookings': len(completed_bookings),
                'total_booked_hours': round(total_booked_hours, 2),
                'total_available_hours': total_available_hours,
                'utilization_rate': round(utilization_rate, 2),
                'average_booking_duration': round(
                    total_booked_hours / len(completed_bookings), 2
                ) if completed_bookings else 0
            }
        except Exception as e:
            print(f"Error getting resource utilization: {str(e)}")
            return {}
    
    def deactivate_resource(self, resource_id: int, reason: str = None) -> bool:
        """
        Deactivate a resource.
        
        Args:
            resource_id (int): Resource ID
            reason (str): Optional reason for deactivation
            
        Returns:
            True if deactivation was successful
        """
        # TODO: Cancel any pending/approved bookings
        return self.update(resource_id, status=ResourceStatus.INACTIVE) is not None
    
    def activate_resource(self, resource_id: int) -> bool:
        """
        Activate a resource.
        
        Args:
            resource_id (int): Resource ID
            
        Returns:
            True if activation was successful
        """
        return self.update(resource_id, status=ResourceStatus.ACTIVE) is not None
    
    def set_maintenance_mode(self, resource_id: int, maintenance_notes: str = None) -> bool:
        """
        Set a resource to maintenance mode.
        
        Args:
            resource_id (int): Resource ID
            maintenance_notes (str): Optional maintenance notes
            
        Returns:
            True if update was successful
        """
        # TODO: Cancel any pending/approved bookings and notify users
        return self.update(resource_id, status=ResourceStatus.MAINTENANCE) is not None
    
    def bulk_update_category(self, resource_ids: List[int], 
                            category: ResourceCategory) -> bool:
        """
        Update category for multiple resources.
        
        Args:
            resource_ids (list): List of resource IDs
            category (ResourceCategory): New category
            
        Returns:
            True if bulk update was successful
        """
        updates = [(resource_id, {'category': category}) for resource_id in resource_ids]
        return self.bulk_update(updates)
    
    def export_resources_data(self, include_inactive: bool = False) -> List[Dict[str, Any]]:
        """
        Export resource data for reporting purposes.
        
        Args:
            include_inactive (bool): Whether to include inactive resources
            
        Returns:
            List of resource data dictionaries
        """
        if include_inactive:
            resources = self.get_all()
        else:
            resources = self.find_by(status=ResourceStatus.ACTIVE)
        
        return [resource.to_dict(include_relations=True) for resource in resources]
