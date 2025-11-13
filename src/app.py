"""
Campus Resource Hub - Main Flask Application

This is the main entry point for the Campus Resource Hub Flask application.
Handles application initialization, configuration, database setup, and blueprint registration.

Author: AiDD 2025
Date: October 28, 2025
"""

import os
from flask import Flask, render_template, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, login_required, current_user
from flask_wtf.csrf import CSRFProtect
try:
    from flask_bcrypt import Bcrypt
except Exception:
    # Fallback Bcrypt shim using Werkzeug if Flask-Bcrypt / bcrypt C extension
    # is unavailable (useful for CI/dev macOS environments).
    from werkzeug.security import generate_password_hash, check_password_hash

    class Bcrypt:
        def init_app(self, app):
            return None

        def generate_password_hash(self, password):
            # Werkzeug returns a str; Flask-Bcrypt returns bytes. Normalize to bytes
            hashed = generate_password_hash(password)
            return hashed.encode('utf-8') if isinstance(hashed, str) else hashed

        def check_password_hash(self, hashed, password):
            if isinstance(hashed, bytes):
                try:
                    hashed = hashed.decode('utf-8')
                except Exception:
                    pass
            return check_password_hash(hashed, password)
try:
    from flask_migrate import Migrate
except Exception:
    # Provide a no-op Migrate shim for environments without Flask-Migrate
    class Migrate:
        def __init__(self, *args, **kwargs):
            pass

        def init_app(self, app, db=None):
            return None
from datetime import datetime, timezone
from database import db

# Initialize Flask extensions (db is imported from database module)
login_manager = LoginManager()
csrf = CSRFProtect()
bcrypt = Bcrypt()
migrate = Migrate()


def create_app(config_name='development'):
    """
    Create and configure the Flask application instance.
    
    Args:
        config_name (str): Configuration environment name
        
    Returns:
        Flask: Configured Flask application instance
    """
    app = Flask(__name__, 
                template_folder='views',
                static_folder='static')
    
    # Load configuration
    app.config.from_object(get_config(config_name))
    
    # Initialize extensions with app
    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)
    csrf.init_app(app)
    bcrypt.init_app(app)
    
    # Configure Flask-Login
    login_manager.login_view = 'auth.login'
    login_manager.login_message = 'Please log in to access this page.'
    login_manager.login_message_category = 'info'
    
    # User loader for Flask-Login
    from models.user import User
    from models.resource import Resource
    from models.booking import Booking
    from models.review import Review
    from models.message import Message
    
    @login_manager.user_loader
    def load_user(user_id):
        """Load user by ID for Flask-Login."""
        from models.user import User
        return db.session.get(User, int(user_id))
    
    # Register blueprints
    register_blueprints(app)
    
    # Register error handlers
    register_error_handlers(app)
    
    # Create database tables
    with app.app_context():
        db.create_all()
        # Ensure schema changes applied for lightweight runtime migrations
        try:
            from sqlalchemy import inspect
            inspector = inspect(db.engine)
            if 'bookings' in inspector.get_table_names():
                cols = [c['name'] for c in inspector.get_columns('bookings')]
                if 'class_name' not in cols:
                    # Add the class_name column to bookings (SQLite supports ADD COLUMN)
                    try:
                        from sqlalchemy import text
                        db.session.execute(text('ALTER TABLE bookings ADD COLUMN class_name VARCHAR(50)'))
                        db.session.commit()
                    except Exception:
                        db.session.rollback()
        except Exception:
            # If inspection or alter fails, continue without crashing the app
            pass
        # Ensure notifications table exists (create from model if missing)
        try:
            from sqlalchemy import inspect
            inspector = inspect(db.engine)
            if 'notifications' not in inspector.get_table_names():
                try:
                    from models.notification import Notification
                    Notification.__table__.create(bind=db.engine, checkfirst=True)
                except Exception:
                    try:
                        db.session.rollback()
                    except Exception:
                        pass
        except Exception:
            pass
        # TODO: Add default admin user creation
        
    return app


