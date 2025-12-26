#!/bin/bash
# FastAPI Keycloak Seeding Script
echo "Running database migrations..."
uv run alembic upgrade head

# Get the URL from the first argument or use default
KEYCLOAK_URL=${1:-"http://localhost:8080"}

echo "Starting Keycloak seeding process..."
echo "Target URL: $KEYCLOAK_URL"

# Path to the python script relative to project root
PYTHON_SCRIPT="./seed/init_keycloak.py"

if [ -f "$PYTHON_SCRIPT" ]; then
    uv run "$PYTHON_SCRIPT" --url "$KEYCLOAK_URL"
else
    echo "Error: $PYTHON_SCRIPT not found!"
    exit 1
fi
