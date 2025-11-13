"""
Base data access layer for the Campus Resource Hub application.

This module provides the base data access class with common CRUD operations
and database utilities that are inherited by all specific data access classes.

Author: AiDD 2025
Date: October 28, 2025
"""

from typing import List, Optional, Dict, Any, Tuple
from datetime import datetime
from sqlalchemy import or_, and_, desc, asc
from sqlalchemy.exc import SQLAlchemyError
from database import db


class BaseDataAccess:
    """
    Base data access class providing common CRUD operations.
    
    This class provides a standardized interface for database operations
    that can be inherited and extended by specific model data access classes.
    """
    
    def __init__(self, model_class):
        """
        Initialize the data access layer with a specific model class.
        
        Args:
            model_class: SQLAlchemy model class
        """
        self.model = model_class
    
    def create(self, **kwargs) -> Optional[Any]:
        """
        Create a new record in the database.
        
        Args:
            **kwargs: Keyword arguments for model creation
            
        Returns:
            Model instance or None if creation failed
        """
        try:
            instance = self.model(**kwargs)
            return instance.save()
        except SQLAlchemyError as e:
            db.session.rollback()
            print(f"Error creating {self.model.__name__}: {str(e)}")
            return None
    
    def get_by_id(self, record_id: int) -> Optional[Any]:
        """
        Get a record by its ID.
        
        Args:
            record_id (int): The record ID
            
        Returns:
            Model instance or None if not found
        """
        try:
            return self.model.query.get(record_id)
        except SQLAlchemyError as e:
            print(f"Error getting {self.model.__name__} by ID: {str(e)}")
            return None
    
    def get_all(self, limit: Optional[int] = None, offset: int = 0, 
                order_by: Optional[str] = None) -> List[Any]:
        """
        Get all records with optional pagination and ordering.
        
        Args:
            limit (int): Maximum number of records to return
            offset (int): Number of records to skip
            order_by (str): Field name to order by (prefix with '-' for desc)
            
        Returns:
            List of model instances
        """
        try:
            query = self.model.query
            
            # Apply ordering
            if order_by:
                if order_by.startswith('-'):
                    field_name = order_by[1:]
                    if hasattr(self.model, field_name):
                        query = query.order_by(desc(getattr(self.model, field_name)))
                else:
                    if hasattr(self.model, order_by):
                        query = query.order_by(asc(getattr(self.model, order_by)))
            
            # Apply pagination
            if offset > 0:
                query = query.offset(offset)
            if limit:
                query = query.limit(limit)
            
            return query.all()
        except SQLAlchemyError as e:
            print(f"Error getting all {self.model.__name__}: {str(e)}")
            return []
    
    def update(self, record_id: int, **kwargs) -> Optional[Any]:
        """
        Update a record by its ID.
        
        Args:
            record_id (int): The record ID
            **kwargs: Fields to update
            
        Returns:
            Updated model instance or None if update failed
        """
        try:
            instance = self.get_by_id(record_id)
            if instance:
                return instance.update(**kwargs)
            return None
        except SQLAlchemyError as e:
            print(f"Error updating {self.model.__name__}: {str(e)}")
            return None
    
    def delete(self, record_id: int) -> bool:
        """
        Delete a record by its ID.
        
        Args:
            record_id (int): The record ID
            
        Returns:
            True if deletion was successful, False otherwise
        """
        try:
            instance = self.get_by_id(record_id)
            if instance:
                return instance.delete()
            return False
        except SQLAlchemyError as e:
            db.session.rollback()
            print(f"Error deleting {self.model.__name__}: {str(e)}")
            return False
    
    def count(self, **filters) -> int:
        """
        Count records with optional filters.
        
        Args:
            **filters: Filter conditions
            
        Returns:
            Number of matching records
        """
        try:
            query = self.model.query
            if filters:
                query = query.filter_by(**filters)
            return query.count()
        except SQLAlchemyError as e:
            print(f"Error counting {self.model.__name__}: {str(e)}")
            return 0
    
    def exists(self, **filters) -> bool:
        """
        Check if any records exist with the given filters.
        
        Args:
            **filters: Filter conditions
            
        Returns:
            True if at least one record exists, False otherwise
        """
        return self.count(**filters) > 0
    
    def find_by(self, limit: Optional[int] = None, **filters) -> List[Any]:
        """
        Find records by filter conditions.
        
        Args:
            limit (int): Maximum number of records to return
            **filters: Filter conditions
            
        Returns:
            List of matching model instances
        """
        try:
            query = self.model.query.filter_by(**filters)
            if limit:
                query = query.limit(limit)
            return query.all()
        except SQLAlchemyError as e:
            print(f"Error finding {self.model.__name__}: {str(e)}")
            return []
    
    def find_one_by(self, **filters) -> Optional[Any]:
        """
        Find a single record by filter conditions.
        
        Args:
            **filters: Filter conditions
            
        Returns:
            Model instance or None if not found
        """
        try:
            return self.model.query.filter_by(**filters).first()
        except SQLAlchemyError as e:
            print(f"Error finding {self.model.__name__}: {str(e)}")
            return None
    
    def search(self, query_string: str, search_fields: List[str], 
               limit: Optional[int] = None) -> List[Any]:
        """
        Search records across multiple fields.
        
        Args:
            query_string (str): Search query
            search_fields (list): List of field names to search in
            limit (int): Maximum number of records to return
            
        Returns:
            List of matching model instances
        """
        try:
            if not query_string or not search_fields:
                return []
            
            conditions = []
            for field in search_fields:
                if hasattr(self.model, field):
                    field_obj = getattr(self.model, field)
                    conditions.append(field_obj.ilike(f'%{query_string}%'))
            
            if not conditions:
                return []
            
            query = self.model.query.filter(or_(*conditions))
            if limit:
                query = query.limit(limit)
            
            return query.all()
        except SQLAlchemyError as e:
            print(f"Error searching {self.model.__name__}: {str(e)}")
            return []
    
    def paginate(self, page: int = 1, per_page: int = 20, 
                 order_by: Optional[str] = None, **filters) -> Tuple[List[Any], int, int]:
        """
        Paginate records with optional filters and ordering.
        
        Args:
            page (int): Page number (1-based)
            per_page (int): Number of records per page
            order_by (str): Field name to order by (prefix with '-' for desc)
            **filters: Filter conditions
            
        Returns:
            Tuple of (records, total_count, total_pages)
        """
        try:
            query = self.model.query
            
            # Apply filters
            if filters:
                query = query.filter_by(**filters)
            
            # Apply ordering
            if order_by:
                if order_by.startswith('-'):
                    field_name = order_by[1:]
                    if hasattr(self.model, field_name):
                        query = query.order_by(desc(getattr(self.model, field_name)))
                else:
                    if hasattr(self.model, order_by):
                        query = query.order_by(asc(getattr(self.model, order_by)))
            
            # Get total count
            total_count = query.count()
            
            # Calculate pagination
            total_pages = (total_count + per_page - 1) // per_page
            offset = (page - 1) * per_page
            
            # Get paginated records
            records = query.offset(offset).limit(per_page).all()
            
            return records, total_count, total_pages
        except SQLAlchemyError as e:
            print(f"Error paginating {self.model.__name__}: {str(e)}")
            return [], 0, 0
    
    def bulk_create(self, records_data: List[Dict[str, Any]]) -> List[Any]:
        """
        Create multiple records in a single transaction.
        
        Args:
            records_data (list): List of dictionaries containing record data
            
        Returns:
            List of created model instances
        """
        try:
            instances = []
            for data in records_data:
                instance = self.model(**data)
                instances.append(instance)
                db.session.add(instance)
            
            db.session.commit()
            return instances
        except SQLAlchemyError as e:
            db.session.rollback()
            print(f"Error bulk creating {self.model.__name__}: {str(e)}")
            return []
    
    def bulk_update(self, updates: List[Tuple[int, Dict[str, Any]]]) -> bool:
        """
        Update multiple records in a single transaction.
        
        Args:
            updates (list): List of tuples (record_id, update_data)
            
        Returns:
            True if all updates were successful, False otherwise
        """
        try:
            for record_id, update_data in updates:
                instance = self.get_by_id(record_id)
                if instance:
                    for key, value in update_data.items():
                        if hasattr(instance, key):
                            setattr(instance, key, value)
                    instance.updated_at = datetime.utcnow()
            
            db.session.commit()
            return True
        except SQLAlchemyError as e:
            db.session.rollback()
            print(f"Error bulk updating {self.model.__name__}: {str(e)}")
            return False
    
    def bulk_delete(self, record_ids: List[int]) -> bool:
        """
        Delete multiple records in a single transaction.
        
        Args:
            record_ids (list): List of record IDs to delete
            
        Returns:
            True if all deletions were successful, False otherwise
        """
        try:
            instances = self.model.query.filter(
                self.model.id.in_(record_ids)
            ).all()
            
            for instance in instances:
                db.session.delete(instance)
            
            db.session.commit()
            return True
        except SQLAlchemyError as e:
            db.session.rollback()
            print(f"Error bulk deleting {self.model.__name__}: {str(e)}")
            return False
    
    def get_recent(self, limit: int = 10, days: int = 30) -> List[Any]:
        """
        Get recent records within a specified number of days.
        
        Args:
            limit (int): Maximum number of records to return
            days (int): Number of days to look back
            
        Returns:
            List of recent model instances
        """
        try:
            cutoff_date = datetime.utcnow() - timedelta(days=days)
            return self.model.query.filter(
                self.model.created_at >= cutoff_date
            ).order_by(desc(self.model.created_at)).limit(limit).all()
        except SQLAlchemyError as e:
            print(f"Error getting recent {self.model.__name__}: {str(e)}")
            return []
