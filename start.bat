@echo off
title ClimateRisk AI - Startup Script

echo 🚀 Starting ClimateRisk AI Development Environment...

REM Check if Docker is installed
docker --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Docker is not installed. Please install Docker Desktop first.
    pause
    exit /b 1
)

REM Check if Docker Compose is installed
docker-compose --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Docker Compose is not installed. Please install Docker Compose first.
    pause
    exit /b 1
)

REM Build and start services
echo 🐳 Building and starting Docker containers...
docker-compose up -d --build

REM Wait for services to be ready
echo ⏳ Waiting for services to start...
timeout /t 30 /nobreak >nul

REM Check if services are running
echo 🔍 Checking service status...
docker-compose ps

REM Run database migrations (if needed)
echo 📋 Running database setup...
REM docker-compose exec backend alembic upgrade head

echo ✅ ClimateRisk AI is now running!
echo.
echo 🔧 Access the application:
echo    API Documentation: http://localhost:8000/docs
echo    API Root: http://localhost:8000
echo    Health Check: http://localhost:8000/health
echo.
echo 🗄️  Database Connection:
echo    Host: localhost:5432
echo    Database: climate_risk
echo    User: climate_user
echo    Password: climate_password
echo.
echo 🔄 To stop the application:
echo    docker-compose down
echo.
echo 🧹 To clean up (remove all data):
echo    docker-compose down -v
echo.
pause