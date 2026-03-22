#!/bin/bash

# Scri-Kitty Unified App Start Script

echo "🚀 Starting Scri-Kitty Unified App..."
echo ""

# Check if .venv exists, create if not
if [ ! -d ".venv" ]; then
    echo "📦 Installing dependencies..."
    uv sync
fi

# Start the application
echo "🌐 Starting server on http://localhost:8000"
echo "📚 API docs available at http://localhost:8000/docs"
echo ""
echo "Press Ctrl+C to stop the server"
echo ""

uv run uvicorn main:app --reload --host 0.0.0.0 --port 8000
