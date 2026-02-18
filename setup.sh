#!/bin/bash

# Setup script for local development

set -e

echo "=== ValueBet Intelligence - Local Setup ==="
echo ""

# Check prerequisites
echo "Checking prerequisites..."
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed"
    exit 1
fi
echo "✅ Python $(python3 --version)"

if ! command -v node &> /dev/null; then
    echo "❌ Node.js is not installed"
    exit 1
fi
echo "✅ Node $(node --version)"

if ! command -v docker &> /dev/null; then
    echo "❌ Docker is not installed (optional but recommended)"
fi

echo ""
echo "=== Setting up Backend ==="

cd backend

# Create virtual environment
if [ ! -d ".venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv .venv
fi

# Activate virtual environment
source .venv/bin/activate

# Install dependencies
echo "Installing backend dependencies..."
pip install --quiet -r requirements.txt

# Check dependencies
echo "Checking dependencies..."
python check_deps.py

echo "✅ Backend setup complete"

cd ..

echo ""
echo "=== Setting up Frontend ==="

cd web

if [ ! -d "node_modules" ]; then
    echo "Installing frontend dependencies..."
    npm install --quiet
fi

echo "✅ Frontend setup complete"

cd ..

echo ""
echo "=== Environment Configuration ==="

if [ ! -f ".env" ]; then
    echo "Creating .env file from template..."
    cp .env.example .env
    echo "⚠️  Please edit .env with your API keys:"
    echo "   - API_FOOTBALL_KEY"
    echo "   - BETFAIR_API_KEY"
    echo "   - PINNACLE_API_KEY"
fi

echo ""
echo "=== Setup Complete ==="
echo ""
echo "Next steps:"
echo ""
echo "1. Edit .env file with your API keys"
echo ""
echo "2. Option A - Docker Compose (recommended):"
echo "   docker-compose up -d"
echo "   Backend:  http://localhost:8000"
echo "   Frontend: http://localhost:3000"
echo ""
echo "3. Option B - Local development:"
echo "   Terminal 1 - Backend:"
echo "   cd backend && source .venv/bin/activate && uvicorn backend.app.main:app --reload"
echo ""
echo "   Terminal 2 - Frontend:"
echo "   cd web && npm run dev"
echo ""
echo "   Terminal 3 - Celery (optional for background tasks):"
echo "   cd backend && source .venv/bin/activate && celery -A backend.app.tasks worker --loglevel=info"
echo ""
echo "For more information, see README.md and DEPLOYMENT.md"
