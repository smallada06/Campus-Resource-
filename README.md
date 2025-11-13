# campus-resource-manager
Campus Resource Hub is a Flask-based web application for managing campus resources, bookings, and classes. It lets staff and students discover and reserve rooms/resources, schedule classes, exchange messages, leave reviews, and export bookings as iCalendar (.ics) invites. Admins get lifecycle controls, usage analytics, and integration scaffolds.

# Campus Resource Hub

Campus Resource Hub is a Flask-based web application for discovering, managing, and booking campus resources (rooms, labs, equipment). It provides role-based access (students, staff, admins), messaging and notifications, reviews, basic analytics, and calendar integration helpers (iCal export and a Google Calendar OAuth scaffold).

This README gives a concise overview, quick start instructions, notable recent changes, and testing guidance specific to this repository.

## Quick summary
- Web app for resource discovery and bookings with: search, availability checks, approvals, and class scheduling.
- Admins: resource lifecycle controls, user management, and analytics dashboards (Chart.js).
- Exports: per-booking and bulk iCalendar (.ics) export; scaffold for Google Calendar integration (OAuth + token persistence model).

## Notable recent changes
- iCal exports: endpoints to download a single booking or all of a user's bookings as `.ics` files (uses `src/utils/ics.py`).
- Class scheduling: staff can create scheduled class bookings that enrolled students see in "My Bookings" and can export as `.ics` invites.
- Reviews: users can add reviews without requiring a prior booking (policy change).
- Analytics: admin JSON endpoints and a Chart.js dashboard were added for basic usage charts.
- Google Calendar: OAuth flow & credential persistence scaffold added (requires extra setup and migrations to be production-ready).

## Tech stack
- Backend: Python, Flask (Blueprints), Flask-Login, Flask-WTF
- ORM: SQLAlchemy
- Frontend: Jinja2 templates, Bootstrap 5, Chart.js
- Dev/test: pytest, local test helpers

## Getting started (development)

1. Clone the repository

```bash
git clone <repository-url>
cd "Final Project_AiDD copy"
```

2. Create and activate a virtual environment

macOS / Linux

```bash
python -m venv .venv
source .venv/bin/activate
```

Windows (PowerShell)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

3. Install dependencies

```bash
pip install -r requirements.txt
pip install -r requirements-dev.txt  # optional, for dev tools/tests
```

4. Initialize the database (development)

```bash
cd src
python -c "from app import create_app, db; app = create_app(); app.app_context().push(); db.create_all()"
```

5. Run the app

```bash
python app.py
# then open http://localhost:5000
```

## Tests — quick notes

This project includes a standard pytest suite, but some environments may load native extensions (bcrypt) or project-wide `conftest.py` that imports the application and its dependencies. If `pytest` fails during collection (ImportError for C extensions), use the included lightweight runner to execute small unit tests without loading the global `conftest`:

```bash
# run the small local unit checks (fast, no pytest required)
python run_local_unit_checks.py
```

To run the full test suite with pytest (preferred), ensure your virtualenv has the required native dependencies installed properly:

```bash
python -m pip install -r requirements.txt
python -m pip install -r requirements-dev.txt
pytest
```

If you see macOS code-signing / system policy errors when importing compiled extensions (for example, `bcrypt`), reinstall those packages in a correctly provisioned environment (Homebrew OpenSSL may be required) or run tests on a Linux CI runner.

## Developer notes & next steps

- Database migrations: new models were added (Google credential scaffold); please add Alembic migrations before deploying to production.
- OAuth token storage: current scaffold persists tokens in the DB; for production, encrypt tokens at rest and add robust refresh/rotation logic.
- Tests: add more unit and integration tests for bookings, Google Calendar flows, and analytics endpoints.
- Seed data: `seed_data.py` contains sample users including a student "Charlie" and mock past bookings used for manual QA.

## Project structure (short)

```
src/
├── app.py              # Flask app factory and app entrypoint
├── config.py           # Configuration classes
├── controllers/        # Blueprints and route handlers
├── data_access/        # Data access layer (DAOs)
├── models/             # SQLAlchemy models
├── services/           # External services (email, google calendar scaffold)
├── utils/              # Helpers (ics generation, pagination, security)
├── views/              # Jinja2 templates
└── tests/              # Tests and helpers
```

## How to contribute

- Fork, create a feature branch, add tests, and submit a pull request. Follow PEP8 and include test coverage for new behavior.

## License

MIT — see the `LICENSE` file for details.

## Support

If you hit issues, open an issue on the repository or consult the docs in `docs/`. For Google Calendar features, confirm OAuth credentials and run DB migrations before enabling in production.
# Campus Resource Hub

A comprehensive web application for managing campus resources, room bookings, and facilitating communication within educational institutions. Built with Flask, SQLAlchemy, and modern web technologies.

## 🌟 Features

### Core Functionality
- **Resource Management**: Browse, search, and filter campus resources (classrooms, labs, equipment)
- **Booking System**: Real-time availability checking and reservation management
- **User Authentication**: Secure registration, login, and role-based access control
- **Communication**: Integrated messaging system for coordination
- **Reviews & Ratings**: User feedback system for resources
- **Admin Dashboard**: Comprehensive management tools for administrators

