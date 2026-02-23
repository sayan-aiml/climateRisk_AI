@echo off
echo 🚀 Starting ClimateRisk AI Enterprise Platform
echo ============================================
echo.
echo Initializing NASA-grade climate intelligence system...
echo.

cd /d E:\climate_ai

echo Starting Enterprise API Server on port 8004...
start "Enterprise API" python enterprise_api.py

timeout /t 5 /nobreak >nul

echo Starting Enterprise Dashboard on port 8005...
cd frontend
start "Enterprise Dashboard" python -m http.server 8005

timeout /t 3 /nobreak >nul

echo.
echo 🌍 ClimateRisk AI Enterprise Platform is now running!
echo.
echo Access URLs:
echo   Enterprise Dashboard: http://localhost:8005/enterprise_dashboard.html
echo   API Documentation: http://localhost:8004/docs
echo   API Health Check: http://localhost:8004/api/health
echo.
echo Enterprise Features:
echo   ✅ Real NASA/NOAA data integration
echo   ✅ Production-grade ML models
echo   ✅ Multi-source data quality assessment
echo   ✅ Enterprise API endpoints
echo   ✅ Batch processing capabilities
echo   ✅ NASA-grade accuracy standards
echo.
echo Press any key to close this window...
pause >nul