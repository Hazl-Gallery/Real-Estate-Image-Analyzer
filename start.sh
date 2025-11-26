#!/bin/bash

# Real Estate Image Analyzer - Startup Script

echo "Starting Real Estate Image Analyzer API..."

# Check if .env file exists
if [ ! -f .env ]; then
    echo "⚠️  .env file not found. Creating from .env.example..."
    if [ -f .env.example ]; then
        cp .env.example .env
        echo "✓ Created .env file. Please edit it and add your OPENAI_API_KEY"
        echo "  Then run this script again."
        exit 1
    else
        echo "✗ .env.example not found"
        exit 1
    fi
fi

# Check if OPENAI_API_KEY is set
source .env
if [ -z "$OPENAI_API_KEY" ] || [ "$OPENAI_API_KEY" = "your_openai_api_key_here" ]; then
    echo "✗ OPENAI_API_KEY not set in .env file"
    echo "  Please edit .env and add your OpenAI API key"
    exit 1
fi

# Create uploads directory if it doesn't exist
mkdir -p uploads

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
source venv/bin/activate

# Install dependencies
echo "Installing dependencies..."
pip install -q -r requirements.txt

# Start the Flask app
echo "✓ Starting Flask application on http://localhost:5000"
echo ""
python app.py