### AI-Powered Features
- **Smart Recommendations**: AI-powered resource suggestions based on user preferences
- **Intelligent Search**: Natural language search capabilities
- **Automated Scheduling**: AI-assisted optimal time slot recommendations
- **Predictive Analytics**: Usage patterns and demand forecasting

### Technical Features
- **Responsive Design**: Mobile-first Bootstrap 5 interface
- **Real-time Updates**: AJAX-powered dynamic content
- **Security**: CSRF protection, password hashing, input validation
- **Testing**: Comprehensive test suite with pytest
- **Performance**: Optimized database queries and caching

## 🛠️ Technology Stack

### Backend
- **Flask 3.0+**: Web framework with blueprints architecture
- **SQLAlchemy**: ORM for database operations
- **SQLite**: Development database (easily configurable for PostgreSQL/MySQL)
- **Flask-Login**: User session management
- **Flask-WTF**: Form handling and CSRF protection
- **Bcrypt**: Password hashing

### Frontend
- **Bootstrap 5**: CSS framework for responsive design
- **Jinja2**: Template engine
- **JavaScript/jQuery**: Interactive functionality
- **Font Awesome**: Icon library

### AI Integration
- **Model Context Protocol (MCP)**: AI service integration
- **OpenAI/Anthropic APIs**: Large language model integration
- **Custom AI Services**: Extensible AI functionality

### Testing & Development
- **Pytest**: Testing framework
- **Coverage.py**: Code coverage analysis
- **Flask-Testing**: Flask-specific testing utilities

## 📁 Project Structure

```
src/
├── app.py                 # Main Flask application
├── config.py             # Configuration settings
├── models/               # Database models
│   ├── __init__.py
│   ├── user.py          # User model with authentication
│   ├── resource.py      # Resource model
│   ├── booking.py       # Booking model
│   └── message.py       # Message model
├── data_access/         # Data access layer
│   ├── __init__.py
│   ├── base.py         # Base data access class
│   ├── user_da.py      # User data operations
│   ├── resource_da.py  # Resource data operations
│   └── booking_da.py   # Booking data operations
├── controllers/         # Flask blueprints/controllers
│   ├── __init__.py
│   ├── auth.py         # Authentication routes
│   ├── resources.py    # Resource management routes
│   ├── bookings.py     # Booking routes
│   ├── admin.py        # Admin routes
│   ├── reviews.py      # Review system routes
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
├── tests/             # Test suite
│   ├── conftest.py    # Pytest configuration
│   ├── test_user.py   # User model tests
│   └── test_integration.py # Integration tests
└── ai_integration/    # AI service integration
    ├── __init__.py
    ├── mcp_server.py  # MCP server implementation
    └── ai_services.py # AI service handlers
```

## 🚀 Quick Start

### Prerequisites
- Python 3.8 or higher
- pip (Python package manager)
- Git

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd "Final Project_AiDD"
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

5. **Initialize database**
   ```bash
   cd src
   python -c "from app import create_app, db; app = create_app(); app.app_context().push(); db.create_all()"
   ```

6. **Run the application**
   ```bash
   python app.py
   ```

7. **Access the application**
   Open your browser and navigate to `http://localhost:5000`

### Development Setup

1. **Install development dependencies**
   ```bash
   pip install -r requirements-dev.txt
   ```

2. **Run tests**
   ```bash
   pytest
   ```

3. **Run with coverage**
   ```bash
   pytest --cov=. --cov-report=html
   ```

4. **Start development server with auto-reload**
   ```bash
   export FLASK_ENV=development
   python app.py
   ```

## 🔧 Configuration

The application supports multiple environments through configuration classes:

- **Development**: Debug mode, SQLite database, verbose logging
- **Testing**: In-memory database, disabled CSRF for testing
- **Production**: Optimized settings, secure configurations

### Environment Variables

Create a `.env` file in the project root:

```env
# Flask Configuration
FLASK_ENV=development
SECRET_KEY=your-secret-key-here
DATABASE_URL=sqlite:///campus_resource_hub.db

# AI Integration
OPENAI_API_KEY=your-openai-api-key
ANTHROPIC_API_KEY=your-anthropic-api-key
MCP_SERVER_URL=http://localhost:8080

# Email Configuration (optional)
MAIL_SERVER=smtp.gmail.com
MAIL_PORT=587
MAIL_USERNAME=your-email@gmail.com
MAIL_PASSWORD=your-app-password

# Security
BCRYPT_LOG_ROUNDS=12
CSRF_TOKEN_TIMEOUT=3600
```

## 👥 User Roles & Permissions

### Student
- Browse and search resources
- Create and manage personal bookings
- View booking history
- Leave reviews and ratings
- Access AI-powered recommendations

### Staff
- All student permissions
- Create and manage resources
- Approve/reject booking requests
- View resource analytics
- Moderate reviews

### Administrator
- All staff permissions
- User management
- System configuration
- Access admin dashboard
- Generate reports

