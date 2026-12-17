#!/bin/bash

# Production deployment script for VibeBlog

echo "🚀 Starting VibeBlog deployment..."

# Check if .env exists
if [ ! -f .env ]; then
    echo "❌ .env file not found. Copy .env.example and configure it first."
    exit 1
fi

# Load environment variables
export $(grep -v '^#' .env | xargs)

# Install dependencies
echo "📦 Installing dependencies..."
pip install -r requirements.txt

# Create necessary directories
echo "📁 Creating directories..."
mkdir -p uploads
mkdir -p data

# Run with Gunicorn
echo "🌐 Starting server with Gunicorn..."
gunicorn --bind 0.0.0.0:8000 --workers 4 --threads 2 app:app