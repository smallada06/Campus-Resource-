"""
Database initialization module for the Campus Resource Hub application.

This module centralizes the SQLAlchemy database instance to avoid circular imports
and ensures proper initialization with the Flask application.

Author: AiDD 2025
Date: November 5, 2025
"""

from flask_sqlalchemy import SQLAlchemy

# Initialize SQLAlchemy instance
db = SQLAlchemy()
