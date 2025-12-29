@echo off
REM Setup script for automads on Windows

echo Setting up automads...

REM Check if Python is installed
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo Python is required but not installed.
    echo Please install Python 3.8+ from https://python.org
    pause
    exit /b 1
)

echo Python found: 
python --version

REM Check if Docker is installed
docker --version >nul 2>&1
if %errorlevel% neq 0 (
    echo Docker is required but not installed.
    echo Please install Docker Desktop from https://docker.com
    pause
    exit /b 1
)

echo Docker found:
docker --version

REM Create virtual environment if it doesn't exist
if not exist "venv" (
    echo Creating Python virtual environment...
    python -m venv venv
)

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat

REM Upgrade pip
echo Upgrading pip...
python -m pip install --upgrade pip

REM Install dependencies
echo Installing Python dependencies...
pip install -r requirements.txt

REM Install development dependencies if requested
if "%1"=="--dev" (
    echo Installing development dependencies...
    pip install -r requirements-dev.txt
)

REM Create .env file if it doesn't exist
if not exist ".env" (
    echo Creating .env file from template...
    copy .env.example .env
    echo Please edit .env file with your actual credentials.
)

REM Create config.ini file if it doesn't exist
if not exist "config.ini" (
    echo Creating config.ini file from template...
    copy config.ini.example config.ini
    echo Please edit config.ini file with your actual ad details and user ID.
)

REM Pull Docker images
echo Pulling Docker images...
docker compose pull

echo.
echo Setup complete!
echo.
echo Next steps:
echo 1. Edit .env file with your credentials
echo 2. Edit config.ini file with your ad details and user ID
echo 3. Run: python main.py
echo.
echo For Docker: docker compose up -d selenium && docker compose run --rm python
pause