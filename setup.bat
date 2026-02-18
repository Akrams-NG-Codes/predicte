@echo off
REM Setup script for local development on Windows

echo ===== ValueBet Intelligence - Local Setup =====
echo.

REM Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo.❌ Python is not installed or not in PATH
    exit /b 1
)
for /f "tokens=2" %%i in ('python --version 2^>^&1') do set PYTHON_VERSION=%%i
echo ✅ Python %PYTHON_VERSION%

REM Check Node
node --version >nul 2>&1
if errorlevel 1 (
    echo.❌ Node.js is not installed or not in PATH
    exit /b 1
)
for /f "tokens=*" %%i in ('node --version') do set NODE_VERSION=%%i
echo ✅ Node %NODE_VERSION%

echo.
echo ===== Setting up Backend =====

cd backend

REM Create virtual environment
if not exist ".venv" (
    echo Creating virtual environment...
    python -m venv .venv
)

REM Activate and install
echo Activating virtual environment and installing dependencies...
call .venv\Scripts\activate.bat
pip install -q -r requirements.txt
python check_deps.py

echo ✅ Backend setup complete
cd ..

echo.
echo ===== Setting up Frontend =====

cd web

if not exist "node_modules" (
    echo Installing frontend dependencies...
    call npm install --quiet
)

echo ✅ Frontend setup complete
cd ..

echo.
echo ===== Environment Configuration =====

if not exist ".env" (
    echo Creating .env file from template...
    copy .env.example .env
    echo ⚠️  Please edit .env with your API keys:
    echo    - API_FOOTBALL_KEY
    echo    - BETFAIR_API_KEY
    echo    - PINNACLE_API_KEY
)

echo.
echo ===== Setup Complete =====
echo.
echo Next steps:
echo.
echo 1. Edit .env file with your API keys
echo.
echo 2. Option A - Docker Compose (recommended^):
echo    docker-compose up -d
echo    Backend:  http://localhost:8000
echo    Frontend: http://localhost:3000
echo.
echo 3. Option B - Local development:
echo    Terminal 1 - Backend:
echo    cd backend
echo    .venv\Scripts\activate.bat
echo    uvicorn backend.app.main:app --reload
echo.
echo    Terminal 2 - Frontend:
echo    cd web
echo    npm run dev
echo.
echo    Terminal 3 - Celery (optional^):
echo    cd backend
echo    .venv\Scripts\activate.bat
echo    celery -A backend.app.tasks worker --loglevel=info
echo.
echo For more information, see README.md and DEPLOYMENT.md

pause