def get_config(config_name):
    """
    Get configuration class based on environment name.
    
    Args:
        config_name (str): Configuration environment name
        
    Returns:
        Config: Configuration class instance
    """
    from config import DevelopmentConfig, ProductionConfig, TestingConfig
    
    config_map = {
        'development': DevelopmentConfig,
        'production': ProductionConfig,
        'testing': TestingConfig
    }
    
    return config_map.get(config_name, DevelopmentConfig)


def register_blueprints(app):
    """
    Register all application blueprints.
    
    Args:
        app (Flask): Flask application instance
    """
    # Import blueprints
    from controllers.auth import auth_bp
    from controllers.resources import resources_bp
    from controllers.bookings import bookings_bp
    from controllers.admin import admin_bp
    from controllers.reviews import reviews_bp
    from controllers.messages import messages_bp
    from controllers.notifications import notifications_bp
    from controllers.ai import ai_bp
    
    # Register blueprints with URL prefixes
    app.register_blueprint(auth_bp, url_prefix='/auth')
    app.register_blueprint(resources_bp, url_prefix='/resources')
    app.register_blueprint(bookings_bp, url_prefix='/bookings')
    app.register_blueprint(admin_bp, url_prefix='/admin')
    app.register_blueprint(reviews_bp, url_prefix='/reviews')
    app.register_blueprint(messages_bp, url_prefix='/messages')
    app.register_blueprint(notifications_bp, url_prefix='/notifications')
    app.register_blueprint(ai_bp, url_prefix='/ai')
    
    # Main routes
    @app.route('/')
    def index():
        """Home page route."""
        from models.resource import ResourceCategory
        resource_categories = list(ResourceCategory)
        return render_template('home.html', resource_categories=resource_categories)
    
    @app.route('/dashboard')
    @login_required
    def dashboard():
        """User dashboard route."""
        from data_access.booking_data_access import BookingDataAccess
        from data_access.review_data_access import ReviewDataAccess
        from data_access.resource_data_access import ResourceDataAccess
        from datetime import datetime, timedelta
        
        # Initialize data access objects
        booking_da = BookingDataAccess()
        review_da = ReviewDataAccess()
        resource_da = ResourceDataAccess()
        
        # Get user statistics
        user_id = current_user.user_id
        
        # Count active bookings (future bookings)
        active_bookings = len([b for b in booking_da.get_user_bookings(user_id) 
                              if b.start_datetime > datetime.now()])
        
        # Count completed bookings
        completed_bookings = len([b for b in booking_da.get_user_bookings(user_id) 
                                 if b.end_datetime < datetime.now()])
        
        # Count reviews given
        reviews_given = len(review_da.get_user_reviews(user_id))
        
        # Mock favorite resources count (can be implemented later)
        favorite_resources = 0
        
        stats = {
            'active_bookings': active_bookings,
            'completed_bookings': completed_bookings,
            'reviews_given': reviews_given,
            'favorite_resources': favorite_resources
        }
        
        # Get recent activity (last 10 bookings and reviews)
        user_bookings = booking_da.get_user_bookings(user_id)
        user_reviews = review_da.get_user_reviews(user_id)
        
        recent_activities = []
        
        # Add booking activities
        for booking in user_bookings[-5:]:
            recent_activities.append({
                'type': 'booking',
                'description': f'Booked {booking.resource.title}',
                'timestamp': booking.created_at or booking.start_datetime
            })
        
        # Add review activities
        for review in user_reviews[-3:]:
            recent_activities.append({
                'type': 'review',
                'description': f'Reviewed {review.resource.title}',
                'timestamp': review.created_at
            })
        
        # Sort by timestamp (most recent first)
        recent_activities.sort(key=lambda x: x['timestamp'], reverse=True)
        
        # Get upcoming bookings
        upcoming_bookings = [b for b in booking_da.get_user_bookings(user_id) 
                           if b.start_datetime > datetime.now()]
        upcoming_bookings.sort(key=lambda x: x.start_datetime)
        
        # Get resource categories for admin/staff
        resource_categories = []
        if current_user.is_admin() or current_user.is_staff():
            # Mock categories - can be implemented with actual category data
            resource_categories = [
                {'name': 'Classrooms', 'count': len(resource_da.get_all_resources()), 'icon': 'door-open'},
                {'name': 'Equipment', 'count': 0, 'icon': 'tools'},
                {'name': 'Labs', 'count': 0, 'icon': 'cpu'}
            ]
        
        return render_template('dashboard.html', 
                             stats=stats,
                             recent_activities=recent_activities,
                             upcoming_bookings=upcoming_bookings,
                             resource_categories=resource_categories)
    
    @app.route('/legal/terms')
    def terms():
        """Terms and conditions page."""
        return render_template('legal/terms.html')
    
    # API routes
    @app.route('/api/resources/<int:resource_id>/availability')
    @login_required  
    def resource_availability(resource_id):
        """API endpoint to check resource availability for a given date."""
        from data_access.resource_data_access import ResourceDataAccess
        from data_access.booking_data_access import BookingDataAccess
        from datetime import datetime, timedelta
        import json
        
        date_str = request.args.get('date')
        if not date_str:
            return jsonify({'error': 'Date parameter is required'}), 400
            
        try:
            # Parse the date
            check_date = datetime.strptime(date_str, '%Y-%m-%d').date()
        except ValueError:
            return jsonify({'error': 'Invalid date format. Use YYYY-MM-DD'}), 400
            
        # Initialize data access
        resource_da = ResourceDataAccess()
        booking_da = BookingDataAccess()
        
        # Get the resource
        resource = resource_da.get_by_id(resource_id)
        if not resource:
            return jsonify({'error': 'Resource not found'}), 404
            
        # Check if resource is available
        if not resource.is_available():
            return jsonify({
                'available': False,
                'reason': 'Resource is currently inactive',
                'time_slots': []
            })
            
        # Get bookings for this resource on the specified date
        bookings = booking_da.get_resource_bookings_for_date(resource_id, check_date)
        
        # Generate available time slots (assuming business hours 8 AM to 6 PM)
        available_slots = []
        current_time = datetime.combine(check_date, datetime.strptime('08:00', '%H:%M').time())
        end_time = datetime.combine(check_date, datetime.strptime('18:00', '%H:%M').time())
        
        while current_time < end_time:
            slot_end = current_time + timedelta(hours=1)
            
            # Check if this slot conflicts with any booking
            is_conflicted = any(
                booking.start_datetime < slot_end and booking.end_datetime > current_time 
                for booking in bookings
            )
            
            if not is_conflicted:
                available_slots.append({
                    'start': current_time.strftime('%H:%M'),
                    'end': slot_end.strftime('%H:%M'),
                    'datetime': current_time.isoformat()
                })
                
            current_time = slot_end
            
        return jsonify({
            'available': len(available_slots) > 0,
            'date': date_str,
            'resource_id': resource_id,
            'resource_name': resource.title,
            'time_slots': available_slots
        })


def register_error_handlers(app):
    """
    Register custom error handlers.
    
    Args:
        app (Flask): Flask application instance
    """
    @app.errorhandler(404)
    def not_found_error(error):
        """Handle 404 errors."""
        return render_template('errors/404.html'), 404
    
    @app.errorhandler(500)
    def internal_error(error):
        """Handle 500 errors."""
        db.session.rollback()
        return render_template('errors/500.html'), 500
    
    @app.errorhandler(403)
    def forbidden_error(error):
        """Handle 403 errors."""
        return render_template('errors/403.html'), 403

    # Template context processors
    @app.context_processor
    def inject_now():
        """Inject current datetime into all templates."""
        return {'now': datetime.now(timezone.utc)}
    
    return app


if __name__ == '__main__':
    """Run the application in development mode."""
    app = create_app('development')
    app.run(debug=True, host='0.0.0.0', port=5002)
