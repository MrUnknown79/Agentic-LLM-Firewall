#!/bin/bash

# Configuration
PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
VENV_PYTHON="$PROJECT_DIR/venv/bin/python3"
STARTUP_WAIT=3

echo "Starting Sentinel Firewall..."

# Check if venv exists
if [ ! -f "$VENV_PYTHON" ]; then
    echo "Error: Virtual environment not found at $VENV_PYTHON"
    exit 1
fi

# Navigate to project dir
cd "$PROJECT_DIR"

# Kill any existing instances
pkill -f "python3 main.py" 2>/dev/null

# Start server in background
nohup "$VENV_PYTHON" main.py > logs/startup.log 2>&1 &
SERVER_PID=$!

echo "Sentinel Core initializing (PID: $SERVER_PID)..."
sleep $STARTUP_WAIT

# Open Dashboard
if which xdg-open > /dev/null; then
    xdg-open "http://localhost:8000/dashboard"
elif which gnome-open > /dev/null; then
    gnome-open "http://localhost:8000/dashboard"
else 
    echo "Could not detect browser opener. Please visit http://localhost:8000/dashboard"
fi

echo "Sentinel is running."
