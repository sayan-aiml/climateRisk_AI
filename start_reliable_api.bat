@echo off
echo 🚀 Starting ClimateRisk AI - Simple Reliable API
echo ===============================================

cd /d E:\climate_ai

echo Installing required packages...
pip install fastapi uvicorn python-dotenv

echo.
echo Starting API server on port 8003...
python simple_reliable_api.py

echo.
echo 🌍 ClimateRisk AI API is now running!
echo.
echo Access:
echo   API Root: http://localhost:8003
echo   API Docs: http://localhost:8003/docs
echo   Health Check: http://localhost:8003/api/health
echo.
pause