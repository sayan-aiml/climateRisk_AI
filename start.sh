#!/bin/bash

# ClimateRisk AI - Startup Script

echo "🚀 Starting ClimateRisk AI Development Environment..."

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo "❌ Docker is not installed. Please install Docker first."
    exit 1
fi

# Check if Docker Compose is installed
if ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose is not installed. Please install Docker Compose first."
    exit 1
fi

# Build and start services
echo "🐳 Building and starting Docker containers..."
docker-compose up -d --build

# Wait for services to be ready
echo "⏳ Waiting for services to start..."
sleep 30

# Check if services are running
echo "🔍 Checking service status..."
docker-compose ps

# Run database migrations (if needed)
echo "📋 Running database setup..."
# docker-compose exec backend alembic upgrade head

echo "✅ ClimateRisk AI is now running!"
echo ""
echo "🔧 Access the application:"
echo "   API Documentation: http://localhost:8000/docs"
echo "   API Root: http://localhost:8000"
echo "   Health Check: http://localhost:8000/health"
echo ""
echo "🗄️  Database Connection:"
echo "   Host: localhost:5432"
echo "   Database: climate_risk"
echo "   User: climate_user"
echo "   Password: climate_password"
echo ""
echo "🔄 To stop the application:"
echo "   docker-compose down"
echo ""
echo "🧹 To clean up (remove all data):"
echo "   docker-compose down -v"