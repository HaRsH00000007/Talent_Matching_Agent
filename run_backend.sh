#!/bin/bash

# Run Backend Script for Talent Matching Agent

echo "🚀 Starting Talent Matching Agent Backend..."

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python -m venv venv
fi

# Activate virtual environment
echo "🔄 Activating virtual environment..."
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
echo "📥 Installing dependencies..."
pip install -r requirements.txt

# Check if .env exists
if [ ! -f ".env" ]; then
    echo "⚠️  Warning: .env file not found!"
    echo "Please create .env file with your API keys"
    echo "Copy .env.example to .env and add your keys"
    exit 1
fi

# Run the backend server
echo "🌐 Starting FastAPI server..."
echo "📊 API Documentation will be available at: http://localhost:8000/docs"
echo "📖 Alternative docs at: http://localhost:8000/redoc"
echo ""

cd backend
uvicorn main:app --reload --host 0.0.0.0 --port 8000