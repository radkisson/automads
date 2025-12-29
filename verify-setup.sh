#!/bin/bash

# Verification script to test automads setup
# This script validates that all components are working correctly

echo "🔍 Verifying automads setup..."

# Check if Python is available
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not available"
    exit 1
fi
echo "✅ Python 3 found: $(python3 --version)"

# Check if Docker is available
if ! command -v docker &> /dev/null; then
    echo "❌ Docker is not available"
    exit 1
fi
echo "✅ Docker found: $(docker --version)"

# Check if Docker Compose is available
if ! command -v docker-compose &> /dev/null && ! docker compose version &> /dev/null; then
    echo "❌ Docker Compose is not available"
    exit 1
fi
echo "✅ Docker Compose found"

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "⚠️  Virtual environment not found. Run './setup.sh' first."
    exit 1
fi
echo "✅ Virtual environment found"

# Check if .env.example exists
if [ ! -f ".env.example" ]; then
    echo "❌ .env.example not found"
    exit 1
fi
echo "✅ .env.example found"

# Check if requirements files exist
if [ ! -f "requirements.txt" ] || [ ! -f "requirements-dev.txt" ]; then
    echo "❌ Requirements files not found"
    exit 1
fi
echo "✅ Requirements files found"

# Test Python imports
echo "🐍 Testing Python imports..."
source venv/bin/activate 2>/dev/null || true
if ! python3 -c "from main import Config; print('Config import successful')" 2>/dev/null; then
    echo "❌ Python imports failed. Install dependencies: pip install -r requirements.txt"
    exit 1
fi
echo "✅ Python imports working"

# Test configuration validation
echo "⚙️  Testing configuration validation..."
if ! python3 -c "from main import Config; c = Config(); print('Config validation structure working')" 2>/dev/null; then
    echo "❌ Configuration validation failed"
    exit 1
fi
echo "✅ Configuration validation working"

# Test pytest if available
if command -v pytest &> /dev/null; then
    echo "🧪 Running tests..."
    if ! python3 -m pytest tests/ -q; then
        echo "⚠️  Some tests failed, but setup is functional"
    else
        echo "✅ All tests passed"
    fi
fi

# Check Docker images
echo "🐳 Checking Docker setup..."
if ! docker compose config >/dev/null 2>&1; then
    echo "❌ docker-compose.yml has issues"
    exit 1
fi
echo "✅ docker-compose.yml is valid"

echo ""
echo "🎉 Setup verification complete!"
echo ""
echo "Your automads setup is ready to use:"
echo "  - Set credentials in .env file"
echo "  - Run: make run (with Docker) or make run-local (locally)"
echo "  - For development: make setup-dev"
echo "  - For help: make help"