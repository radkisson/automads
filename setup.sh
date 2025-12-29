#!/bin/bash

# Setup script for automads - Cross-platform setup automation

set -e  # Exit on any error

echo "🚀 Setting up automads..."

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is required but not installed."
    echo "Please install Python 3.8+ and try again."
    exit 1
fi

echo "✅ Python found: $(python3 --version)"

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo "❌ Docker is required but not installed."
    echo "Please install Docker and try again."
    echo "Visit: https://docs.docker.com/get-docker/"
    exit 1
fi

echo "✅ Docker found: $(docker --version)"

# Check if Docker Compose is available
if ! command -v docker-compose &> /dev/null && ! docker compose version &> /dev/null; then
    echo "❌ Docker Compose is required but not installed."
    echo "Please install Docker Compose and try again."
    exit 1
fi

echo "✅ Docker Compose found"

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo "📦 Creating Python virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo "⬆️  Upgrading pip..."
pip install --upgrade pip

# Install dependencies
echo "📚 Installing Python dependencies..."
pip install -r requirements.txt

# Install development dependencies if requested
if [ "$1" = "--dev" ]; then
    echo "🛠️  Installing development dependencies..."
    pip install -r requirements-dev.txt
fi

# Create .env file if it doesn't exist
if [ ! -f ".env" ]; then
    echo "⚙️  Creating .env file from template..."
    cp .env.example .env
    echo "📝 Please edit .env file with your actual credentials before running the automation."
fi

# Create config.ini file if it doesn't exist
if [ ! -f "config.ini" ]; then
    echo "⚙️  Creating config.ini file from template..."
    cp config.ini.example config.ini
    echo "📝 Please edit config.ini file with your actual ad details and user ID before running the automation."
fi

# Pull Docker images
echo "🐳 Pulling Docker images..."
docker compose pull

echo ""
echo "🎉 Setup complete!"
echo ""
echo "Next steps:"
echo "1. Edit .env file with your credentials"
echo "2. Edit config.ini file with your ad details and user ID"
echo "3. Run the automation:"
echo "   - With Docker: make run"
echo "   - Locally: make run-local"
echo ""
echo "For development:"
echo "   - Activate venv: source venv/bin/activate"
echo "   - Run tests: make test"
echo "   - Format code: make format"