"""
Development Guide for Campus Resource Hub

This guide provides comprehensive information for developers working on
the Campus Resource Hub project, including setup, architecture, coding
standards, and contribution guidelines.
"""

# Development Guide

## Table of Contents

1. [Development Environment Setup](#development-environment-setup)
2. [Project Architecture](#project-architecture)
3. [Coding Standards](#coding-standards)
4. [Development Workflow](#development-workflow)
5. [Testing Guidelines](#testing-guidelines)
6. [Database Development](#database-development)
7. [Frontend Development](#frontend-development)
8. [AI Integration Development](#ai-integration-development)
9. [API Development](#api-development)
10. [Performance Guidelines](#performance-guidelines)
11. [Security Guidelines](#security-guidelines)
12. [Debugging and Troubleshooting](#debugging-and-troubleshooting)

## Development Environment Setup

### Prerequisites

1. **Python 3.8+** (Recommended: 3.11)
2. **Git** for version control
3. **Virtual environment** management
4. **IDE/Editor** (Recommended: VS Code, PyCharm)
5. **Database** (SQLite for development, PostgreSQL for production)

### Initial Setup

1. **Clone Repository**
   ```bash
   git clone <repository-url>
   cd "Final Project_AiDD"
   ```

2. **Create Virtual Environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # Linux/macOS
   # or
   venv\Scripts\activate  # Windows
   ```

3. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   pip install -r requirements-dev.txt
   ```

4. **Environment Configuration**
   ```bash
   cp .env.example .env
   # Edit .env with your development settings
   ```

5. **Initialize Database**
   ```bash
   cd src
   python -c "from app import create_app, db; app = create_app(); app.app_context().push(); db.create_all()"
   ```

6. **Run Development Server**
   ```bash
   export FLASK_ENV=development
   python app.py
   ```

### Development Tools Setup

#### VS Code Configuration

Create `.vscode/settings.json`:
```json
{
    "python.defaultInterpreterPath": "./venv/bin/python",
    "python.linting.enabled": true,
    "python.linting.pylintEnabled": false,
    "python.linting.flake8Enabled": true,
    "python.formatting.provider": "black",
    "python.formatting.blackArgs": ["--line-length", "88"],
    "python.testing.pytestEnabled": true,
    "python.testing.pytestArgs": ["tests/"],
    "files.exclude": {
        "**/__pycache__": true,
        "**/*.pyc": true,
        ".pytest_cache": true
    }
}
```

#### Pre-commit Hooks

```bash
# Install pre-commit
pip install pre-commit

# Install hooks
pre-commit install

# Test hooks
pre-commit run --all-files
```

Create `.pre-commit-config.yaml`:
```yaml
repos:
  - repo: https://github.com/psf/black
    rev: 23.11.0
    hooks:
      - id: black
        language_version: python3
        
  - repo: https://github.com/pycqa/flake8
    rev: 6.1.0
    hooks:
      - id: flake8
        
  - repo: https://github.com/pycqa/isort
    rev: 5.12.0
    hooks:
      - id: isort
        
  - repo: https://github.com/pre-commit/pre-commit-hooks
    rev: v4.5.0
    hooks:
      - id: trailing-whitespace
      - id: end-of-file-fixer
      - id: check-yaml
      - id: check-added-large-files
```

## Project Architecture

### Directory Structure

```
src/
├── app.py                 # Main application entry point
├── config.py             # Configuration management
├── models/               # SQLAlchemy models
│   ├── __init__.py
│   ├── user.py          # User model
│   ├── resource.py      # Resource model
│   ├── booking.py       # Booking model
│   └── message.py       # Message model
├── data_access/         # Data access layer
│   ├── __init__.py
│   ├── base.py         # Base data access class
│   ├── user_da.py      # User data operations
│   ├── resource_da.py  # Resource data operations
│   └── booking_da.py   # Booking data operations
├── controllers/         # Flask blueprints
│   ├── __init__.py
│   ├── auth.py         # Authentication routes
│   ├── resources.py    # Resource routes
│   ├── bookings.py     # Booking routes
│   ├── admin.py        # Admin routes
│   ├── reviews.py      # Review routes
│   └── ai.py           # AI integration routes
├── views/              # Jinja2 templates
│   ├── base.html       # Base template
│   ├── home.html       # Homepage
│   ├── auth/           # Authentication templates
│   ├── resources/      # Resource templates
│   ├── bookings/       # Booking templates
│   ├── admin/          # Admin templates
│   └── components/     # Reusable components
├── static/             # Static assets
│   ├── css/           # Stylesheets
│   ├── js/            # JavaScript files
│   └── images/        # Image assets
├── ai_integration/     # AI services
│   ├── __init__.py
│   ├── mcp_server.py  # MCP server implementation
│   ├── ai_services.py # AI service classes
│   └── context_manager.py # AI context management
└── tests/             # Test suite
    ├── conftest.py    # Pytest configuration
    ├── test_user.py   # User tests
    └── test_integration.py # Integration tests
```

### Architecture Patterns

#### MVC Pattern
- **Models**: SQLAlchemy models in `models/`
- **Views**: Jinja2 templates in `views/`
- **Controllers**: Flask blueprints in `controllers/`

#### Data Access Layer
- Separate data access classes for each model
- Centralized database operations
- Query optimization and caching

#### Service Layer
- Business logic separated from controllers
- AI services for intelligent features
- External service integrations

## Coding Standards

### Python Style Guide

Follow PEP 8 with these specific guidelines:

#### Code Formatting
```python
# Use Black formatter with 88 character line length
# Configure in pyproject.toml:
[tool.black]
line-length = 88
target-version = ['py38']
include = '\.pyi?$'
```

#### Import Organization
```python
# Standard library imports
import os
import sys
from datetime import datetime

# Third-party imports
from flask import Flask, request, jsonify
from sqlalchemy import Column, Integer, String

# Local imports
from models.user import User
from data_access.user_da import UserDataAccess
```

#### Naming Conventions
```python
# Classes: PascalCase
class UserDataAccess:
    pass

# Functions and variables: snake_case
def get_user_by_id(user_id):
    return user_data

# Constants: UPPER_SNAKE_CASE
DEFAULT_PAGE_SIZE = 20

# Private methods: _leading_underscore
def _validate_input(self, data):
    pass
```

#### Docstrings
```python
def create_booking(self, resource_id: int, user_id: int, 
                  start_time: datetime, end_time: datetime) -> Booking:
    """
    Create a new booking for a resource.
    
    Args:
        resource_id: ID of the resource to book
        user_id: ID of the user making the booking
        start_time: Booking start time
        end_time: Booking end time
        
    Returns:
        The created Booking object
        
    Raises:
        ValueError: If the time slot is invalid
        ResourceNotAvailableError: If the resource is not available
    """
    # Implementation here
    pass
```

#### Type Hints
```python
from typing import List, Optional, Dict, Any

def get_user_bookings(self, user_id: int, 
                     limit: Optional[int] = None) -> List[Booking]:
    """Get bookings for a user."""
    pass

def process_search_query(self, query: str) -> Dict[str, Any]:
    """Process a search query and return results."""
    pass
```

### JavaScript Style Guide

#### Code Style
```javascript
// Use camelCase for variables and functions
const userName = 'john_doe';
const getUserData = () => { /* ... */ };

// Use PascalCase for classes
class BookingManager {
    constructor() {
        this.bookings = [];
    }
}

// Use UPPER_SNAKE_CASE for constants
const API_BASE_URL = '/api/v1';
const MAX_RETRY_ATTEMPTS = 3;
```

#### ES6+ Features
```javascript
// Use const/let instead of var
const users = [];
let currentUser = null;

// Use arrow functions
const fetchUsers = async () => {
    try {
        const response = await fetch('/api/users');
        return await response.json();
    } catch (error) {
        console.error('Error fetching users:', error);
    }
};

// Use template literals
const message = `Welcome, ${userName}!`;

// Use destructuring
const { name, email } = user;
const [first, ...rest] = items;
```

### CSS/SCSS Guidelines

#### BEM Methodology
```css
/* Block */
.booking-form { }

/* Element */
.booking-form__input { }
.booking-form__button { }

/* Modifier */
.booking-form--error { }
.booking-form__button--disabled { }
```

#### Custom Properties
```css
:root {
    --primary-color: #007bff;
    --secondary-color: #6c757d;
    --success-color: #28a745;
    --warning-color: #ffc107;
    --danger-color: #dc3545;
    --font-family-sans: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
}
```

## Development Workflow

### Git Workflow

#### Branch Naming
```bash
# Feature branches
feature/user-authentication
feature/ai-recommendations

# Bug fix branches
bugfix/login-validation
bugfix/booking-conflicts

# Hotfix branches
hotfix/security-patch
hotfix/critical-bug

# Release branches
release/v1.1.0
```

#### Commit Messages
```bash
# Format: type(scope): description

feat(auth): add password reset functionality
fix(booking): resolve double-booking issue
docs(api): update authentication endpoints
style(css): improve responsive design
refactor(data): optimize database queries
test(user): add unit tests for user model
chore(deps): update Flask to 3.0.0
```

#### Pull Request Process

1. **Create Feature Branch**
   ```bash
   git checkout -b feature/new-feature
   ```

2. **Develop and Test**
   ```bash
   # Make changes
   git add .
   git commit -m "feat(scope): description"
   
   # Run tests
   pytest
   
   # Check code quality
   black src/
   flake8 src/
   ```

3. **Push and Create PR**
   ```bash
   git push origin feature/new-feature
   # Create pull request on GitHub
   ```

4. **Code Review Checklist**
   - [ ] Code follows style guidelines
   - [ ] Tests are included and passing
   - [ ] Documentation is updated
   - [ ] No security vulnerabilities
   - [ ] Performance impact considered

### Development Tasks

#### Adding New Features

1. **Create Model** (if needed)
   ```python
   # models/new_model.py
   from sqlalchemy import Column, Integer, String
   from models import db
   
   class NewModel(db.Model):
       __tablename__ = 'new_models'
       
       id = Column(Integer, primary_key=True)
       name = Column(String(100), nullable=False)
   ```

2. **Create Data Access Layer**
   ```python
   # data_access/new_model_da.py
   from data_access.base import BaseDataAccess
   from models.new_model import NewModel
   
   class NewModelDataAccess(BaseDataAccess):
       model = NewModel
   ```

3. **Create Controller**
   ```python
   # controllers/new_feature.py
   from flask import Blueprint, request, jsonify
   from data_access.new_model_da import NewModelDataAccess
   
   new_feature_bp = Blueprint('new_feature', __name__)
   
   @new_feature_bp.route('/api/new-feature', methods=['GET'])
   def get_new_feature():
       # Implementation
       pass
   ```

4. **Create Templates**
   ```html
   <!-- views/new_feature/index.html -->
   {% extends "base.html" %}
   
   {% block content %}
   <div class="new-feature">
       <!-- Template content -->
   </div>
   {% endblock %}
   ```

5. **Add Tests**
   ```python
   # tests/test_new_feature.py
   import pytest
   from app import create_app
   
   class TestNewFeature:
       def test_new_feature_endpoint(self, client):
           response = client.get('/api/new-feature')
           assert response.status_code == 200
   ```

## Testing Guidelines

### Test Structure

#### Unit Tests
```python
# tests/test_models.py
import pytest
from models.user import User

class TestUserModel:
    def test_user_creation(self):
        user = User(
            name="Test User",
            email="test@example.com"
        )
        assert user.name == "Test User"
        assert user.email == "test@example.com"
    
    def test_password_hashing(self):
        user = User(name="Test", email="test@example.com")
        user.set_password("password123")
        
        assert user.password_hash is not None
        assert user.check_password("password123")
        assert not user.check_password("wrongpassword")
```

#### Integration Tests
```python
# tests/test_api.py
import pytest
import json

class TestAPI:
    def test_user_registration_flow(self, client):
        # Test registration
        response = client.post('/auth/register', data={
            'name': 'Test User',
            'email': 'test@example.com',
            'password': 'password123'
        })
        assert response.status_code == 200
        
        # Test login
        response = client.post('/auth/login', data={
            'email': 'test@example.com',
            'password': 'password123'
        })
        assert response.status_code == 200
```

#### Test Fixtures
```python
# tests/conftest.py
import pytest
from app import create_app, db
from config import TestingConfig

@pytest.fixture
def app():
    app = create_app(TestingConfig)
    
    with app.app_context():
        db.create_all()
        yield app
        db.drop_all()

@pytest.fixture
def client(app):
    return app.test_client()

@pytest.fixture
def sample_user():
    return {
        'name': 'Test User',
        'email': 'test@example.com',
        'password': 'password123'
    }
```

### Test Commands

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=src --cov-report=html

# Run specific test file
pytest tests/test_user.py

# Run tests with specific marker
pytest -m "not slow"

# Run tests in parallel
pytest -n auto

# Verbose output
pytest -v

# Stop on first failure
pytest -x
```

## Database Development

### Migrations

#### Creating Migrations
```python
# Using Flask-Migrate (when added)
flask db init
flask db migrate -m "Initial migration"
flask db upgrade
```

#### Manual Schema Changes
```python
# In development, you can recreate tables
def reset_database():
    db.drop_all()
    db.create_all()
    seed_data()
```

### Database Seeding

```python
# data/seed.py
from models.user import User, UserRole
from models.resource import Resource, ResourceCategory

def seed_data():
    """Seed the database with initial data."""
    
    # Create admin user
    admin = User(
        name="Admin User",
        email="admin@example.com",
        role=UserRole.ADMINISTRATOR,
        department="IT"
    )
    admin.set_password("admin123")
    db.session.add(admin)
    
    # Create sample resources
    conference_room = Resource(
        title="Main Conference Room",
        description="Large conference room with projector",
        category=ResourceCategory.CONFERENCE_ROOM,
        location="Building A, Floor 2",
        capacity=20,
        price_per_hour=25.0
    )
    db.session.add(conference_room)
    
    db.session.commit()
    print("Database seeded successfully!")

if __name__ == "__main__":
    from app import create_app
    app = create_app()
    with app.app_context():
        seed_data()
```

### Query Optimization

#### Efficient Queries
```python
# Use joins instead of separate queries
users_with_bookings = db.session.query(User)\
    .join(Booking)\
    .filter(Booking.status == BookingStatus.CONFIRMED)\
    .all()

# Use pagination for large datasets
def get_resources_paginated(page=1, per_page=20):
    return Resource.query.paginate(
        page=page, 
        per_page=per_page, 
        error_out=False
    )

# Use select specific columns
resource_names = db.session.query(Resource.title)\
    .filter(Resource.is_active == True)\
    .all()
```

#### Database Indexes
```python
# Add indexes for frequently queried columns
class Resource(db.Model):
    __tablename__ = 'resources'
    
    title = Column(String(200), index=True)  # Index for search
    category = Column(Enum(ResourceCategory), index=True)  # Index for filtering
    created_at = Column(DateTime, index=True)  # Index for sorting
```

## Frontend Development

### JavaScript Development

#### Module Organization
```javascript
// static/js/modules/booking.js
export class BookingManager {
    constructor() {
        this.bookings = new Map();
        this.init();
    }
    
    init() {
        this.bindEvents();
        this.loadBookings();
    }
    
    bindEvents() {
        document.addEventListener('DOMContentLoaded', () => {
            this.setupEventListeners();
        });
    }
}

// static/js/app.js
import { BookingManager } from './modules/booking.js';
import { SearchManager } from './modules/search.js';

class App {
    constructor() {
        this.bookingManager = new BookingManager();
        this.searchManager = new SearchManager();
    }
}

new App();
```

#### AJAX Patterns
```javascript
// Utility function for API calls
async function apiCall(url, options = {}) {
    const defaultOptions = {
        headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': getCSRFToken()
        }
    };
    
    const response = await fetch(url, { ...defaultOptions, ...options });
    
    if (!response.ok) {
        throw new Error(`API call failed: ${response.statusText}`);
    }
    
    return await response.json();
}

// Usage
async function createBooking(bookingData) {
    try {
        const result = await apiCall('/api/bookings', {
            method: 'POST',
            body: JSON.stringify(bookingData)
        });
        
        showSuccessMessage('Booking created successfully!');
        return result;
    } catch (error) {
        showErrorMessage('Failed to create booking');
        console.error(error);
    }
}
```

### CSS Development

#### Component Styling
```scss
// static/css/components/_booking-form.scss
.booking-form {
    background: white;
    border-radius: 8px;
    box-shadow: 0 2px 10px rgba(0, 0, 0, 0.1);
    padding: 2rem;
    
    &__header {
        margin-bottom: 1.5rem;
        border-bottom: 1px solid #eee;
        padding-bottom: 1rem;
    }
    
    &__title {
        font-size: 1.5rem;
        font-weight: 600;
        color: #333;
    }
    
    &__field {
        margin-bottom: 1rem;
        
        &--error {
            .booking-form__input {
                border-color: #dc3545;
            }
        }
    }
    
    &__input {
        width: 100%;
        padding: 0.75rem;
        border: 1px solid #ddd;
        border-radius: 4px;
        font-size: 1rem;
        
        &:focus {
            outline: none;
            border-color: #007bff;
            box-shadow: 0 0 0 2px rgba(0, 123, 255, 0.25);
        }
    }
    
    &__button {
        background: #007bff;
        color: white;
        border: none;
        padding: 0.75rem 2rem;
        border-radius: 4px;
        font-size: 1rem;
        cursor: pointer;
        transition: background-color 0.2s;
        
        &:hover {
            background: #0056b3;
        }
        
        &:disabled {
            background: #6c757d;
            cursor: not-allowed;
        }
    }
}
```

#### Responsive Design
```scss
// Mobile-first approach
.resource-grid {
    display: grid;
    grid-template-columns: 1fr;
    gap: 1rem;
    
    @media (min-width: 768px) {
        grid-template-columns: repeat(2, 1fr);
    }
    
    @media (min-width: 1024px) {
        grid-template-columns: repeat(3, 1fr);
    }
    
    @media (min-width: 1200px) {
        grid-template-columns: repeat(4, 1fr);
    }
}
```

## AI Integration Development

### Adding New AI Services

1. **Define Service Class**
   ```python
   # ai_integration/ai_services.py
   class NewAIService:
       def __init__(self, mcp_client):
           self.mcp_client = mcp_client
       
       async def process_request(self, input_data):
           context = self.build_context(input_data)
           response = await self.mcp_client.call_tool("new_tool", context)
           return self.format_response(response)
   ```

2. **Add MCP Tool**
   ```python
   # ai_integration/mcp_server.py
   @server.tool("new_tool")
   async def new_tool(args):
       # Process with AI model
       result = await ai_model.process(args)
       return result
   ```

3. **Create API Endpoint**
   ```python
   # controllers/ai.py
   @ai_bp.route('/api/new-ai-feature', methods=['POST'])
   @login_required
   async def new_ai_feature():
       data = request.get_json()
       result = await new_ai_service.process_request(data)
       return jsonify(result)
   ```

### AI Testing

```python
# tests/test_ai_integration.py
import pytest
from unittest.mock import AsyncMock

class TestAIServices:
    @pytest.mark.asyncio
    async def test_ai_service(self, mock_mcp_client):
        mock_mcp_client.call_tool = AsyncMock(return_value={
            "response": "Test response"
        })
        
        service = NewAIService(mock_mcp_client)
        result = await service.process_request({"query": "test"})
        
        assert result["response"] == "Test response"
        mock_mcp_client.call_tool.assert_called_once()
```

## Performance Guidelines

### Database Performance

#### Query Optimization
```python
# Use eager loading to avoid N+1 queries
bookings = db.session.query(Booking)\
    .options(joinedload(Booking.resource))\
    .options(joinedload(Booking.user))\
    .all()

# Use indexes for frequently queried columns
class Resource(db.Model):
    title = Column(String(200), index=True)
    category = Column(Enum(ResourceCategory), index=True)
    
    __table_args__ = (
        Index('ix_resource_category_location', 'category', 'location'),
    )
```

#### Caching Strategy
```python
from flask_caching import Cache

cache = Cache()

@cache.memoize(timeout=300)
def get_popular_resources():
    return db.session.query(Resource)\
        .order_by(Resource.booking_count.desc())\
        .limit(10)\
        .all()

# Cache invalidation
@cache.delete_memoized(get_popular_resources)
def update_resource(resource_id, data):
    # Update resource
    pass
```

### Frontend Performance

#### JavaScript Optimization
```javascript
// Use debouncing for search
function debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}

const debouncedSearch = debounce(performSearch, 300);

// Lazy loading for images
function setupLazyLoading() {
    const images = document.querySelectorAll('img[data-src]');
    const imageObserver = new IntersectionObserver((entries, observer) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                const img = entry.target;
                img.src = img.dataset.src;
                img.classList.remove('lazy');
                imageObserver.unobserve(img);
            }
        });
    });
    
    images.forEach(img => imageObserver.observe(img));
}
```

## Security Guidelines

### Input Validation

```python
from marshmallow import Schema, fields, validates, ValidationError

class BookingSchema(Schema):
    resource_id = fields.Integer(required=True)
    start_datetime = fields.DateTime(required=True)
    end_datetime = fields.DateTime(required=True)
    purpose = fields.String(required=True, validate=Length(min=1, max=200))
    
    @validates('start_datetime')
    def validate_start_time(self, value):
        if value < datetime.utcnow():
            raise ValidationError('Start time cannot be in the past')
    
    @validates('end_datetime')
    def validate_end_time(self, value):
        if value <= self.context['start_datetime']:
            raise ValidationError('End time must be after start time')

# Usage in controller
@bookings_bp.route('/create', methods=['POST'])
@login_required
def create_booking():
    schema = BookingSchema()
    try:
        data = schema.load(request.get_json())
    except ValidationError as err:
        return jsonify({'errors': err.messages}), 400
    
    # Process valid data
```

### Authentication & Authorization

```python
from functools import wraps
from flask_login import current_user

def require_role(role):
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if not current_user.is_authenticated:
                return redirect(url_for('auth.login'))
            
            if current_user.role != role:
                abort(403)
            
            return f(*args, **kwargs)
        return decorated_function
    return decorator

# Usage
@admin_bp.route('/dashboard')
@require_role(UserRole.ADMINISTRATOR)
def admin_dashboard():
    return render_template('admin/dashboard.html')
```

### CSRF Protection

```html
<!-- Include CSRF token in forms -->
<form method="POST">
    {{ csrf_token() }}
    <!-- Form fields -->
</form>

<!-- For AJAX requests -->
<script>
function getCSRFToken() {
    return document.querySelector('meta[name=csrf-token]').getAttribute('content');
}

fetch('/api/endpoint', {
    method: 'POST',
    headers: {
        'X-CSRFToken': getCSRFToken(),
        'Content-Type': 'application/json'
    },
    body: JSON.stringify(data)
});
</script>
```

## Debugging and Troubleshooting

### Logging Setup

```python
import logging
from logging.handlers import RotatingFileHandler

def setup_logging(app):
    if not app.debug:
        if not os.path.exists('logs'):
            os.mkdir('logs')
        
        file_handler = RotatingFileHandler(
            'logs/campus_resource_hub.log',
            maxBytes=10240000,
            backupCount=10
        )
        
        file_handler.setFormatter(logging.Formatter(
            '%(asctime)s %(levelname)s: %(message)s [in %(pathname)s:%(lineno)d]'
        ))
        
        file_handler.setLevel(logging.INFO)
        app.logger.addHandler(file_handler)
        app.logger.setLevel(logging.INFO)
        app.logger.info('Campus Resource Hub startup')

# Usage in app.py
setup_logging(app)
```

### Debug Utilities

```python
# Debug decorator
def debug_time(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        start = time.time()
        result = func(*args, **kwargs)
        end = time.time()
        app.logger.debug(f'{func.__name__} took {end - start:.2f} seconds')
        return result
    return wrapper

# Database query logging
import sqlalchemy
sqlalchemy.engine.Engine.logger.setLevel(logging.INFO)
```

### Common Issues

#### Database Connection Issues
```python
# Test database connection
try:
    db.session.execute(text('SELECT 1'))
    app.logger.info('Database connection successful')
except Exception as e:
    app.logger.error(f'Database connection failed: {e}')
```

#### Template Debugging
```html
<!-- Debug template variables -->
{% if config.DEBUG %}
<div class="debug-info">
    <h3>Debug Information</h3>
    <pre>{{ debug_info | pprint }}</pre>
</div>
{% endif %}
```

#### JavaScript Debugging
```javascript
// Debug mode logging
const DEBUG = {{ 'true' if config.DEBUG else 'false' }};

function debugLog(message, data = null) {
    if (DEBUG) {
        console.log(`[DEBUG] ${message}`, data);
    }
}

// Error boundary for async functions
async function safeAsyncCall(asyncFunction, ...args) {
    try {
        return await asyncFunction(...args);
    } catch (error) {
        console.error('Async operation failed:', error);
        // Report to error tracking service
        if (window.Sentry) {
            Sentry.captureException(error);
        }
        throw error;
    }
}
```

---

This development guide provides the foundation for contributing to the Campus Resource Hub project. For additional information, refer to the [README.md](../README.md) and other documentation files.
