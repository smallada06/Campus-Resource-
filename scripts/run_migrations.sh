#!/usr/bin/env bash
# Helper script to run Alembic migrations for this project.
# Usage: ./scripts/run_migrations.sh

set -euo pipefail

if ! command -v alembic >/dev/null 2>&1; then
  echo "alembic not found. Install dependencies: pip install alembic flask-migrate"
  exit 1
fi

echo "Running alembic upgrade head..."
alembic upgrade head
echo "Migrations applied."
