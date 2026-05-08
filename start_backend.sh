#!/bin/bash

echo "🚀 Starting Vertical AI Backend Swarm..."

# Check if Ollama is running
if ! curl -s http://localhost:11434/api/tags > /dev/null; then
    echo "⚠️ Warning: Ollama is not detected at http://localhost:11434"
    echo "Make sure to start Ollama before running the backend for AI features."
fi

# Create uploads directory if not exists
mkdir -p uploads

# Start the Flask backend
echo "Backend starting on http://0.0.0.0:5000"
export FLASK_APP=vertical_backend.py
python vertical_backend.py
