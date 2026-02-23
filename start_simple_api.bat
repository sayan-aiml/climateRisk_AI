@echo off
echo 🚀 Starting ClimateRisk AI - Simple HTTP API Server
echo ================================================

cd /d E:\climate_ai

echo Starting API server on port 8003...
start "ClimateRisk API" cmd /k "python simple_http_api.py"

echo Waiting for server to start...
timeout /t 5 /nobreak >nul

echo.
echo 🌍 ClimateRisk AI API is now running!
echo.
echo Access:
echo   API Root: http://localhost:8003
echo   Health Check: http://localhost:8003/api/health
echo   Enterprise Assessment: POST to http://localhost:8003/api/enterprise-risk-assessment
echo.
echo The enterprise dashboard will now connect to the real API!
echo.
pause