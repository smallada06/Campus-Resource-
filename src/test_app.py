"""
Simple test application to verify the basic Flask setup works.

This is a minimal version for testing purposes.
"""

from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from config import Config
import os

# Initialize extensions
db = SQLAlchemy()


def create_app():
    """Create and configure the Flask application."""
    app = Flask(__name__)
    
    # Basic configuration
    app.config['SECRET_KEY'] = 'dev-secret-key-for-testing'
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///test_campus_hub.db'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    
    # Initialize extensions
    db.init_app(app)
    
    # Simple test route
    @app.route('/')
    def hello():
        return "Campus Resource Hub - Test Setup Working!"
    
    @app.route('/health')
    def health():
        return {"status": "healthy", "message": "Application is running"}
    
    return app


if __name__ == '__main__':
    app = create_app()
    with app.app_context():
        db.create_all()
        print("Database tables created successfully!")
    app.run(debug=True, host='0.0.0.0', port=5001)
