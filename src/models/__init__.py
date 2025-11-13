"""
Base model configuration for the Campus Resource Hub application.

This module provides the base model class with common fields and methods
that are inherited by all other model classes.

Author: AiDD 2025
Date: October 28, 2025
"""

from enum import Enum
from datetime import datetime
from database import db


class BaseModel(db.Model):
    """
    Base model class providing common fields and methods for all models.
    
    Attributes:
        created_at (datetime): Timestamp when the record was created
        updated_at (datetime): Timestamp when the record was last updated
    """
    
    __abstract__ = True
    
    created_at = db.Column(db.DateTime, nullable=False, default=lambda: datetime.now())
    updated_at = db.Column(db.DateTime, nullable=False, default=lambda: datetime.now(), onupdate=lambda: datetime.now())
    
    def save(self):
        """
        Save the current instance to the database.
        
        Returns:
            BaseModel: The saved instance
        """
        try:
            db.session.add(self)
            db.session.commit()
            return self
        except Exception as e:
            db.session.rollback()
            raise e
    
    def delete(self):
        """
        Delete the current instance from the database.
        
        Returns:
            bool: True if deletion was successful
        """
        try:
            db.session.delete(self)
            db.session.commit()
            return True
        except Exception as e:
            db.session.rollback()
            raise e
    
    def update(self, **kwargs):
        """
        Update the current instance with the provided keyword arguments.
        
        Args:
            **kwargs: Keyword arguments representing field updates
            
        Returns:
            BaseModel: The updated instance
        """
        try:
            for key, value in kwargs.items():
                if hasattr(self, key):
                    setattr(self, key, value)
            
            self.updated_at = datetime.now()
            db.session.commit()
            return self
        except Exception as e:
            db.session.rollback()
            raise e
    
    def to_dict(self):
        """
        Convert the model instance to a dictionary.
        
        Returns:
            dict: Dictionary representation of the model
        """
        result = {}
        for column in self.__table__.columns:
            value = getattr(self, column.name)
            if isinstance(value, datetime):
                value = value.isoformat()
            result[column.name] = value
        return result
    
    @classmethod
    def create(cls, **kwargs):
        """
        Create a new instance of the model.
        
        Args:
            **kwargs: Keyword arguments for model creation
            
        Returns:
            BaseModel: The created instance
        """
        instance = cls(**kwargs)
        return instance.save()
    
    @classmethod
    def find_by_id(cls, id):
        """
        Find a model instance by its ID.
        
        Args:
            id (int): The ID to search for
            
        Returns:
            BaseModel or None: The found instance or None
        """
        return cls.query.get(id)
    
    @classmethod
    def find_all(cls):
        """
        Find all instances of the model.
        
        Returns:
            list: List of all model instances
        """
        return cls.query.all()
    
    def __repr__(self):
        """
        String representation of the model instance.
        
        Returns:
            str: String representation
        """
        return f'<{self.__class__.__name__} {getattr(self, "id", "No ID")}>'