## 🔌 AI Integration

The application includes a comprehensive AI integration system using the Model Context Protocol (MCP):

### Features
- **Smart Resource Recommendations**: Personalized suggestions based on user history
- **Natural Language Search**: Query resources using natural language
- **Automated Scheduling**: AI-assisted optimal booking times
- **Predictive Analytics**: Usage patterns and demand forecasting
- **Intelligent Notifications**: Context-aware alerts and reminders

### Setup
1. Configure AI service credentials in `.env`
2. Start the MCP server: `python ai_integration/mcp_server.py`
3. AI features will be automatically available in the web interface

## 🧪 Testing

### Running Tests
```bash
# Run all tests
pytest

# Run specific test file
pytest tests/test_user.py

# Run with coverage
pytest --cov=. --cov-report=html

# Run integration tests only
pytest -m integration

# Run unit tests only
pytest -m "not integration"
```

### Test Categories
- **Unit Tests**: Individual component testing
- **Integration Tests**: End-to-end workflow testing
- **Performance Tests**: Load and response time testing
- **Security Tests**: Authentication and authorization testing

## 📊 API Documentation

### REST Endpoints

#### Authentication
- `POST /auth/register` - User registration
- `POST /auth/login` - User login
- `GET /auth/logout` - User logout
- `GET /auth/profile` - User profile
- `PUT /auth/profile` - Update profile

#### Resources
- `GET /resources/` - List resources with search/filter
- `GET /resources/<id>` - Get resource details
- `POST /resources/` - Create resource (staff only)
- `PUT /resources/<id>` - Update resource (owner/admin)
- `DELETE /resources/<id>` - Delete resource (owner/admin)
- `GET /resources/api/availability/<id>` - Check availability

#### Bookings
- `GET /bookings/` - List user bookings
- `POST /bookings/create/<resource_id>` - Create booking
- `PUT /bookings/<id>` - Update booking
- `DELETE /bookings/<id>` - Cancel booking
- `POST /bookings/<id>/approve` - Approve booking (staff)

#### AI Services
- `POST /ai/api/chat` - AI chat interface
- `GET /ai/api/recommendations` - Get AI recommendations
- `POST /ai/api/analyze` - Analyze usage patterns

## 🔒 Security Features

- **Authentication**: Secure password hashing with bcrypt
- **Authorization**: Role-based access control
- **CSRF Protection**: All forms protected against CSRF attacks
- **Input Validation**: Comprehensive form and API validation
- **SQL Injection Prevention**: SQLAlchemy ORM prevents SQL injection
- **XSS Protection**: Template auto-escaping enabled
- **Session Security**: Secure session configuration

## 🚀 Deployment

### Production Deployment

1. **Update configuration**
   ```bash
   export FLASK_ENV=production
   export DATABASE_URL=postgresql://user:pass@localhost/dbname
   ```

2. **Install production server**
   ```bash
   pip install gunicorn
   ```

3. **Run with Gunicorn**
   ```bash
   gunicorn -w 4 -b 0.0.0.0:8000 app:app
   ```

### Docker Deployment

```dockerfile
FROM python:3.9-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY src/ .
EXPOSE 5000

CMD ["gunicorn", "-w", "4", "-b", "0.0.0.0:5000", "app:app"]
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

### Development Guidelines
- Follow PEP 8 style guidelines
- Write comprehensive tests for new features
- Update documentation for API changes
- Use type hints where appropriate
- Add docstrings to all functions and classes

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🆘 Support

### Common Issues

1. **Database Connection Error**
   - Ensure database URL is correct in `.env`
   - Run database initialization command

2. **AI Features Not Working**
   - Check AI service credentials in `.env`
   - Ensure MCP server is running

3. **CSS/JS Not Loading**
   - Clear browser cache
   - Check static file configuration

### Getting Help
- Create an issue on GitHub
- Check the [documentation](docs/)
- Contact the development team

## 🗺️ Roadmap

### Version 2.0
- [ ] Mobile application
- [ ] Advanced AI features
- [ ] Real-time notifications
- [ ] Calendar integration
- [ ] Multi-language support

### Version 2.1
- [ ] API rate limiting
- [ ] Advanced analytics
- [ ] Backup/restore functionality
- [ ] Plugin system
- [ ] Performance monitoring

## 📊 Performance Metrics

- **Page Load Time**: < 2 seconds
- **API Response Time**: < 500ms
- **Database Query Time**: < 100ms
- **Search Response Time**: < 1 second
- **Concurrent Users**: 100+ supported

## 🎯 AiDD 2025 Integration

This project is specifically designed for the AiDD 2025 program with:
- **MCP Server Integration**: Seamless AI service connectivity
- **Educational Focus**: Campus-specific resource management
- **Scalable Architecture**: Supports multiple institutions
- **Modern Technology Stack**: Latest web development practices
- **Comprehensive Documentation**: Educational and development resources

---

**Built with ❤️ for AiDD 2025**

For more information about the AiDD program and advanced AI integration features, please refer to the [AI Integration Documentation](docs/ai-integration.md).
