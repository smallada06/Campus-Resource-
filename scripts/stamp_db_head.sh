#!/usr/bin/env bash
set -euo pipefail

# Stamp the database to the current Alembic head.
# This script tries to use the project's `manage.py` helper first, then falls
# back to the `flask` CLI. It sets `FLASK_APP` to the application factory.

ROOT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT_DIR"

export FLASK_APP=src.app:create_app

echo "Stamping database to Alembic head..."

if [ -x "$ROOT_DIR/manage.py" ]; then
    echo "Using ./manage.py to run: db stamp head"
    ./manage.py db stamp head
elif command -v flask >/dev/null 2>&1; then
    echo "Using flask CLI to run: db stamp head"
    flask db stamp head
else
    echo "Error: neither ./manage.py nor flask CLI available."
    echo "Install dependencies and ensure 'flask' is on PATH:"
    echo "  python -m pip install -r requirements.txt Flask-Migrate alembic"
    exit 1
fi

echo "Done. Alembic stamped to head."
