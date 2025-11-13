from __future__ import with_statement
import os
import sys
from logging.config import fileConfig

from alembic import context

# ensure project root and `src` are on sys.path so imports resolve reliably
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
src_path = os.path.join(project_root, 'src')

if project_root not in sys.path:
    sys.path.insert(0, project_root)
if src_path not in sys.path:
    sys.path.insert(0, src_path)

# this is the Alembic Config object, which provides access to the values within the .ini file
config = context.config

# Interpret the config file for Python logging.
# Be tolerant: some environments may not include logger sections referenced
# by the project's alembic.ini. Avoid crashing on missing logger keys.
if config.config_file_name:
    try:
        fileConfig(config.config_file_name)
    except Exception:
        # If the logging config is missing expected sections (e.g. logger_sqlalchemy),
        # skip configuring logging from file and continue.
        pass

# Import the Flask app and SQLAlchemy db
from src.app import create_app
from src.database import db
import sqlalchemy as sa

# Use FLASK_CONFIG env or default to development
flask_env = os.environ.get('FLASK_CONFIG', 'development')
app = create_app(flask_env)

# Provide the target metadata for 'autogenerate' support
with app.app_context():
    target_metadata = db.metadata

def run_migrations_offline():
    """Run migrations in 'offline' mode."""
    url = app.config.get('SQLALCHEMY_DATABASE_URI')
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online():
    """Run migrations in 'online' mode."""
    # Ensure an application context is available for Flask-SQLAlchemy to provide the engine
    with app.app_context():
        # Use a plain SQLAlchemy engine constructed from the app config URI
        database_url = app.config.get('SQLALCHEMY_DATABASE_URI')
        connectable = sa.create_engine(database_url)

        with connectable.connect() as connection:
            context.configure(
                connection=connection,
                target_metadata=target_metadata
            )

            with context.begin_transaction():
                context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
