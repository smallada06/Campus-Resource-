"""
Base data access class for Campus Resource Hub.

This module provides the base class for all data access operations,
including common CRUD methods and database utilities.

Author: AiDD 2025
Date: October 28, 2025
"""

from typing import List, Optional, Dict, Any, Tuple
from datetime import datetime
from sqlalchemy import or_, and_, desc, asc
from sqlalchemy.exc import SQLAlchemyError, IntegrityError
from database import db


class BaseDataAccess:
    """
    Base class for data access operations.
    
    Provides common CRUD operations and utilities that can be
    inherited by specific model data access classes.
    """
    
    model = None  # Should be overridden in subclasses
    
    def __init__(self):
        """Initialize the data access object."""
        if self.model is None:
            raise NotImplementedError("Subclasses must define the model attribute")
    
    def create(self, **kwargs) -> Any:
        """
        Create a new record.
        
        Args:
            **kwargs: Field values for the new record
            
        Returns:
            The created model instance
            
        Raises:
            IntegrityError: If there's a database constraint violation
            SQLAlchemyError: For other database errors
        """
        try:
            instance = self.model(**kwargs)
            db.session.add(instance)
            db.session.commit()
            return instance
        except IntegrityError:
            db.session.rollback()
            raise
        except SQLAlchemyError:
            db.session.rollback()
            raise
    
    def get_by_id(self, id_value: int) -> Optional[Any]:
        """
        Get a record by its primary key ID.
        
        Args:
            id_value: The ID value to search for
            
        Returns:
            The model instance or None if not found
        """
        return self.model.query.get(id_value)
    
    def get_all(self, active_only: bool = True) -> List[Any]:
        """
        Get all records.
        
        Args:
            active_only: If True, only return active records
            
        Returns:
            List of model instances
        """
        query = self.model.query
        
        # Filter by active status if the model has is_active attribute
        if active_only and hasattr(self.model, 'is_active'):
            query = query.filter(self.model.is_active == True)
        
        return query.all()
    
    def update(self, id_value: int, **kwargs) -> Optional[Any]:
        """
        Update a record by ID.
        
        Args:
            id_value: The ID of the record to update
            **kwargs: Field values to update
            
        Returns:
            The updated model instance or None if not found
            
        Raises:
            SQLAlchemyError: For database errors
        """
        try:
            instance = self.get_by_id(id_value)
            if instance:
                for key, value in kwargs.items():
                    if hasattr(instance, key):
                        setattr(instance, key, value)
                db.session.commit()
                return instance
            return None
        except SQLAlchemyError:
            db.session.rollback()
            raise
    
    def delete(self, id_value: int) -> bool:
        """
        Delete a record by ID.
        
        Args:
            id_value: The ID of the record to delete
            
        Returns:
            True if deleted, False if not found
            
        Raises:
            SQLAlchemyError: For database errors
        """
        try:
            instance = self.get_by_id(id_value)
            if instance:
                db.session.delete(instance)
                db.session.commit()
                return True
            return False
        except SQLAlchemyError:
            db.session.rollback()
            raise
    
    def soft_delete(self, id_value: int) -> bool:
        """
        Soft delete a record by setting is_active to False.
        
        Args:
            id_value: The ID of the record to soft delete
            
        Returns:
            True if soft deleted, False if not found or no is_active field
        """
        if hasattr(self.model, 'is_active'):
            return self.update(id_value, is_active=False) is not None
        return False
    
    def find_by(self, **kwargs) -> List[Any]:
        """
        Find records by specified criteria.
        
        Args:
            **kwargs: Search criteria as field=value pairs
            
        Returns:
            List of matching model instances
        """
        query = self.model.query
        
        for key, value in kwargs.items():
            if hasattr(self.model, key):
                query = query.filter(getattr(self.model, key) == value)
        
        return query.all()
    
    def find_one_by(self, **kwargs) -> Optional[Any]:
        """
        Find a single record by specified criteria.
        
        Args:
            **kwargs: Search criteria as field=value pairs
            
        Returns:
            The first matching model instance or None
        """
        query = self.model.query
        
        for key, value in kwargs.items():
            if hasattr(self.model, key):
                query = query.filter(getattr(self.model, key) == value)
        
        return query.first()
    
    def count(self, **kwargs) -> int:
        """
        Count records matching criteria.
        
        Args:
            **kwargs: Search criteria as field=value pairs
            
        Returns:
            Number of matching records
        """
        query = self.model.query
        
        for key, value in kwargs.items():
            if hasattr(self.model, key):
                query = query.filter(getattr(self.model, key) == value)
        
        return query.count()
    
    def paginate(self, page: int = 1, per_page: int = 20, **filters) -> Dict[str, Any]:
        """
        Get paginated results.
        
        Args:
            page: Page number (1-based)
            per_page: Number of items per page
            **filters: Additional filter criteria
            
        Returns:
            Dictionary with pagination info and items
        """
        query = self.model.query
        
        # Apply filters
        for key, value in filters.items():
            if hasattr(self.model, key):
                query = query.filter(getattr(self.model, key) == value)
        
        # Get pagination object
        pagination = query.paginate(
            page=page,
            per_page=per_page,
            error_out=False
        )
        
        return {
            'items': pagination.items,
            'total': pagination.total,
            'pages': pagination.pages,
            'current_page': page,
            'per_page': per_page,
            'has_prev': pagination.has_prev,
            'has_next': pagination.has_next,
            'prev_num': pagination.prev_num,
            'next_num': pagination.next_num
        }
    
    def search(self, query: str, fields: List[str], **filters) -> List[Any]:
        """
        Search records by text query in specified fields.
        
        Args:
            query: Search query string
            fields: List of field names to search in
            **filters: Additional filter criteria
            
        Returns:
            List of matching model instances
        """
        if not query.strip():
            return self.find_by(**filters)
        
        search_query = self.model.query
        
        # Apply additional filters first
        for key, value in filters.items():
            if hasattr(self.model, key):
                search_query = search_query.filter(getattr(self.model, key) == value)
        
        # Build search conditions
        search_conditions = []
        for field in fields:
            if hasattr(self.model, field):
                field_attr = getattr(self.model, field)
                search_conditions.append(field_attr.ilike(f'%{query}%'))
        
        if search_conditions:
            search_query = search_query.filter(or_(*search_conditions))
        
        return search_query.all()
    
    def bulk_create(self, records: List[Dict[str, Any]]) -> List[Any]:
        """
        Create multiple records in a single transaction.
        
        Args:
            records: List of dictionaries with record data
            
        Returns:
            List of created model instances
            
        Raises:
            SQLAlchemyError: For database errors
        """
        try:
            instances = []
            for record_data in records:
                instance = self.model(**record_data)
                instances.append(instance)
                db.session.add(instance)
            
            db.session.commit()
            return instances
        except SQLAlchemyError:
            db.session.rollback()
            raise
    
    def bulk_update(self, updates: List[Dict[str, Any]]) -> int:
        """
        Update multiple records in a single transaction.
        
        Args:
            updates: List of dictionaries with 'id' and update data
            
        Returns:
            Number of records updated
            
        Raises:
            SQLAlchemyError: For database errors
        """
        try:
            updated_count = 0
            for update_data in updates:
                id_value = update_data.pop('id')
                instance = self.get_by_id(id_value)
                if instance:
                    for key, value in update_data.items():
                        if hasattr(instance, key):
                            setattr(instance, key, value)
                    updated_count += 1
            
            db.session.commit()
            return updated_count
        except SQLAlchemyError:
            db.session.rollback()
            raise
    
    def exists(self, **kwargs) -> bool:
        """
        Check if a record exists with the given criteria.
        
        Args:
            **kwargs: Search criteria as field=value pairs
            
        Returns:
            True if record exists, False otherwise
        """
        return self.find_one_by(**kwargs) is not None
    
    @classmethod
    def get_table_name(cls) -> str:
        """
        Get the table name for the model.
        
        Returns:
            Table name string
        """
        if cls.model and hasattr(cls.model, '__tablename__'):
            return cls.model.__tablename__
        return ""
    
    def get_statistics(self) -> Dict[str, Any]:
        """
        Get basic statistics for the model.
        
        Returns:
            Dictionary with statistics
        """
        stats = {
            'total_count': self.model.query.count(),
            'table_name': self.get_table_name()
        }
        
        # Add active count if model has is_active field
        if hasattr(self.model, 'is_active'):
            stats['active_count'] = self.model.query.filter(
                self.model.is_active == True
            ).count()
            stats['inactive_count'] = stats['total_count'] - stats['active_count']
        
        return stats
